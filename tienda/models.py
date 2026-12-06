from django.db import models
from django.utils.text import slugify
from django.contrib import admin

class Categoria(models.Model):
    nombre = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True, blank=True)

    class Meta:
        verbose_name = "categoría"
        verbose_name_plural = "categorías"
        ordering = ["nombre"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    # Define qué medida usa el probador virtual para este producto
    class TipoMedida(models.TextChoices):
        SIN_TALLA = "ninguna", "No aplica (tomatodos, sogas, ligas)"
        TALLA_UNICA = "unica", "Talla única / ajustable"
        SUPERIOR = "superior", "Ropa superior (pecho/busto)"
        INFERIOR = "inferior", "Ropa inferior (cintura y cadera)"
        CINTURA = "cintura", "Cinturón (cintura)"
        MANO = "mano", "Guantes (contorno de mano)"
        BRAZO = "brazo", "Coderas (contorno de brazo)"
        RODILLA = "rodilla", "Rodilleras (contorno de rodilla)"

    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name="productos")
    nombre = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    descripcion = models.TextField(blank=True)
    precio = models.DecimalField(max_digits=8, decimal_places=2)
    precio_oferta = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    tipo_medida = models.CharField(max_length=10, choices=TipoMedida.choices, default=TipoMedida.SIN_TALLA)
    destacado = models.BooleanField(default=False, help_text="Aparece en el carrusel del inicio")
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-creado"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)

    @property
    def en_oferta(self):
        return self.precio_oferta is not None and self.precio_oferta < self.precio

    @property
    def precio_final(self):
        return self.precio_oferta if self.en_oferta else self.precio

    @admin.display(description="Stock")
    def stock_total(self):
        return sum(t.stock for t in self.tallas.all()) # type: ignore

    def __str__(self):
        return self.nombre


class Color(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name="colores")
    nombre = models.CharField(max_length=40)
    codigo_hex = models.CharField(max_length=7, default="#000000", help_text="Ej: #FF69B4")

    class Meta:
        verbose_name_plural = "colores"

    def __str__(self):
        return f"{self.producto.nombre} - {self.nombre}"


class FotoProducto(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name="fotos")
    imagen = models.ImageField(upload_to="productos/")
    color = models.ForeignKey(Color, on_delete=models.SET_NULL, null=True, blank=True)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = "foto"
        ordering = ["orden"]

    def __str__(self):
        return f"Foto {self.orden} de {self.producto.nombre}"


class Talla(models.Model):
    """Cada fila es una talla Y su rango de medida (la tabla de tallas).
    Productos sin talla: crear una sola fila llamada 'Única' para llevar el stock."""
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name="tallas")
    nombre = models.CharField(max_length=10, help_text="S, M, L, XL, Única...")
    medida_min = models.DecimalField("medida mín. (cm)", max_digits=5, decimal_places=1, null=True, blank=True)
    medida_max = models.DecimalField("medida máx. (cm)", max_digits=5, decimal_places=1, null=True, blank=True)
    stock = models.PositiveIntegerField(default=0)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["orden"]
        unique_together = ["producto", "nombre"]

    def __str__(self):
        return f"{self.producto.nombre} - {self.nombre}"
