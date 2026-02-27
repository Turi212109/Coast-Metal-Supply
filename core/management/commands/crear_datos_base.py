from django.core.management.base import BaseCommand
from core.models import Categoria, Aleacion, Proceso


class Command(BaseCommand):
    help = "Crea categorías, aleaciones y procesos base"

    def handle(self, *args, **kwargs):

        categorias = [
            "Rod",
            "Hexagon Bar",
            "Square Bar",
            "Rectangular Bar",
        ]

        aleaciones = [
            "6061-T6511",
            "7075-T6511",
            "2024-T3511",
            "6020-T6511",
        ]

        procesos = [
            "Extruded",
            "Cold Finished",
        ]

        for c in categorias:
            Categoria.objects.get_or_create(nombre=c)

        for a in aleaciones:
            Aleacion.objects.get_or_create(nombre=a)

        for p in procesos:
            Proceso.objects.get_or_create(nombre=p)

        self.stdout.write(self.style.SUCCESS("Datos base creados correctamente."))

