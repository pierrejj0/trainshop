from django.contrib import admin
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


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
    caracteristicas = models.TextField(blank=True, help_text="Una característica por línea")
    ideal_para = models.CharField("ideal para", max_length=200, blank=True)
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

    def get_absolute_url(self):
        return reverse("tienda:detalle", args=[self.slug])

    def lista_caracteristicas(self):
        """Convierte el texto (una por línea) en una lista para mostrarla con viñetas."""
        return [linea.strip() for linea in self.caracteristicas.splitlines() if linea.strip()]

    @property
    def en_oferta(self):
        return self.precio_oferta is not None and self.precio_oferta < self.precio

    @property
    def precio_final(self):
        return self.precio_oferta if self.en_oferta else self.precio

    @admin.display(description="Stock")
    def stock_total(self):
        return sum(t.stock for t in self.tallas.all())  # type: ignore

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


# =========================================================
#  PEDIDOS (se crean al finalizar la compra)
# =========================================================
class Pedido(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = "pendiente", "Pendiente de pago"
        PAGADO = "pagado", "Pagado"
        ENVIADO = "enviado", "Enviado"
        ENTREGADO = "entregado", "Entregado"
        CANCELADO = "cancelado", "Cancelado"

    class MetodoEntrega(models.TextChoices):
        DOMICILIO = "domicilio", "Envío a domicilio"
        RETIRO = "retiro", "Retiro en el domicilio de la tienda"

    class MetodoPago(models.TextChoices):
        TARJETA = "tarjeta", "Tarjeta de crédito o débito"
        TRANSFERENCIA = "transferencia", "Transferencia bancaria"
        DEPOSITO = "deposito", "Depósito bancario"
        EFECTIVO = "efectivo", "Efectivo contra entrega"

    # Cliente
    nombre = models.CharField("nombre completo", max_length=120)
    telefono = models.CharField("teléfono / WhatsApp", max_length=20)
    correo = models.EmailField(blank=True)

    # Entrega
    metodo_entrega = models.CharField(max_length=10, choices=MetodoEntrega.choices, default=MetodoEntrega.DOMICILIO)
    provincia = models.CharField(max_length=60, blank=True)
    ciudad = models.CharField("ciudad o cantón", max_length=60, blank=True)
    sector = models.CharField("sector o parroquia", max_length=80, blank=True)
    direccion = models.CharField("dirección exacta", max_length=200, blank=True)
    referencia = models.CharField(max_length=200, blank=True)

    # Pago y totales
    metodo_pago = models.CharField(max_length=15, choices=MetodoPago.choices, default=MetodoPago.TARJETA)
    # Pago con tarjeta SIMULADO: solo se guarda una referencia, NUNCA datos de la tarjeta
    referencia_pago = models.CharField("referencia del pago", max_length=30, blank=True)
    pagado_en = models.DateTimeField("pagado el", null=True, blank=True)
    notas = models.TextField(blank=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    envio = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.PENDIENTE)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-creado"]

    @property
    def numero(self):
        return f"TS-{self.pk:04d}"

    def __str__(self):
        return f"Pedido {self.numero} - {self.nombre}"


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name="items")
    producto = models.ForeignKey(Producto, on_delete=models.SET_NULL, null=True)
    # Se copian nombre y precio: si mañana el producto cambia, el pedido antiguo NO debe cambiar
    nombre_producto = models.CharField(max_length=120)
    talla = models.CharField(max_length=10, blank=True)
    color = models.CharField(max_length=40, blank=True)
    precio = models.DecimalField(max_digits=8, decimal_places=2)
    cantidad = models.PositiveIntegerField(default=1)

    class Meta:
        verbose_name = "producto del pedido"
        verbose_name_plural = "productos del pedido"

    @property
    def subtotal(self):
        return self.precio * self.cantidad

    def __str__(self):
        return f"{self.cantidad} x {self.nombre_producto}"
