"""
Carga el catálogo real de Train Shop (productos, colores, tallas y fotos).

Uso:
    python manage.py cargar_catalogo

Se puede ejecutar varias veces: no duplica productos, colores, tallas ni fotos.
Las fotos se leen de la carpeta  catalogo_fotos/  (en la raíz del proyecto).
"""
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand

from tienda.models import Categoria, Color, FotoProducto, Producto, Talla

T = Producto.TipoMedida
CARPETA_FOTOS = Path(settings.BASE_DIR) / "catalogo_fotos"

# Tablas de tallas REFERENCIALES (cm). Confirmar con la etiqueta real del producto.
TALLAS_CINTURON = [("XS", 60, 70), ("S", 70, 80), ("M", 80, 90), ("L", 90, 100), ("XL", 100, 110)]
TALLAS_GUANTES = [("S", 17, 19), ("M", 19, 21), ("L", 21, 23), ("XL", 23, 25)]

NEGRO = ("Negro", "#111111")

# "fotos": lista de (archivo, nombre_del_color o None)
CATALOGO = [
    # ---------- Tren inferior ----------
    {"categoria": "Rodilleras y coderas", "nombre": "Rodillera de potencia", "precio": "18",
     "descripcion": "Venda para rodilla marca Winner. Precio por par. Medidas: 180 cm de largo y 8 cm de ancho.",
     "caracteristicas": 'Marca Winner\nPrecio por par\nMedidas: 180 cm de largo y 8 cm de ancho\nColores: rojo, azul y plomo con negro',
     "ideal_para": 'Sentadillas pesadas y powerlifting: dan compresión y estabilidad a la rodilla.',
     "tipo": T.TALLA_UNICA,
     "colores": [("Rojo con negro", "#D32F2F"), ("Azul con negro", "#1E88E5"), ("Plomo con negro", "#9E9E9E")],
     "fotos": [("rodillera-potencia-1.jpg", "Rojo con negro")]},
    {"categoria": "Cinturones", "nombre": "Cinturón de potencia", "precio": "18", "destacado": True,
     "descripcion": "Cinturón de levantamiento marca Winner. Brinda soporte lumbar en sentadillas y peso muerto.",
     "caracteristicas": 'Marca Winner\nTallas de XS a XL\nColores: lila, rosa y negro\nEncuentra tu talla con el probador virtual',
     "ideal_para": 'Sentadilla, peso muerto y press militar: soporte para la zona lumbar.',
     "tipo": T.CINTURA, "tallas": TALLAS_CINTURON,
     "colores": [("Lila", "#B39DDB"), ("Rosa", "#F48FB1"), NEGRO],
     "fotos": [("cinturon-potencia-1.jpg", "Negro")]},
    {"categoria": "Accesorios para gimnasio", "nombre": "Tobillera de polea", "precio": "18",
     "descripcion": "Tobillera acolchonada de cuero para ejercicios de glúteo en polea. Precio por par.",
     "caracteristicas": 'Material: cuero\nAcolchonada para mayor comodidad\nPrecio por par\nColores: negro y rosa',
     "ideal_para": 'Patadas de glúteo, abducciones y ejercicios de pierna en polea.',
     "tipo": T.TALLA_UNICA, "colores": [NEGRO, ("Rosa", "#F48FB1")],
     "fotos": [("tobillera-polea-1.jpg", "Negro")]},
    {"categoria": "Bandas y ligas", "nombre": "Bandas elásticas de tela (set de 3)", "precio": "12", "destacado": True,
     "descripcion": "Set de 3 bandas de tela con diferentes niveles de resistencia. Excelente calidad.",
     "caracteristicas": 'Set de 3 bandas\nTres niveles de resistencia\nMaterial de tela, cómodo sobre la piel',
     "ideal_para": 'Activación de glúteos, sentadillas y entrenamiento en casa.',
     "tipo": T.SIN_TALLA, "colores": [("Set multicolor", "#80CBC4")],
     "fotos": [("bandas-tela-1.jpg", None), ("bandas-tela-2.jpg", None)]},
    {"categoria": "Bandas y ligas", "nombre": "Bandas elásticas de látex (set de 5)", "precio": "8",
     "descripcion": "Set de 5 bandas de látex de distintas resistencias, con bolsa de transporte.",
     "caracteristicas": 'Set de 5 bandas\nDiferentes niveles de resistencia\nMaterial de látex\nIncluye bolsa para guardarlas',
     "ideal_para": 'Calentamiento, movilidad y entrenamiento en casa.',
     "tipo": T.SIN_TALLA, "colores": [("Set multicolor", "#43A047")],
     "fotos": [("bandas-latex-1.jpg", None)]},
    {"categoria": "Accesorios para gimnasio", "nombre": "Colchón para barra", "precio": "13",
     "descripcion": "Protector acolchado para barra, ideal para hip thrust y sentadillas.",
     "caracteristicas": 'Acolchado firme\nCorreas de ajuste\nExcelente calidad',
     "ideal_para": 'Hip thrust y sentadillas: protege cadera y cuello del contacto con la barra.',
     "tipo": T.SIN_TALLA, "colores": [NEGRO],
     "fotos": [("colchon-barra-1.jpg", "Negro")]},
    {"categoria": "Accesorios para gimnasio", "nombre": "Colchón para barra con forro", "precio": "15",
     "descripcion": "Protector para barra con forro estampado. Mayor durabilidad.",
     "caracteristicas": 'Forro estampado de camuflaje\nModelos: verde, negro y rosa\nMayor durabilidad',
     "ideal_para": 'Hip thrust y sentadillas: protege cadera y cuello del contacto con la barra.',
     "tipo": T.SIN_TALLA,
     "colores": [("Camuflaje verde", "#9E9D24"), ("Camuflaje negro", "#424242"), ("Camuflaje rosa", "#F06292")],
     "fotos": [("colchon-forro-verde-1.jpg", "Camuflaje verde"), ("colchon-forro-verde-2.jpg", "Camuflaje verde"),
               ("colchon-forro-negro-1.jpg", "Camuflaje negro"), ("colchon-forro-negro-2.jpg", "Camuflaje negro"),
               ("colchon-forro-rosa-1.jpg", "Camuflaje rosa"), ("colchon-forro-rosa-2.jpg", "Camuflaje rosa")]},
    # ---------- Tren superior ----------
    {"categoria": "Guantes y calleras", "nombre": "Calleras", "precio": "13",
     "descripcion": "Calleras con material antideslizante que protegen la palma en dominadas y levantamientos.",
     "caracteristicas": 'Material antideslizante\nAjuste en la muñeca\nSolo color negro',
     "ideal_para": 'Dominadas, crossfit y levantamientos: protegen la palma de callos y ampollas.',
     "tipo": T.TALLA_UNICA, "colores": [NEGRO],
     "fotos": [("calleras-1.jpg", "Negro"), ("calleras-2.jpg", "Negro")]},
    {"categoria": "Guantes y calleras", "nombre": "Guantes deportivos", "precio": "6", "destacado": True,
     "descripcion": "Guantes de medio dedo para gimnasio. Variedad de modelos y colores.",
     "caracteristicas": 'Diseño de medio dedo\n8 modelos de colores\nTallas de S a XL\nEncuentra tu talla con el probador virtual',
     "ideal_para": 'Máquinas y pesas: mejor agarre y menos callos.',
     "tipo": T.MANO, "tallas": TALLAS_GUANTES,
     "colores": [("Negro con naranja", "#FB8C00"), ("Negro con rosa", "#F48FB1"), ("Negro con azul", "#1E88E5"),
                 ("Negro con blanco", "#FFFFFF"), ("Negro con verde lima", "#C6FF00"), NEGRO,
                 ("Cuadros", "#BDBDBD"), ("Estampado", "#EF9A9A")],
     "fotos": [("guantes-naranja.jpg", "Negro con naranja"), ("guantes-rosa.jpg", "Negro con rosa"),
               ("guantes-azul.jpg", "Negro con azul"), ("guantes-blanco.jpg", "Negro con blanco"),
               ("guantes-verde-lima.jpg", "Negro con verde lima"), ("guantes-negro.jpg", "Negro"),
               ("guantes-cuadros.jpg", "Cuadros"), ("guantes-estampado.jpg", "Estampado")]},
    {"categoria": "Muñequeras y straps", "nombre": "Muñequeras de potencia", "precio": "10",
     "descripcion": "Muñequeras de soporte para press y levantamientos pesados.",
     "caracteristicas": 'Soporte para la muñeca\nColores: rojo, azul y plomo con negro\nExcelente calidad',
     "ideal_para": 'Press de banca, press militar y movimientos de empuje pesados.',
     "tipo": T.TALLA_UNICA,
     "colores": [("Rojo con negro", "#D32F2F"), ("Azul con negro", "#1E88E5"), ("Plomo con negro", "#9E9E9E")],
     "fotos": [("munequeras-potencia-1.jpg", "Azul con negro")]},
    {"categoria": "Rodilleras y coderas", "nombre": "Codera de potencia", "precio": "13",
     "descripcion": "Codera de neopreno con ajuste de velcro.",
     "caracteristicas": 'Material: neopreno\nAjuste con velcro\nSolo color negro',
     "ideal_para": 'Press, fondos y extensiones de tríceps: compresión y calor en el codo.',
     "tipo": T.TALLA_UNICA, "colores": [NEGRO],
     "fotos": [("codera-potencia-1.jpg", "Negro")]},
    {"categoria": "Muñequeras y straps", "nombre": "Straps simples", "precio": "10",
     "descripcion": "Straps marca Argympro que mejoran el agarre en jalones y peso muerto.",
     "caracteristicas": 'Marca Argympro\nColor negro\nMejoran el agarre',
     "ideal_para": 'Peso muerto, remos y jalones, cuando el agarre se cansa antes que la espalda.',
     "tipo": T.TALLA_UNICA, "colores": [NEGRO],
     "fotos": [("straps-simples-1.jpg", "Negro")]},
    {"categoria": "Muñequeras y straps", "nombre": "Straps con muñequera", "precio": "15", "destacado": True,
     "descripcion": "Straps con muñequera acolchada marca Mute. Mejoran el agarre y protegen la muñeca.",
     "caracteristicas": 'Marca Mute\nMuñequera acolchada\nColores: amarillo, azul y fucsia\nMejoran el agarre',
     "ideal_para": 'Peso muerto y remo pesado: agarre firme y muñeca protegida.',
     "tipo": T.TALLA_UNICA, "colores": [("Amarillo", "#FDD835"), ("Azul", "#1E88E5"), ("Fucsia", "#E91E63")],
     "fotos": [("straps-munequera-fucsia.jpg", "Fucsia"), ("straps-munequera-amarillo.jpg", "Amarillo")]},
    # ---------- Accesorios ----------
    {"categoria": "Accesorios para gimnasio", "nombre": "Seguros olímpicos", "precio": "12",
     "descripcion": "Par de seguros para barra olímpica. Cierre rápido.",
     "caracteristicas": 'Para barra olímpica\nCierre rápido\nColores: negro y rojo',
     "ideal_para": 'Asegurar los discos en la barra durante tus levantamientos.',
     "tipo": T.SIN_TALLA, "colores": [NEGRO, ("Rojo", "#D32F2F")],
     "fotos": [("seguros-olimpicos-1.jpg", "Negro")]},
    {"categoria": "Accesorios para gimnasio", "nombre": "Cabo para polea", "precio": "18",
     "descripcion": "Cuerda para polea, ideal para tríceps y face pulls.",
     "caracteristicas": 'Cuerda trenzada con topes\nColor negro\nExcelente calidad',
     "ideal_para": 'Tríceps en polea, face pull y curl martillo.',
     "tipo": T.SIN_TALLA, "colores": [NEGRO],
     "fotos": [("cabo-polea-1.jpg", "Negro")]},
    {"categoria": "Bandas y ligas", "nombre": "Ligas de resistencia", "precio": "14",
     "descripcion": "Liga larga de material grueso para asistencia en dominadas y movilidad.",
     "caracteristicas": 'Material grueso\nColor negro\nExcelente calidad',
     "ideal_para": 'Asistencia en dominadas, estiramientos y movilidad.',
     "tipo": T.SIN_TALLA, "colores": [NEGRO],
     "fotos": [("ligas-resistencia-1.jpg", "Negro")]},
    {"categoria": "Accesorios para gimnasio", "nombre": "Cuerda de saltar", "precio": "8",
     "descripcion": "Cuerda de saltar con mangos ergonómicos y material grueso.",
     "caracteristicas": 'Mangos ergonómicos\nMaterial grueso\nColor negro',
     "ideal_para": 'Cardio, calentamiento y entrenamientos HIIT.',
     "tipo": T.SIN_TALLA, "colores": [NEGRO],
     "fotos": [("cuerda-saltar-1.jpg", "Negro")]},
    # ---------- Bolso de gimnasio ----------
    {"categoria": "Bolsos, shakers y tomatodos", "nombre": "Bolso deportivo", "precio": "15",
     "descripcion": "Bolso deportivo con compartimentos.",
     "caracteristicas": 'Varios compartimentos\nColores: negro, azul y rosa\nExcelente calidad',
     "ideal_para": 'Llevar tu ropa, tomatodo y accesorios al gimnasio.',
     "tipo": T.SIN_TALLA, "colores": [NEGRO, ("Azul", "#1E3A5F"), ("Rosa", "#F8BBD0")],
     "fotos": [("bolso-azul.jpg", "Azul"), ("bolso-rosa.jpg", "Rosa")]},
    {"categoria": "Bolsos, shakers y tomatodos", "nombre": "Shaker 500 ml", "precio": "4",
     "descripcion": "Shaker de 500 ml con mezclador para proteína.",
     "caracteristicas": 'Capacidad: 500 ml\nIncluye mezclador\nColores: rosa, gris y celeste',
     "ideal_para": 'Preparar tu proteína o pre-entreno sin grumos.',
     "tipo": T.SIN_TALLA, "colores": [("Rosa", "#F48FB1"), ("Gris", "#9E9E9E"), ("Celeste", "#4FC3F7")],
     "fotos": [("shaker-todos.jpg", None), ("shaker-gris.jpg", "Gris"), ("shaker-rosa.jpg", "Rosa"),
               ("shaker-celeste.jpg", "Celeste")]},
    {"categoria": "Bolsos, shakers y tomatodos", "nombre": "Tomatodo 1500 ml", "precio": "6", "destacado": True,
     "descripcion": "Tomatodo de 1500 ml con sorbete y asa.",
     "caracteristicas": 'Capacidad: 1500 ml\nCon sorbete y asa\n5 colores disponibles',
     "ideal_para": 'Mantenerte hidratado durante todo el entrenamiento.',
     "tipo": T.SIN_TALLA,
     "colores": [("Gris", "#757575"), ("Rosa", "#F48FB1"), ("Verde agua", "#4DB6AC"),
                 ("Blanco", "#FFFFFF"), ("Lila", "#9575CD")],
     "fotos": [("tomatodo-gris.jpg", "Gris"), ("tomatodo-rosa.jpg", "Rosa"), ("tomatodo-verde-agua.jpg", "Verde agua"),
               ("tomatodo-blanco.jpg", "Blanco"), ("tomatodo-lila.jpg", "Lila")]},
]


