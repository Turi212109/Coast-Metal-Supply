from django.contrib import admin
from django.urls import path
from core.views import home, catalogo, cotizacion, agregar_ajax, eliminar_cotizacion

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('catalogo/', catalogo, name='catalogo'),
    path('cotizacion/', cotizacion, name='cotizacion'),
    path('agregar-ajax/<int:producto_id>/', agregar_ajax, name='agregar_ajax'),
    path("eliminar/<int:producto_id>/", eliminar_cotizacion, name="eliminar_cotizacion"),

]
