from django.db import models


class Categoria(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre


class Aleacion(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre


class Proceso(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    TIPO_CHOICES = [
        ('ROD', 'Rod'),
        ('HEX', 'Hexagon Bar'),
        ('SQ', 'Square Bar'),
        ('RECT', 'Rectangular Bar'),
    ]

    nombre = models.CharField(max_length=200)
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES)
    aleacion = models.CharField(max_length=50)  # 6061-T6511, 7075-T6 etc
    part_number = models.CharField(max_length=50, unique=True)
    diametro = models.DecimalField(max_digits=6, decimal_places=3, null=True, blank=True)
    ancho = models.DecimalField(max_digits=6, decimal_places=3, null=True, blank=True)
    alto = models.DecimalField(max_digits=6, decimal_places=3, null=True, blank=True)
    peso_pie = models.DecimalField(max_digits=10, decimal_places=3, null=True, blank=True)
    peso_pieza = models.DecimalField(max_digits=10, decimal_places=3, null=True, blank=True)

    def __str__(self):
        return f"{self.part_number} | {self.get_tipo_display()} | {self.aleacion}"


class Cotizacion(models.Model):
    nombre = models.CharField(max_length=200)
    empresa = models.CharField(max_length=200, blank=True)
    email = models.EmailField()
    telefono = models.CharField(max_length=50, blank=True)
    mensaje = models.TextField(blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Cotización de {self.nombre} - {self.fecha}"


class CotizacionItem(models.Model):
    cotizacion = models.ForeignKey(Cotizacion, on_delete=models.CASCADE, related_name="items")
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.CharField(max_length=50)
    unidad = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.producto.nombre} - {self.cantidad} {self.unidad}"
