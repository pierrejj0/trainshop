from django.contrib import messages
from django.db import transaction
from django.db.models import F, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from . import pagos
from . import probador as motor
from .carrito import COSTO_ENVIO, CIUDAD_TIENDA, Carrito, calcular_envio
from .forms import CheckoutForm, MedidasForm
from .models import Categoria, ItemPedido, Pedido, Producto, Talla


def volver_a(request, defecto):
    """Dirección a la que regresar después de un POST (solo si es de nuestro propio sitio)."""
    url = request.POST.get("volver", "")
    if url_has_allowed_host_and_scheme(url, allowed_hosts={request.get_host()}):
        return url
    return defecto


def productos_activos():
    """Productos visibles en la tienda, con categoría y fotos precargadas (menos consultas a la BD)."""
    return (
        Producto.objects.filter(activo=True)
        .select_related("categoria")
        .prefetch_related("fotos", "tallas")
    )


def inicio(request):
    # Cada categoría con la foto de uno de sus productos (para las tarjetas de categorías)
    categorias = []
    for cat in Categoria.objects.prefetch_related("productos__fotos"):
        foto = next((f.imagen.url for p in cat.productos.all() if p.activo for f in p.fotos.all()[:1]), None)
        categorias.append({"categoria": cat, "foto": foto, "total": sum(1 for p in cat.productos.all() if p.activo)})

    contexto = {
        "destacados": productos_activos().filter(destacado=True),
        "nuevos": productos_activos()[:8],
        "categorias": categorias,
    }
    return render(request, "tienda/inicio.html", contexto)


def catalogo(request):
    productos = productos_activos()

    # Filtro por categoría:  /catalogo/?categoria=guantes-y-calleras
    categoria_actual = None
    slug = request.GET.get("categoria")
    if slug:
        categoria_actual = get_object_or_404(Categoria, slug=slug)
        productos = productos.filter(categoria=categoria_actual)

    # Buscador:  /catalogo/?q=straps
    q = request.GET.get("q", "").strip()
    if q:
        productos = productos.filter(Q(nombre__icontains=q) | Q(descripcion__icontains=q))

    contexto = {"productos": productos, "categoria_actual": categoria_actual, "q": q}
    return render(request, "tienda/catalogo.html", contexto)


def detalle_producto(request, slug):
    producto = get_object_or_404(
        Producto.objects.prefetch_related("fotos__color", "colores", "tallas"),
        slug=slug,
        activo=True,
    )
    relacionados = (
        productos_activos().filter(categoria=producto.categoria).exclude(pk=producto.pk)[:4]
    )
    # Color inicial: el de la primera foto que tenga color (así la foto y el color coinciden)
    colores = list(producto.colores.all())
    con_foto = {f.color_id for f in producto.fotos.all() if f.color_id}
    color_inicial = next((f.color for f in producto.fotos.all() if f.color_id), None) or (colores[0] if colores else None)
    contexto = {
        "producto": producto, "relacionados": relacionados,
        "color_inicial": color_inicial, "colores_con_foto": con_foto,
    }
    return render(request, "tienda/detalle.html", contexto)


# =========================================================
#  PROBADOR VIRTUAL
# =========================================================
def probador_lista(request):
    """/probador/ -> productos que se pueden probar."""
    productos = productos_activos().filter(tipo_medida__in=motor.CLAVE_POR_TIPO.keys())
    return render(request, "tienda/probador_lista.html", {"productos": productos})


