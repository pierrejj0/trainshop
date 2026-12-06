from django.contrib import admin
from .models import Categoria, Producto, Color, FotoProducto, Talla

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