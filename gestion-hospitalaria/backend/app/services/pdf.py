"""Generacion de resultados de laboratorio en PDF."""
from io import BytesIO

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.lib import colors


def resultado_pdf(paciente_nombre: str, resultado) -> bytes:
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, topMargin=2 * cm)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("Hospital - Resultado de Laboratorio", styles["Title"]),
        Spacer(1, 12),
    ]
    data = [
        ["Paciente", paciente_nombre],
        ["Examen", resultado.tipo_examen],
        ["Fecha", resultado.fecha.strftime("%d/%m/%Y %H:%M")],
        ["Clasificacion", "CRITICO" if resultado.es_critico else "Normal"],
        ["Origen", resultado.origen],
    ]
    t = Table(data, colWidths=[4 * cm, 12 * cm])
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("BACKGROUND", (0, 0), (0, -1), colors.whitesmoke),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story += [t, Spacer(1, 18), Paragraph("<b>Resultado</b>", styles["Heading3"]),
              Paragraph(resultado.resultado, styles["BodyText"]), Spacer(1, 24),
              Paragraph("Documento generado electronicamente. Valido sin firma manuscrita.",
                        styles["Italic"])]
    doc.build(story)
    return buf.getvalue()
