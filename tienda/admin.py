from django.contrib import admin

from .models import Categoria, Color, FotoProducto, ItemPedido, Pedido, Producto, Talla

admin.site.site_header = "Train Shop · Administración"
admin.site.site_title = "Train Shop"
admin.site.index_title = "Panel de la tienda"


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ["nombre", "slug"]
    prepopulated_fields = {"slug": ["nombre"]}


class ColorInline(admin.TabularInline):
    model = Color
    extra = 1


class TallaInline(admin.TabularInline):
    model = Talla
    extra = 1


class FotoInline(admin.TabularInline):
    model = FotoProducto
    extra = 1


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ["nombre", "categoria", "precio", "precio_oferta", "stock_total", "destacado", "activo"]
    list_filter = ["categoria", "tipo_medida", "destacado", "activo"]
    list_editable = ["precio", "destacado", "activo"]
    search_fields = ["nombre", "descripcion"]
    prepopulated_fields = {"slug": ["nombre"]}
    inlines = [ColorInline, TallaInline, FotoInline]


# ---------------- Pedidos ----------------
class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0
    readonly_fields = ["nombre_producto", "talla", "color", "precio", "cantidad"]
    fields = readonly_fields
    can_delete = False


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ["numero", "nombre", "telefono", "ciudad", "total", "metodo_pago", "estado", "creado"]
    list_display_links = ["numero", "nombre"]
    list_filter = ["estado", "metodo_pago", "metodo_entrega", "creado"]
    list_editable = ["estado"]
    search_fields = ["nombre", "telefono", "ciudad"]
    readonly_fields = ["subtotal", "envio", "total", "referencia_pago", "pagado_en", "creado"]
    inlines = [ItemPedidoInline]
    fieldsets = [
        ("Cliente", {"fields": ["nombre", "telefono", "correo"]}),
        ("Entrega", {"fields": ["metodo_entrega", "provincia", "ciudad", "sector", "direccion", "referencia"]}),
        ("Pago", {"fields": ["metodo_pago", "referencia_pago", "pagado_en", "subtotal", "envio", "total", "estado", "notas", "creado"]}),
    ]

    @admin.display(description="N.º pedido")
    def numero(self, obj):
        return obj.numero
