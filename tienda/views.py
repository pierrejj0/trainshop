from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import probador as motor
from .forms import MedidasForm
from .models import Categoria, Producto


def productos_activos():
    """Productos visibles en la tienda, con categoría y fotos precargadas (menos consultas a la BD)."""
    return (
        Producto.objects.filter(activo=True)
        .select_related("categoria")
        .prefetch_related("fotos")
    )


def inicio(request):
    contexto = {
        "destacados": productos_activos().filter(destacado=True),
        "nuevos": productos_activos()[:8],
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
    contexto = {"producto": producto, "relacionados": relacionados}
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
    medidas = request.session.get("medidas", {})  # medidas guardadas de visitas anteriores

    if request.method == "POST":
        form = MedidasForm(request.POST)
        form.configurar(etiqueta, minimo, maximo)
        if form.is_valid():
            datos = form.cleaned_data
            medidas[clave] = float(datos["medida"])
            for extra in ("estatura", "peso"):
                if datos[extra]:
                    medidas[extra] = float(datos[extra])
            request.session["medidas"] = medidas
            return redirect("tienda:probador", slug=slug)  # patrón Post/Redirect/Get
    else:
        form = MedidasForm(initial={
            "medida": medidas.get(clave),
            "estatura": medidas.get("estatura"),
            "peso": medidas.get("peso"),
            "consentimiento": bool(medidas),
        })
        form.configurar(etiqueta, minimo, maximo)

    resultado = motor.recomendar(producto, medidas.get(clave)) if clave in medidas else None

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
    }
    return render(request, "tienda/probador.html", contexto)


@require_POST
def borrar_medidas(request):
    """Requisito de privacidad: el cliente puede eliminar sus medidas."""
    request.session.pop("medidas", None)
    messages.success(request, "Tus medidas fueron eliminadas.")
    return redirect(request.POST.get("volver") or "tienda:inicio")