def probador(request, slug):
    producto = get_object_or_404(
        Producto.objects.prefetch_related("tallas", "colores", "fotos__color"), slug=slug, activo=True
    )
    clave = motor.CLAVE_POR_TIPO.get(producto.tipo_medida)
    if clave is None:  # tomatodos, talla única, etc. no usan probador
        return redirect("tienda:detalle", slug=slug)

    etiqueta, minimo, maximo, como_medir = motor.MEDIDAS[clave]
    medidas = dict(request.session.get("medidas", {}))  # medidas guardadas de visitas anteriores
    guardadas = bool(request.session.get("medidas"))

    if request.method == "POST":
        form = MedidasForm(request.POST)
        form.configurar(etiqueta, minimo, maximo)
        if form.is_valid():
            datos = form.cleaned_data
            medidas[clave] = float(datos["medida"])
            for extra in ("estatura", "peso"):
                if datos[extra]:
                    medidas[extra] = float(datos[extra])
            if datos["guardar"]:
                # Autorizó: se guardan en la sesión para otros productos
                request.session["medidas"] = medidas
                return redirect("tienda:probador", slug=slug)  # patrón Post/Redirect/Get
            # No autorizó: se calcula la talla, pero NO se guarda nada
            guardadas = False
        else:
            medidas.pop(clave, None)
    else:
        form = MedidasForm(initial={
            "medida": medidas.get(clave),
            "estatura": medidas.get("estatura"),
            "peso": medidas.get("peso"),
            "guardar": guardadas,
        })
        form.configurar(etiqueta, minimo, maximo)

    resultado = motor.recomendar(producto, medidas.get(clave), clave) if clave in medidas else None

    # Primera foto de cada color (para cambiar de color en el probador)
    fotos_por_color = {}
    for foto in producto.fotos.all():
        fotos_por_color.setdefault(foto.color_id, foto.imagen.url)
    colores = [
        {"nombre": c.nombre, "hex": c.codigo_hex, "foto": fotos_por_color.get(c.pk)}
        for c in producto.colores.all()
    ]
    foto_principal = next(iter(fotos_por_color.values()), None)

    contexto = {
        "producto": producto,
        "form": form,
        "clave": clave,
        "como_medir": como_medir,
        "resultado": resultado,
        "colores": colores,
        "foto_principal": foto_principal,
        "editar": request.GET.get("editar") == "1",
        "medidas": medidas,
        "guardadas": guardadas,
        "etiqueta": etiqueta,
    }
    return render(request, "tienda/probador.html", contexto)


@require_POST
def borrar_medidas(request):
    """Requisito de privacidad: el cliente puede eliminar sus medidas."""
    request.session.pop("medidas", None)
    messages.success(request, "Tus medidas fueron eliminadas.")
    return redirect(volver_a(request, "tienda:inicio"))


# =========================================================
#  CARRITO
# =========================================================
@require_POST
def carrito_agregar(request):
    producto = get_object_or_404(Producto.objects.prefetch_related("tallas", "colores"),
                                 pk=request.POST.get("producto_id"), activo=True)
    talla_nombre = request.POST.get("talla", "")
    color = request.POST.get("color", "")
    volver = volver_a(request, producto.get_absolute_url())

    tallas = list(producto.tallas.all())
    if not talla_nombre and len(tallas) == 1:  # talla única: se elige sola
        talla_nombre = tallas[0].nombre
    talla = next((t for t in tallas if t.nombre == talla_nombre), None)
    if talla is None:
        messages.error(request, "Elige una talla antes de agregar al carrito.")
        return redirect(volver)

    if not color and producto.colores.exists():
        color = producto.colores.first().nombre

    carrito = Carrito(request)
    en_carrito = carrito.cantidad_de(Carrito.clave(producto.pk, talla.nombre, color))
    if en_carrito + 1 > talla.stock:
        messages.error(request, f"No hay más stock de {producto.nombre} talla {talla.nombre}.")
        return redirect(volver)

    carrito.agregar(producto.pk, talla.nombre, color)
    messages.success(request, f"{producto.nombre} ({talla.nombre}{' · ' + color if color else ''}) se agregó al carrito.",
                     extra_tags="carrito")
    return redirect(volver)


def carrito_ver(request):
    carrito = Carrito(request)
    items = carrito.items()
    subtotal = sum((i["subtotal"] for i in items), 0)
    return render(request, "tienda/carrito.html", {
        "items": items,
        "subtotal": subtotal,
        "ciudad_tienda": CIUDAD_TIENDA,
        "costo_envio": COSTO_ENVIO,
    })


