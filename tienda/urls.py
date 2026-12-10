from django.urls import path

from . import views

app_name = "tienda"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("catalogo/", views.catalogo, name="catalogo"),
    path("producto/<slug:slug>/", views.detalle_producto, name="detalle"),
    path("probador/", views.probador_lista, name="probador_lista"),
    path("probador/borrar/", views.borrar_medidas, name="borrar_medidas"),
    path("probador/<slug:slug>/", views.probador, name="probador"),
    path("carrito/", views.carrito_ver, name="carrito"),
    path("carrito/agregar/", views.carrito_agregar, name="carrito_agregar"),
    path("carrito/actualizar/", views.carrito_actualizar, name="carrito_actualizar"),
    path("checkout/", views.checkout, name="checkout"),
    path("pedido/<int:pk>/", views.confirmacion, name="confirmacion"),
    path("pedido/<int:pk>/pagar/", views.pagar, name="pagar"),
    path("pedido/<int:pk>/cambiar-metodo/", views.cambiar_metodo, name="cambiar_metodo"),
    path("mis-pedidos/", views.mis_pedidos, name="mis_pedidos"),
    path("consultar-pedido/", views.consultar_pedido, name="consultar_pedido"),
]
