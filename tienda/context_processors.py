"""Datos que TODAS las páginas necesitan (menú de categorías, WhatsApp, Instagram).
Se registran en settings.py -> TEMPLATES -> context_processors."""
from .carrito import Carrito
from .models import Categoria

WHATSAPP = "593988324545"  # Formato internacional, sin "+" ni el 0 inicial
INSTAGRAM = "https://www.instagram.com/trainshop.ec/"


def tienda(request):
    return {
        "categorias_menu": Categoria.objects.all(),
        "whatsapp": WHATSAPP,
        "instagram": INSTAGRAM,
        "carrito_cantidad": len(Carrito(request)),
    }
