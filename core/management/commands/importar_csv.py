import csv
from decimal import Decimal
from django.core.management.base import BaseCommand
from core.models import Producto


class Command(BaseCommand):
    help = "Importa productos desde un CSV"

    def add_arguments(self, parser):
        parser.add_argument("archivo", type=str)

    def handle(self, *args, **kwargs):
        archivo = kwargs["archivo"]

        with open(archivo, newline="") as file:
            reader = csv.DictReader(file)

            count = 0

            for row in reader:
                Producto.objects.get_or_create(
                    part_number=row["part_number"],
                    defaults={
                        "nombre": row.get("nombre", "Aluminum Product"),
                        "tipo": row["tipo"],
                        "aleacion": row["aleacion"],
                        "diametro": Decimal(row["diametro"]) if row.get("diametro") else None,
                        "ancho": Decimal(row["ancho"]) if row.get("ancho") else None,
                        "alto": Decimal(row["alto"]) if row.get("alto") else None,
                        "peso_pie": Decimal(row["peso_pie"]),
                        "peso_pieza": Decimal(row["peso_pieza"]),
                    }
                )
                count += 1

        self.stdout.write(self.style.SUCCESS(f"{count} productos importados correctamente."))