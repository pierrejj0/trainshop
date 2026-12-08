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
TALLAS_RODILLA = [("S", 30, 33), ("M", 33, 36), ("L", 36, 39), ("XL", 39, 42)]
# Ropa: tablas ESTÁNDAR de referencia (pecho o cintura en cm) hasta tener las del proveedor
PECHO_MUJER = [("XS", 78, 82), ("S", 82, 86), ("M", 86, 92), ("L", 92, 98), ("XL", 98, 104)]
PECHO_UNISEX = [("S", 86, 92), ("M", 92, 100), ("L", 100, 108), ("XL", 108, 116)]
PECHO_HOMBRE = [("S", 88, 94), ("M", 94, 102), ("L", 102, 110), ("XL", 110, 118)]
CINTURA_MUJER = [("XS", 58, 63), ("S", 63, 68), ("M", 68, 74), ("L", 74, 80), ("XL", 80, 86)]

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
     "fotos": [("rodillera-winner-1.jpg", "Rojo con negro"), ("rodillera-winner-2.jpg", "Rojo con negro"),
               ("rodillera-winner-3.jpg", "Plomo con negro"), ("rodillera-winner-4.jpg", "Plomo con negro"),
               ("rodillera-potencia-1.jpg", "Rojo con negro")]},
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
     "fotos": [("straps-mute-amarillo-1.jpg", "Amarillo"), ("straps-mute-amarillo-2.jpg", "Amarillo"),
               ("straps-mute-amarillo-4.jpg", "Amarillo"), ("straps-mute-fucsia-1.jpg", "Fucsia"),
               ("straps-mute-fucsia-2.jpg", "Fucsia"), ("straps-munequera-fucsia.jpg", "Fucsia"),
               ("straps-munequera-amarillo.jpg", "Amarillo")]},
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
    # =====================================================
    #  NUEVOS (fotos de la dueña, 7 dic 2026)
    #  PRECIOS SIMULADOS para la expo: reemplazar por los reales
    # =====================================================
    {"categoria": "Cinturones", "nombre": "Cinturón Primate Boost", "precio": "25", "destacado": True,
     "descripcion": "Cinturón de levantamiento Primate Boost con hebilla de doble pin e interior de gamuza.",
     "caracteristicas": "Marca Primate Boost\nHebilla metálica de doble pin\nInterior de gamuza\nTallas de XS a XL\nColores: rosa, negro y lila",
     "ideal_para": "Sentadilla, peso muerto y press: soporte firme para la zona lumbar.",
     "tipo": T.CINTURA, "tallas": TALLAS_CINTURON,
     "colores": [("Rosa", "#F48FB1"), NEGRO, ("Lila", "#C5A3E0")],
     "fotos": [("cinturon-primate-rosa-1.jpg", "Rosa"), ("cinturon-primate-rosa-3.jpg", "Rosa"), ("cinturon-primate-rosa-4.jpg", "Rosa"),
               ("cinturon-primate-negro-1.jpg", "Negro"), ("cinturon-primate-negro-2.jpg", "Negro"), ("cinturon-primate-negro-3.jpg", "Negro"),
               ("cinturon-primate-lila-1.jpg", "Lila"), ("cinturon-primate-lila-3.jpg", "Lila"), ("cinturon-primate-lila-4.jpg", "Lila")]},
    {"categoria": "Rodilleras y coderas", "nombre": "Rodilleras de neopreno rosa", "precio": "15",
     "descripcion": "Rodilleras tipo manga de neopreno grueso. Precio por par.",
     "caracteristicas": "Neopreno grueso\nPrecio por par\nTallas de S a XL\nEncuentra tu talla con el probador virtual",
     "ideal_para": "Sentadillas y crossfit: compresión, calor y estabilidad en la rodilla.",
     "tipo": T.RODILLA, "tallas": TALLAS_RODILLA, "colores": [("Rosa", "#F8BBD0")],
     "fotos": [("rodillera-neopreno-rosa-1.jpg", "Rosa"), ("rodillera-neopreno-rosa-2.jpg", "Rosa"),
               ("rodillera-neopreno-rosa-3.jpg", "Rosa"), ("rodillera-neopreno-rosa-4.jpg", "Rosa")]},
    {"categoria": "Rodilleras y coderas", "nombre": "Rodilleras GFX", "precio": "20",
     "descripcion": "Rodilleras tipo manga marca GFX, de neopreno. Precio por par.",
     "caracteristicas": "Marca GFX\nNeopreno\nPrecio por par\nTallas de S a XL\nEncuentra tu talla con el probador virtual",
     "ideal_para": "Sentadillas pesadas y powerlifting: compresión y estabilidad.",
     "tipo": T.RODILLA, "tallas": TALLAS_RODILLA, "colores": [NEGRO],
     "fotos": [("rodillera-gfx-negra-1.jpg", "Negro"), ("rodillera-gfx-negra-2.jpg", "Negro"),
               ("rodillera-gfx-negra-3.jpg", "Negro"), ("rodillera-gfx-negra-4.jpg", "Negro")]},
    {"categoria": "Muñequeras y straps", "nombre": "Muñequeras camuflaje", "precio": "10",
     "descripcion": "Muñequeras de soporte con estampado camuflaje, lazo para el pulgar y cierre de velcro.",
     "caracteristicas": "Estampado camuflaje\nLazo para el pulgar\nCierre de velcro\nColores: arena, gris y rosa",
     "ideal_para": "Press de banca, press militar y movimientos de empuje pesados.",
     "tipo": T.TALLA_UNICA,
     "colores": [("Camuflaje arena", "#C2A27A"), ("Camuflaje gris", "#9E9E9E"), ("Camuflaje rosa", "#EC407A")],
     "fotos": [("munequera-camuflaje-grupo-1.jpg", None), ("munequera-camuflaje-arena-1.jpg", "Camuflaje arena"),
               ("munequera-camuflaje-arena-2.jpg", "Camuflaje arena"), ("munequera-camuflaje-gris-1.jpg", "Camuflaje gris"),
               ("munequera-camuflaje-gris-3.jpg", "Camuflaje gris"), ("munequera-camuflaje-rosa-2.jpg", "Camuflaje rosa"),
               ("munequera-camuflaje-rosa-3.jpg", "Camuflaje rosa")]},
    # ---------- Ropa ----------
    {"categoria": "Camisetas y tops", "nombre": "Camiseta deportiva mujer rosa palo", "precio": "14", "destacado": True,
     "descripcion": "Camiseta deportiva de mujer, ajustada y de tela elástica.",
     "caracteristicas": "Para mujer\nCorte ajustado\nTela elástica\nTallas de XS a XL\nEncuentra tu talla con el probador virtual",
     "ideal_para": "Entrenamiento de fuerza, cardio y uso diario.",
     "tipo": T.SUPERIOR, "tallas": PECHO_MUJER, "colores": [("Rosa palo", "#E8C9B8")],
     "fotos": [("camiseta-rosa-palo-1.jpg", "Rosa palo"), ("camiseta-rosa-palo-2.jpg", "Rosa palo"),
               ("camiseta-rosa-palo-3.jpg", "Rosa palo"), ("camiseta-rosa-palo-4.jpg", "Rosa palo")]},
    {"categoria": "Camisetas y tops", "nombre": "Camiseta deportiva unisex azul marino", "precio": "15",
     "descripcion": "Camiseta deportiva unisex con cuello alto.",
     "caracteristicas": "Unisex\nCuello alto\nTallas de S a XL\nEncuentra tu talla con el probador virtual",
     "ideal_para": "Entrenamiento en el gimnasio y uso diario.",
     "tipo": T.SUPERIOR, "tallas": PECHO_UNISEX, "colores": [("Azul marino", "#1F2A5A")],
     "fotos": [("camiseta-azul-marino-1.jpg", "Azul marino"), ("camiseta-azul-marino-2.jpg", "Azul marino"),
               ("camiseta-azul-marino-3.jpg", "Azul marino")]},
    {"categoria": "Camisetas y tops", "nombre": "Camiseta deportiva hombre negra", "precio": "15",
     "descripcion": "Camiseta deportiva de hombre, corte clásico.",
     "caracteristicas": "Para hombre\nCorte clásico\nTallas de S a XL\nEncuentra tu talla con el probador virtual",
     "ideal_para": "Entrenamiento de fuerza y uso diario.",
     "tipo": T.SUPERIOR, "tallas": PECHO_HOMBRE, "colores": [NEGRO],
     "fotos": [("camiseta-negra-1.jpg", "Negro"), ("camiseta-negra-2.jpg", "Negro")]},
    {"categoria": "Conjuntos y enterizos", "nombre": "Enterizo deportivo mujer blanco", "precio": "22", "destacado": True,
     "descripcion": "Enterizo deportivo de mujer con escote en V y short integrado.",
     "caracteristicas": "Para mujer\nEscote en V\nShort integrado\nTallas de XS a XL\nEncuentra tu talla con el probador virtual",
     "ideal_para": "Yoga, pilates, entrenamiento funcional y uso diario.",
     "tipo": T.SUPERIOR, "tallas": PECHO_MUJER, "colores": [("Blanco", "#FFFFFF")],
     "fotos": [("enterizo-blanco-1.jpg", "Blanco"), ("enterizo-blanco-2.jpg", "Blanco"),
               ("enterizo-blanco-3.jpg", "Blanco"), ("enterizo-blanco-4.jpg", "Blanco")]},
    {"categoria": "Shorts y faldas", "nombre": "Falda short plisada lila", "precio": "16",
     "descripcion": "Falda deportiva plisada de mujer con short interior.",
     "caracteristicas": "Para mujer\nPlisada\nShort interior\nTallas de XS a XL\nEncuentra tu talla con el probador virtual",
     "ideal_para": "Tenis, pádel, entrenamiento y uso diario.",
     "tipo": T.INFERIOR, "tallas": CINTURA_MUJER, "colores": [("Lila", "#E1BEE7")],
     "fotos": [("falda-short-lila-1.jpg", "Lila"), ("falda-short-lila-2.jpg", "Lila")]},
    {"categoria": "Shorts y faldas", "nombre": "Short deportivo mujer celeste", "precio": "13",
     "descripcion": "Short deportivo de mujer, ajustado y con fruncido posterior.",
     "caracteristicas": "Para mujer\nCorte ajustado\nFruncido posterior\nTallas de XS a XL\nEncuentra tu talla con el probador virtual",
     "ideal_para": "Entrenamiento de glúteos y pierna, cardio y uso diario.",
     "tipo": T.INFERIOR, "tallas": CINTURA_MUJER, "colores": [("Celeste", "#90CAF9")],
     "fotos": [("short-celeste-1.jpg", "Celeste")]},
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

            # Fotos: se agregan las que falten (sin duplicar) y se ordenan según la lista
            for orden, (archivo, color_nombre) in enumerate(item.get("fotos", [])):
                nombre_base = Path(archivo).stem
                foto = producto.fotos.filter(imagen__contains=nombre_base).first()
                if foto is None:
                    ruta = CARPETA_FOTOS / archivo
                    if not ruta.exists():
                        self.stdout.write(self.style.WARNING(f"  Falta la foto {archivo}"))
                        continue
                    color = producto.colores.filter(nombre=color_nombre).first() if color_nombre else None
                    foto = FotoProducto(producto=producto, color=color, orden=orden)
                    with ruta.open("rb") as f:
                        foto.imagen.save(archivo, File(f), save=True)
                    fotos_subidas += 1
                elif foto.orden != orden:
                    foto.orden = orden
                    foto.save(update_fields=["orden"])

        self.stdout.write(self.style.SUCCESS(
            f"Catálogo listo: {len(CATALOGO)} productos ({nuevos} nuevos), {fotos_subidas} fotos subidas."))