@require_POST
def carrito_actualizar(request):
    carrito = Carrito(request)
    clave = request.POST.get("clave", "")
    accion = request.POST.get("accion")
    cantidad = carrito.cantidad_de(clave)

    if accion == "sumar":
        linea = next((i for i in carrito.items() if i["clave"] == clave), None)
        if linea and cantidad + 1 > linea["stock"]:
            messages.error(request, "No hay más stock de esa talla.")
        else:
            carrito.actualizar(clave, cantidad + 1)
    elif accion == "restar":
        carrito.actualizar(clave, cantidad - 1)
    elif accion == "eliminar":
        carrito.eliminar(clave)
    return redirect("tienda:carrito")


# =========================================================
#  FINALIZAR COMPRA
# =========================================================
def checkout(request):
    carrito = Carrito(request)
    items = carrito.items()
    if not items:
        messages.error(request, "Tu carrito está vacío.")
        return redirect("tienda:catalogo")
    subtotal = sum((i["subtotal"] for i in items), 0)

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            try:
                pedido = crear_pedido(form, items, subtotal)
            except ValueError as error:  # alguien compró el último antes
                messages.error(request, str(error))
                return redirect("tienda:carrito")
            carrito.vaciar()
            # Guardamos qué pedidos hizo este navegador, para que solo él vea su confirmación
            recordar_pedido(request, pedido)
            if pedido.metodo_pago == Pedido.MetodoPago.TARJETA:
                return redirect("tienda:pagar", pk=pedido.pk)  # pasarela simulada
            return redirect("tienda:confirmacion", pk=pedido.pk)
    else:
        form = CheckoutForm(initial={"provincia": "El Oro", "ciudad": CIUDAD_TIENDA})

    return render(request, "tienda/checkout.html", {
        "form": form,
        "items": items,
        "subtotal": subtotal,
        "ciudad_tienda": CIUDAD_TIENDA,
        "costo_envio": COSTO_ENVIO,
    })


@transaction.atomic  # todo o nada: si algo falla, no se guarda un pedido a medias
def crear_pedido(form, items, subtotal):
    # 1. Verificar y descontar stock (select_for_update bloquea la fila mientras tanto)
    for item in items:
        talla = Talla.objects.select_for_update().get(producto=item["producto"], nombre=item["talla"])
        if talla.stock < item["cantidad"]:
            raise ValueError(f"Lo sentimos, solo quedan {talla.stock} de {item['producto'].nombre} talla {talla.nombre}.")
        talla.stock = F("stock") - item["cantidad"]
        talla.save(update_fields=["stock"])

    # 2. Crear el pedido con sus totales
    pedido = form.save(commit=False)
    pedido.subtotal = subtotal
    pedido.envio = calcular_envio(pedido.metodo_entrega, pedido.ciudad)
    pedido.total = pedido.subtotal + pedido.envio
    pedido.save()

    # 3. Crear cada línea (copiando nombre y precio del momento)
    ItemPedido.objects.bulk_create([
        ItemPedido(
            pedido=pedido, producto=i["producto"], nombre_producto=i["producto"].nombre,
            talla=i["talla"], color=i["color"], precio=i["precio"], cantidad=i["cantidad"],
        )
        for i in items
    ])
    return pedido


def recordar_pedido(request, pedido):
    mis = request.session.get("mis_pedidos", [])
    if pedido.pk not in mis:
        request.session["mis_pedidos"] = mis + [pedido.pk]


def pedido_del_cliente(request, pk):
    """Solo el navegador que hizo (o consultó) el pedido puede verlo."""
    if pk not in request.session.get("mis_pedidos", []):
        raise Http404("Pedido no encontrado")
    return get_object_or_404(Pedido.objects.prefetch_related("items"), pk=pk)


