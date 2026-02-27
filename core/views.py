from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.db.models import Q
from django.core.paginator import Paginator
from django.conf import settings
from django.core.mail import send_mail
from django.contrib import messages
from django.http import HttpResponse
from .models import Producto, Cotizacion, CotizacionItem
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from io import BytesIO
from django.core.mail import EmailMessage


def home(request):
    return render(request, "home.html")


def catalogo(request):
    productos = Producto.objects.all()

    query = request.GET.get("q")
    if query:
        productos = productos.filter(Q(part_number__icontains=query))

    tipo = request.GET.get("tipo")
    if tipo:
        productos = productos.filter(tipo=tipo)

    aleacion = request.GET.get("aleacion")
    if aleacion:
        productos = productos.filter(aleacion=aleacion)

    total_filtrados = productos.count()
    total_productos = Producto.objects.count()

    paginator = Paginator(productos, 20)
    page_number = request.GET.get("page")
    productos_page = paginator.get_page(page_number)

    aleaciones = Producto.objects.values_list("aleacion", flat=True).distinct()

    context = {
        "productos": productos_page,
        "query": query,
        "tipo_selected": tipo,
        "aleacion_selected": aleacion,
        "aleaciones": aleaciones,
        "total_productos": total_productos,
        "total_filtrados": total_filtrados,

    }

    return render(request, "catalogo.html", context)


def agregar_ajax(request, producto_id):
    if request.method == "POST":

        cantidad = float(request.POST.get("cantidad", 1))

        carrito = request.session.get("carrito", {})

        if str(producto_id) in carrito:
            carrito[str(producto_id)]["cantidad"] += cantidad
        else:
            carrito[str(producto_id)] = {
                "cantidad": cantidad,
                "unidad": "pieza"
            }

        request.session["carrito"] = carrito
        request.session.modified = True

        return JsonResponse({
            "success": True,
            "total": len(carrito)
        })

    return JsonResponse({"success": False})


def cotizacion(request):
    carrito = request.session.get("carrito", {})
    items = []
    total_items = 0

    for producto_id, datos in carrito.items():
        producto = get_object_or_404(Producto, id=producto_id)

        cantidad = float(datos["cantidad"])
        unidad = datos.get("unidad", "pieza")

        items.append({
            "producto": producto,
            "cantidad": cantidad,
            "unidad": unidad
        })

        total_items += cantidad

    # -------- POST --------
    if request.method == "POST":
        if request.method == "POST":

            nombre = request.POST.get("nombre")
            empresa = request.POST.get("empresa")
            email = request.POST.get("email")
            telefono = request.POST.get("telefono")
            mensaje = request.POST.get("mensaje")

            # Crear cotización en BD
            cotizacion_obj = Cotizacion.objects.create(
                nombre=nombre,
                empresa=empresa,
                email=email,
                telefono=telefono,
                mensaje=mensaje
            )

            for item in items:
                CotizacionItem.objects.create(
                    cotizacion=cotizacion_obj,
                    producto=item["producto"],
                    cantidad=item["cantidad"],
                    unidad=item["unidad"]
                )

            # GENERAR PDF EN MEMORIA
            buffer = BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=letter)
            elements = []

            styles = getSampleStyleSheet()

            elements.append(Paragraph("COAST METAL SUPPLY", styles["Heading1"]))
            elements.append(Spacer(1, 12))

            elements.append(Paragraph(f"Cliente: {nombre}", styles["Normal"]))
            elements.append(Paragraph(f"Empresa: {empresa}", styles["Normal"]))
            elements.append(Paragraph(f"Correo: {email}", styles["Normal"]))
            elements.append(Paragraph(f"Teléfono: {telefono}", styles["Normal"]))
            elements.append(Spacer(1, 12))

            data = [["Parte", "Aleación", "Cantidad", "Unidad"]]

            for item in items:
                data.append([
                    item["producto"].part_number,
                    item["producto"].aleacion,
                    str(item["cantidad"]),
                    item["unidad"]
                ])

            table = Table(data, colWidths=[1.5 * inch] * 4)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))

            elements.append(table)

            doc.build(elements)

            pdf = buffer.getvalue()
            buffer.close()

            # ENVIAR CORREO CON PDF ADJUNTO
            email_message = EmailMessage(
                subject="Nueva solicitud de cotización",
                body="Adjunto encontrarás la cotización en formato PDF.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=["arturos@coastaluminum.com"],
            )

            email_message.attach(
                f"Cotizacion_{cotizacion_obj.id}.pdf",
                pdf,
                "application/pdf"
            )

            email_message.send()

            # Limpiar carrito
            request.session["carrito"] = {}
            request.session.modified = True

            # DEVOLVER PDF AL USUARIO PARA DESCARGA
            response = HttpResponse(pdf, content_type="application/pdf")
            response['Content-Disposition'] = f'attachment; filename="Cotizacion_{cotizacion_obj.id}.pdf"'

            return response

    # -------- GET --------
    context = {
        "items": items,
        "total_items": total_items
    }

    return render(request, "cotizacion.html", context)


def eliminar_cotizacion(request, producto_id):
    carrito = request.session.get("carrito", {})

    if str(producto_id) in carrito:
        del carrito[str(producto_id)]
        request.session["carrito"] = carrito
        request.session.modified = True

    return redirect("cotizacion")
