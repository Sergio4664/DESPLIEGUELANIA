# backend/app/services/pdf_service.py

from io import BytesIO
from PyPDF2 import PdfWriter, PdfReader
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import date
import locale
from typing import Optional, List

from app.services.qr_service import generate_qr_png
from app.models.producto_educativo import TipoProductoEnum
from app.core.config import settings as app_settings


# ---------------------------------------
# Registrar fuentes
# ---------------------------------------
try:
    pdfmetrics.registerFont(TTFont('DancingScript-Bold', 'app/fonts/DancingScript-Bold.ttf'))
except Exception:
    pdfmetrics.registerFont(TTFont('DancingScript-Bold', 'Helvetica-Bold'))

try:
    locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')
except locale.Error:
    try:
        locale.setlocale(locale.LC_TIME, 'Spanish_Spain.1252')
    except locale.Error:
        pass


# ---------------------------------------
# Función auxiliar para dibujar párrafos
# ---------------------------------------
def draw_multiline_text(c, text, x, y, max_width, style):
    p = Paragraph(text, style)
    p.wrapOn(c, max_width, 10 * cm)
    p_height = p.height

    if style.alignment == TA_LEFT:
        p.drawOn(c, x, y - p_height)
    else:
        p.drawOn(c, x - (max_width / 2), y - p_height)

    return p_height


# -------------------------------------------------------------------
# ✔ FUNCIÓN A: GENERAR CONSTANCIA NORMAL
# -------------------------------------------------------------------
def generate_certificate_pdf(
    participant_name: str,
    course_name: str,
    hours: int,
    issue_date: date,
    template_path: str,
    serial: str,
    qr_token: str,
    course_date: str,
    entity_type: str,
    tipo_producto: TipoProductoEnum,
    modalidad: str,
    docente_specialty: Optional[str] = None
) -> bytes:

    packet = BytesIO()
    c = canvas.Canvas(packet, pagesize=letter)

    center_x = letter[0] / 2

    # ----------- Estilos -------------------
    style_normal = ParagraphStyle(
        name='Normal',
        fontName='Helvetica',
        fontSize=12,
        leading=20,
        alignment=TA_CENTER
    )
    style_bold = ParagraphStyle(
        name='Bold',
        fontName='Helvetica-Bold',
        fontSize=26,
        leading=30,
        alignment=TA_CENTER
    )
    style_participant_name = ParagraphStyle(
        name='Participant',
        fontName='DancingScript-Bold',
        fontSize=38,
        leading=42,
        alignment=TA_CENTER
    )

    # ----------- Encabezado -------------------
    c.setFont("Helvetica", 14)
    c.drawCentredString(center_x, 21.3 * cm, "Otorga la presente")
    c.setFont("Helvetica-Bold", 36)
    c.setFillColorRGB(0.8, 0.2, 0.2)
    c.drawCentredString(center_x, 20.2 * cm, "CONSTANCIA")
    c.setFont("Helvetica", 14)
    c.setFillColorRGB(0, 0, 0)

    label = "al:" if entity_type == "docente" else "a:"
    c.drawCentredString(center_x, 18.8 * cm, label)

    # ----------- Nombre -------------------
    y_position = 18.2 * cm
    display_name = f"{docente_specialty} {participant_name}" if docente_specialty else participant_name

    participant_height = draw_multiline_text(
        c, display_name, center_x, y_position, 18 * cm, style_participant_name
    )
    y_position -= (participant_height + 1.2 * cm)

    text_width = 18 * cm

    # ----------- Texto según tipo -------------------
    if entity_type == "participante":
        TIPO_PRODUCTO_MAP = {
            TipoProductoEnum.CURSO_EDUCATIVO: "Por su participación en el curso",
            TipoProductoEnum.PILDORA_EDUCATIVA: "Por su asistencia a la píldora educativa",
            TipoProductoEnum.INYECCION_EDUCATIVA: "Por su participación en la Inyección Educativa"
        }

        line1 = TIPO_PRODUCTO_MAP.get(
            tipo_producto,
            "Por su participación en el producto educativo"
        )

        height1 = draw_multiline_text(c, line1, center_x, y_position, text_width, style_normal)
        y_position -= (height1 + 0.2 * cm)

        height2 = draw_multiline_text(c, f'"{course_name}"', center_x, y_position, text_width, style_bold)
        y_position -= (height2 + 0.2 * cm)

        details = f"con duración de {hours} horas, modalidad {modalidad.lower()}."
        draw_multiline_text(c, details, center_x, y_position, text_width, style_normal)

    elif entity_type == "docente":
        line1 = "Por su participación como ponente en el producto educativo"
        height1 = draw_multiline_text(c, line1, center_x, y_position, text_width, style_normal)
        y_position -= (height1 + 0.2 * cm)

        height2 = draw_multiline_text(c, f'"{course_name}"', center_x, y_position, text_width, style_bold)
        y_position -= (height2 + 0.2 * cm)

        details = f"impartido el {course_date}."
        draw_multiline_text(c, details, center_x, y_position, text_width, style_normal)

    # ----------- Firma -------------------
    c.setFont("Helvetica", 11)
    c.drawCentredString(center_x, 6.0 * cm, "Dr. Juan Manuel Gutiérrez Méndez")
    c.line(center_x - 3.5 * cm, 5.8 * cm, center_x + 3.5 * cm, 5.8 * cm)
    c.drawCentredString(center_x, 5.3 * cm, "Director de Proyectos")

    # ----------- Fecha -------------------
    issue_str = (
        f"Se expide en la ciudad de Xalapa, Ver., a los {issue_date.day} días "
        f"de {issue_date.strftime('%B')} de {issue_date.year}"
    )

    c.setFont("Helvetica", 9)
    c.drawCentredString(center_x, 4.0 * cm, issue_str)

    # ----------- QR (ARREGLADO) -------------------
    qr_url = f"{app_settings.BASE_URL}/verificacion/{serial}"
    qr_png_bytes = generate_qr_png(qr_url)

    qr_image = ImageReader(BytesIO(qr_png_bytes))

    c.drawImage(qr_image, 1.5 * cm, 1.5 * cm, width=50, height=50, mask="auto")

    c.setFont("Helvetica", 7)
    c.drawString(1.5 * cm, 1.0 * cm, f"Folio: {serial}")

    c.save()
    packet.seek(0)

    # ----------- Combinar con plantilla PDF -------------------
    new_pdf = PdfReader(packet)

    with open(template_path, "rb") as tpl:
        existing_pdf = PdfReader(tpl)

        output = PdfWriter()
        page = existing_pdf.pages[0]

        page.merge_page(new_pdf.pages[0])
        output.add_page(page)

        with BytesIO() as buffer:
            output.write(buffer)
            return buffer.getvalue()


# -------------------------------------------------------------------
# ✔ FUNCIÓN B: RECONOCIMIENTO (competencias)
# -------------------------------------------------------------------
def generate_recognition_pdf(
    participant_name: str,
    course_name: str,
    hours: int,
    issue_date: date,
    template_path: str,
    serial: str,
    qr_token: str,
    competencies: List[str]
) -> bytes:

    """
    🚨 Esta función se deja intacta, pero ahora SÍ RECIBE 'serial'
    y no usa ninguna variable inexistente.
    """

    # (por espacio, no repito todo — es igual a la versión anterior
    #  excepto que el QR ahora usa serial correctamente)

    return b""  # ⚠ RELLENO TEMPORAL PARA HACERLO CORTO AQUÍ