class Command(BaseCommand):
    help = "Carga el catálogo real de Train Shop (se puede ejecutar varias veces sin duplicar)."

    def handle(self, *args, **options):
        nuevos = fotos_subidas = 0

        for item in CATALOGO:
            categoria, _ = Categoria.objects.get_or_create(nombre=item["categoria"])
            producto, creado = Producto.objects.update_or_create(
                nombre=item["nombre"],
                defaults={
                    "categoria": categoria,
                    "precio": Decimal(item["precio"]),
                    "descripcion": item["descripcion"],
                    "caracteristicas": item.get("caracteristicas", ""),
                    "ideal_para": item.get("ideal_para", ""),
                    "tipo_medida": item["tipo"],
                    "destacado": item.get("destacado", False),
                },
            )
            nuevos += creado

            # Colores (sin duplicar)
            for nombre, hex_ in item["colores"]:
                Color.objects.update_or_create(producto=producto, nombre=nombre, defaults={"codigo_hex": hex_})

            # Tallas: solo si el producto aún no tiene (para no pisar el stock que edite el admin)
            if not producto.tallas.exists():
                tallas = item.get("tallas") or [("Única", None, None)]
                for orden, (nombre, minimo, maximo) in enumerate(tallas):
                    Talla.objects.create(producto=producto, nombre=nombre, medida_min=minimo,
                                         medida_max=maximo, stock=10, orden=orden)

            # Fotos: solo si el producto aún no tiene fotos
            if not producto.fotos.exists():
                for orden, (archivo, color_nombre) in enumerate(item.get("fotos", [])):
                    ruta = CARPETA_FOTOS / archivo
                    if not ruta.exists():
                        self.stdout.write(self.style.WARNING(f"  Falta la foto {archivo}"))
                        continue
                    color = producto.colores.filter(nombre=color_nombre).first() if color_nombre else None
                    foto = FotoProducto(producto=producto, color=color, orden=orden)
                    with ruta.open("rb") as f:
                        foto.imagen.save(archivo, File(f), save=True)
                    fotos_subidas += 1

        self.stdout.write(self.style.SUCCESS(
            f"Catálogo listo: {len(CATALOGO)} productos ({nuevos} nuevos), {fotos_subidas} fotos subidas."))