# =========================================================
#  PAGO CON TARJETA (MODO DEMOSTRACIÓN)
# =========================================================
def pagar(request, pk):
    pedido = pedido_del_cliente(request, pk)
    if pedido.metodo_pago != Pedido.MetodoPago.TARJETA or pedido.pagado_en:
        return redirect("tienda:confirmacion", pk=pk)

    errores, rechazo = {}, ""
    datos = {"titular": "", "vencimiento": ""}
    if request.method == "POST":
        numero = request.POST.get("numero", "")
        datos = {"titular": request.POST.get("titular", ""), "vencimiento": request.POST.get("vencimiento", "")}
        errores = pagos.validar_tarjeta(numero, datos["vencimiento"], request.POST.get("cvv", ""), datos["titular"])
        if not errores:
            aprobado, resultado = pagos.procesar_pago_demo(numero)
            # Los datos de la tarjeta NO se guardan: solo la referencia
            if aprobado:
                pedido.estado = Pedido.Estado.PAGADO
                pedido.referencia_pago = resultado
                pedido.pagado_en = timezone.now()
                pedido.save(update_fields=["estado", "referencia_pago", "pagado_en"])
                messages.success(request, "¡Pago aprobado! Tu pedido ya está confirmado.")
                return redirect("tienda:confirmacion", pk=pk)
            rechazo = resultado

    return render(request, "tienda/pagar.html", {
        "pedido": pedido, "errores": errores, "rechazo": rechazo, "datos": datos,
        "tarjeta_aprobada": pagos.TARJETA_APROBADA, "tarjeta_rechazada": pagos.TARJETA_RECHAZADA,
    })


@require_POST
def cambiar_metodo(request, pk):
    """Si la tarjeta fue rechazada, el cliente puede elegir otro método."""
    pedido = pedido_del_cliente(request, pk)
    metodo = request.POST.get("metodo")
    if not pedido.pagado_en and metodo in ("transferencia", "deposito", "efectivo"):
        pedido.metodo_pago = metodo
        pedido.save(update_fields=["metodo_pago"])
    return redirect("tienda:confirmacion", pk=pk)


def confirmacion(request, pk):
    pedido = pedido_del_cliente(request, pk)
    if pedido.metodo_pago == Pedido.MetodoPago.TARJETA and not pedido.pagado_en:
        return redirect("tienda:pagar", pk=pk)

    # WhatsApp solo para enviar el comprobante o hacer consultas
    if pedido.metodo_pago in ("transferencia", "deposito") and pedido.estado == Pedido.Estado.PENDIENTE:
        texto_boton = "Enviar comprobante por WhatsApp"
        mensaje = (f"Hola Train Shop! Envío el comprobante de pago del pedido {pedido.numero} "
                   f"por ${pedido.total:.2f}.")
    else:
        texto_boton = "¿Dudas? Escríbenos por WhatsApp"
        mensaje = f"Hola Train Shop! Tengo una consulta sobre mi pedido {pedido.numero}."

    pasos = ["pendiente", "pagado", "enviado", "entregado"]
    indice = pasos.index(pedido.estado) if pedido.estado in pasos else -1

    return render(request, "tienda/confirmacion.html", {
        "pedido": pedido, "mensaje_whatsapp": mensaje, "texto_boton": texto_boton,
        "banco": pagos.DATOS_BANCARIOS, "pasos": pasos, "indice": indice,
    })


# =========================================================
#  MIS PEDIDOS y CONSULTAR PEDIDO (sin login)
# =========================================================
def mis_pedidos(request):
    pedidos = Pedido.objects.filter(pk__in=request.session.get("mis_pedidos", [])).prefetch_related("items")
    return render(request, "tienda/mis_pedidos.html", {"pedidos": pedidos})


def consultar_pedido(request):
    """Busca un pedido con número + teléfono (los dos deben coincidir)."""
    error = ""
    if request.method == "POST":
        numero = request.POST.get("numero", "").upper().replace("TS-", "").strip()
        telefono = pagos.solo_digitos(request.POST.get("telefono", ""))
        pedido = Pedido.objects.filter(pk=int(numero), telefono=telefono).first() if numero.isdigit() else None
        if pedido:
            recordar_pedido(request, pedido)
            return redirect("tienda:confirmacion", pk=pedido.pk)
        error = "No encontramos un pedido con ese número y teléfono."
    return render(request, "tienda/consultar.html", {"error": error})
