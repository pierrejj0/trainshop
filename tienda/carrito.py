"""
CARRITO DE COMPRAS guardado en la sesión (no necesita login).

En la sesión se guarda solo lo mínimo:
    request.session["carrito"] = {
        "5|M|Negro": {"cantidad": 2},
        "12|Única|Rosa": {"cantidad": 1},
    }
La clave junta producto_id | talla | color, porque el mismo producto en otra talla o color
es otra línea del carrito. El precio NO se guarda: se lee siempre de la base de datos.
"""
import unicodedata
from decimal import Decimal

from .models import Producto

CLAVE_SESION = "carrito"

# Reglas de envío (del catálogo real: "envío gratis solo dentro de la ciudad")
CIUDAD_TIENDA = "Machala"
COSTO_ENVIO = Decimal("3.00")


def _normalizar(texto):
    """'MÁCHALA ' -> 'machala' (sin tildes, minúsculas, sin espacios extra)."""
    texto = unicodedata.normalize("NFD", texto or "")
    return "".join(c for c in texto if unicodedata.category(c) != "Mn").strip().lower()


def calcular_envio(metodo_entrega, ciudad):
    if metodo_entrega == "retiro":
        return Decimal("0.00")
    if _normalizar(ciudad) == _normalizar(CIUDAD_TIENDA):
        return Decimal("0.00")
    return COSTO_ENVIO


class Carrito:
    def __init__(self, request):
        self.session = request.session
        self.datos = self.session.setdefault(CLAVE_SESION, {})

    # ---------- utilidades ----------
    @staticmethod
    def clave(producto_id, talla, color):
        return f"{producto_id}|{talla}|{color}"

    def _guardar(self):
        self.session.modified = True  # avisa a Django que la sesión cambió

    # ---------- acciones ----------
    def cantidad_de(self, clave):
        return self.datos.get(clave, {}).get("cantidad", 0)

    def agregar(self, producto_id, talla, color, cantidad=1):
        k = self.clave(producto_id, talla, color)
        linea = self.datos.setdefault(k, {"cantidad": 0})
        linea["cantidad"] += cantidad
        self._guardar()

    def actualizar(self, clave, cantidad):
        if cantidad <= 0:
            self.eliminar(clave)
        elif clave in self.datos:
            self.datos[clave]["cantidad"] = cantidad
            self._guardar()

    def eliminar(self, clave):
        if self.datos.pop(clave, None) is not None:
            self._guardar()

    def vaciar(self):
        self.session.pop(CLAVE_SESION, None)
        self.datos = {}

    # ---------- lectura ----------
    def items(self):
        """Devuelve las líneas del carrito con el producto real y su subtotal."""
        ids = {int(k.split("|")[0]) for k in self.datos}
        productos = Producto.objects.filter(pk__in=ids, activo=True).prefetch_related("fotos", "tallas").in_bulk()
        lineas = []
        for k, d in self.datos.items():
            producto_id, talla, color = k.split("|", 2)
            producto = productos.get(int(producto_id))
            if producto is None:  # el producto se desactivó o borró
                continue
            foto = producto.fotos.all()[0].imagen.url if producto.fotos.all() else None
            talla_obj = next((t for t in producto.tallas.all() if t.nombre == talla), None)
            lineas.append({
                "clave": k,
                "producto": producto,
                "talla": talla,
                "color": color,
                "cantidad": d["cantidad"],
                "precio": producto.precio_final,
                "subtotal": producto.precio_final * d["cantidad"],
                "foto": foto,
                "stock": talla_obj.stock if talla_obj else 0,
            })
        return lineas

    def subtotal(self):
        return sum((linea["subtotal"] for linea in self.items()), Decimal("0.00"))

    def __len__(self):
        return sum(d["cantidad"] for d in self.datos.values())
