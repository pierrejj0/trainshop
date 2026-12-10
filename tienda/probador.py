"""
Lógica del PROBADOR VIRTUAL por medidas.

Idea: cada talla de un producto tiene un rango (medida_min - medida_max, en cm).
Comparamos la medida del cliente con esos rangos para:
  1. Recomendar la talla ideal.
  2. Decir cómo le quedaría CADA talla: "ajustado", "ideal" u "holgado".
"""
from decimal import Decimal

# Qué medida usa cada tipo de producto (Producto.tipo_medida -> clave de medida)
CLAVE_POR_TIPO = {
    "superior": "pecho",
    "inferior": "cintura",
    "cintura": "cintura",
    "mano": "mano",
    "brazo": "brazo",
    "rodilla": "rodilla",
}

# clave -> (etiqueta, mínimo permitido, máximo permitido, cómo medirse)
MEDIDAS = {
    "pecho": ("Contorno de pecho / busto", 60, 160,
              "Pasa la cinta por la parte más ancha del pecho, debajo de las axilas, sin apretar."),
    "cintura": ("Contorno de cintura", 50, 160,
                "Mide alrededor de la cintura a la altura del ombligo, que es donde se coloca el cinturón."),
    "mano": ("Contorno de mano", 14, 30,
             "Rodea la palma a la altura de los nudillos, sin incluir el pulgar."),
    "brazo": ("Contorno de brazo (codo)", 18, 50,
              "Mide alrededor del codo con el brazo ligeramente doblado."),
    "rodilla": ("Contorno de rodilla", 25, 60,
                "Mide alrededor de la rodilla con la pierna estirada."),
}

# Cómo se nombra cada medida dentro de una frase: "Tu cintura (85 cm)..."
NOMBRE_EN_FRASE = {
    "pecho": "contorno de pecho",
    "cintura": "cintura",
    "mano": "contorno de mano",
    "brazo": "contorno de brazo",
    "rodilla": "contorno de rodilla",
}

ESTADOS = {
    "ajustado": "Te quedaría ajustado",
    "ideal": "Te quedaría ideal",
    "holgado": "Te quedaría holgado",
}


def cm(valor):
    """85.0 -> '85' ; 85.5 -> '85.5' (sin ceros innecesarios)."""
    return f"{float(valor):g}"


def estado_de_talla(talla, medida):
    """Cómo le queda UNA talla al cliente."""
    if medida > talla.medida_max:
        return "ajustado"
    if medida < talla.medida_min:
        return "holgado"
    return "ideal"


def recomendar(producto, medida, clave="cintura"):
    """Devuelve un diccionario con la talla recomendada y el detalle de todas las tallas.
    Devuelve None si el producto no tiene tabla de tallas con medidas."""
    tallas = sorted(
        (t for t in producto.tallas.all() if t.medida_min is not None and t.medida_max is not None),
        key=lambda t: t.medida_min,
    )
    if not tallas or medida is None:
        return None

    medida = Decimal(str(medida))
    dentro = [t for t in tallas if t.medida_min <= medida <= t.medida_max]
    nota = ""

    if dentro:
        recomendada = dentro[-1]  # si cae justo entre dos tallas, elegimos la más cómoda (la mayor)
        if len(dentro) > 1:
            nota = f"Estás entre {dentro[0].nombre} y {dentro[-1].nombre}: te recomendamos {recomendada.nombre} para mayor comodidad."
    elif medida < tallas[0].medida_min:
        recomendada = tallas[0]
        nota = "Tu medida es menor a la talla más pequeña: te quedará un poco holgado."
    elif medida > tallas[-1].medida_max:
        recomendada = tallas[-1]
        nota = "Tu medida supera la talla más grande: te quedará ajustado."
    else:  # cae en un hueco entre dos rangos -> la siguiente talla
        recomendada = next(t for t in tallas if t.medida_min > medida)

    # Frase que explica POR QUÉ se recomienda esa talla
    nombre = NOMBRE_EN_FRASE.get(clave, "medida")
    rango = f"{cm(recomendada.medida_min)}–{cm(recomendada.medida_max)} cm"
    if recomendada.medida_min <= medida <= recomendada.medida_max:
        explicacion = f"Tu {nombre} ({cm(medida)} cm) está dentro del rango de la talla {recomendada.nombre} ({rango})."
    elif medida < recomendada.medida_min:
        explicacion = f"Tu {nombre} ({cm(medida)} cm) es menor al rango de la talla {recomendada.nombre} ({rango})."
    else:
        explicacion = f"Tu {nombre} ({cm(medida)} cm) es mayor al rango de la talla {recomendada.nombre} ({rango})."

    if recomendada.stock == 0:
        nota += " Esta talla está agotada por ahora; escríbenos para reservarla."

    # Datos para la barra visual (posiciones en %)
    inicio = float(tallas[0].medida_min) - 5
    fin = float(tallas[-1].medida_max) + 5
    ancho_total = fin - inicio

    def pct(valor):
        return max(0, min(100, (float(valor) - inicio) / ancho_total * 100))

    detalle = [
        {
            "nombre": t.nombre,
            "estado": estado_de_talla(t, medida),
            "texto": ESTADOS[estado_de_talla(t, medida)],
            "rango": f"{cm(t.medida_min)}–{cm(t.medida_max)} cm",
            "stock": t.stock,
            "izq": round(pct(t.medida_min), 2),
            "ancho": round(pct(t.medida_max) - pct(t.medida_min), 2),
            "recomendada": t.pk == recomendada.pk,
        }
        for t in tallas
    ]

    return {
        "talla": recomendada,
        "explicacion": explicacion,
        "nota": nota.strip(),
        "detalle": detalle,
        "marcador": round(pct(medida), 2),
        "medida": medida,
    }
