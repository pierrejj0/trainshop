from django.db.models import Q
from django.shortcuts import get_object_or_404, render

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
