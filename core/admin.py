from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Categoria, Aleacion, Proceso, Producto, Cotizacion, CotizacionItem

admin.site.register(Categoria)
admin.site.register(Aleacion)
admin.site.register(Proceso)
admin.site.register(Producto)
admin.site.register(Cotizacion)
admin.site.register(CotizacionItem)






