import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT_DIR = "/app/frontend/public/docs"
IMG = "/tmp/docimg"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(IMG, exist_ok=True)
NAVY, TEAL, AMBER, ROSE, SLATE = "#14294a", "#0f766e", "#d97706", "#be123c", "#475569"

AREAS = [
    ("Creación y envío a Implementación", [
        ("Multiproyectos", "Consolida 2 o más cotizaciones activas (por Grupo, Marca o RIF) en un solo proyecto. Toma bancos, servicios y matriz de TODAS las cotizaciones; cada sucursal conserva su propia matriz y la Ficha Técnica/PDF muestran un Resumen Ejecutivo por cotización. Las cotizaciones pasan al Histórico con comentario y no pueden reutilizarse."),
        ("Permiso propio de Multiproyectos", "Nuevo módulo en la matriz de perfiles (Inactivo / Consulta / Edición Total). Los perfiles existentes heredaron el nivel que tenían en Proyectos."),
        ("Asistente Enviar a Implementación con verificación", "Cada paso pide confirmación con un resumen de lo elegido (sucursales y cajas, Pinpads, seriales, impresora fiscal, datos técnicos, implementador) y todos tienen botón Atrás. Se corrigieron retrocesos que saltaban pasos."),
        ("Proyectos Directos reestructurados", "Tipo único DIRECTO con Nivel de la Cotización (Grupo/Marca/RIF), tipología automática y Tipo de Patrocinio; Impresora Fiscal y Servidor desde catálogos; cobro recurrente asociado al equipo del creador."),
        ("Características particulares del Proyecto", "El campo de notas pasó a editor enriquecido (títulos, listas, colores, 1.000 caracteres) en todos los asistentes; se imprime en página propia del PDF."),
        ("Técnicos de integración por proyecto", "Reel de técnicos (nombre, teléfono, correo, rol) en Proyectos Directos y en la ficha; los nuevos quedan como sugerencias para próximos proyectos."),
    ]),
    ("Seguimiento y control", [
        ("Motivo del Avance", "Clasificación Cliente / Banco / Imple en la grilla y en la ficha, editable solo por el implementador asignado o admin, con registro en Bitácora y barra de filtro rápido con contadores."),
        ("Reporte de Seguimiento de Proyectos", "PDF horizontal y Excel con el mismo semáforo SLA de la grilla, orden Crítico > Medio > Al Día y columna Responsable del Avance."),
        ("KPI de Proyectos Anulados", "Nueva tarjeta en los KPIs de Proyectos que cuenta los anulados respetando filtros y filtra la grilla al hacer clic."),
        ("Avance parcial en Multitienda / MultiRIF", "El avance por tienda y el global ponderan el avance parcial de cada celda, no solo las completadas."),
        ("Cambiar Estado desde la ficha", "El mismo diálogo de la grilla disponible dentro de la ficha del proyecto."),
        ("Historial de implementadores", "Línea de tiempo de asignaciones y reasignaciones del proyecto."),
    ]),
    ("Bitácora y evidencias", [
        ("Evidencia en Bitácora", "Hasta 5 archivos por entrada: imágenes, PDF y correos .eml, con arrastrar/pegar, miniaturas, visor y descarga."),
        ("Actualizar a AL DÍA con respaldo", "Exige evidencia y reinicia el conteo del SLA; solo implementador asignado o admin."),
        ("Galería del Proyecto", "Pestaña con todas las imágenes, PDF y correos de la bitácora, filtrables, con autor, fecha e insignia Al día."),
        ("Edición Maestra con justificación", "Obligatoria (10–1.000 caracteres), visible en Bitácora con tabla campo/anterior/nuevo y Reporte Excel de ediciones maestras."),
        ("Papelera de Proyectos", "Eliminar exige motivo; el proyecto va a Papelera y puede restaurarse (queda registro en Bitácora)."),
    ]),
    ("Comunicación del proyecto", [
        ("Chat interno por proyecto", "Conversación entre Generador, Gerente Comercial, Implementador y Coordinador, con alertas bidireccionales de no leídos."),
        ("Notificaciones más completas", "CC por defecto configurable, adjuntos .eml/.ppt/.pptx y archivos .exe enviados como enlace temporal de descarga."),
        ("Variable Matriz de Clientes del Proyecto", "Tabla Grupo / Marca / RIF-Razón Social / Sucursal en las notificaciones."),
        ("Títulos condicionales en plantillas", "Bloques si_distinto / si_igual / si para no repetir el nombre cuando el comercio es su propio patrocinante."),
        ("Directorio de Contactos en Ficha Técnica", "Contactos de Implementación de todos los niveles (Grupo, Marca, RIF, Sucursal) con columna Nivel."),
    ]),
    ("Proyectos de Integración", [
        ("Empresas Integradoras y Aplicativos", "Directorio Empresa (padre) → Aplicativos (hijos), RIF escaneado, reel corporativo y mover aplicativos entre empresas."),
        ("Ficha del Aplicativo y certificados", "Pestañas Datos Técnicos, Matriz de Productos, Contactos y Certificados; bloqueo de certificados con funciones especiales y re-emisión delta."),
        ("Expediente Digital por Certificado", "Carga automática y manual de documentos, vista previa, descarga y auditoría desde el Histórico de Certificados."),
        ("Suspensión con justificación", "Suspender un Proyecto de Integración exige justificación (mín. 10 caracteres) que queda en la Bitácora para auditoría."),
        ("Validación de certificación en el cotizador", "Advertencia si el aplicativo no tiene certificado el producto (VPOS, MPOS y PG, incluidas versiones PG) y revalidación al cambiar de integrador."),
    ]),
]


def bar_chart():
    names = [a for a, _ in AREAS][::-1]
    vals = [len(i) for _, i in AREAS][::-1]
    fig, ax = plt.subplots(figsize=(8, 3.6), dpi=160)
    bars = ax.barh(names, vals, color=[TEAL, NAVY, AMBER, ROSE, SLATE][::-1])
    for b, v in zip(bars, vals):
        ax.text(v + 0.1, b.get_y() + b.get_height() / 2, str(v), va="center", fontsize=10, fontweight="bold")
    ax.set_xlabel("Mejoras entregadas")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0, max(vals) + 1.2)
    ax.set_title("Mejoras por área de la Gestión de Proyectos", fontsize=12, fontweight="bold", color=NAVY, loc="left")
    fig.tight_layout()
    p = f"{IMG}/areas.png"; fig.savefig(p); plt.close(fig); return p


def weekly_chart():
    weeks = ["W43\n19-25 oct", "W44\n26 oct-1 nov", "W45\n2-8 nov", "W46\n9-15 nov", "W47\n16-22 nov", "W48\n23-29 nov", "W49\n30 nov-1 dic"]
    vals = [3, 2, 63, 52, 51, 92, 25]
    fig, ax = plt.subplots(figsize=(8, 3.2), dpi=160)
    ax.plot(range(len(vals)), vals, color=NAVY, marker="o", lw=2)
    ax.fill_between(range(len(vals)), vals, color=NAVY, alpha=0.12)
    for i, v in enumerate(vals):
        ax.text(i, v + 3, str(v), ha="center", fontsize=9)
    ax.set_xticks(range(len(vals))); ax.set_xticklabels(weeks, fontsize=8)
    ax.set_ylabel("Cambios publicados"); ax.set_ylim(0, 110)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Ritmo de entregas por semana (todo el sistema)", fontsize=12, fontweight="bold", color=NAVY, loc="left")
    fig.tight_layout()
    p = f"{IMG}/weekly.png"; fig.savefig(p); plt.close(fig); return p


def box(ax, x, y, w, h, text, color, fs=8.5, tc="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=color, ec="none"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc, wrap=True)


def arrow(ax, x1, y1, x2, y2, color=SLATE):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=color, lw=1.4))


def wizard_chart():
    steps = ["Alcance /\nMultitienda", "Sucursales\ny cajas", "Pinpads y\nseriales", "Impresora\nFiscal", "Datos\nTécnicos", "Implemen-\ntador y envío"]
    fig, ax = plt.subplots(figsize=(9, 3.4), dpi=160)
    ax.set_xlim(0, 12); ax.set_ylim(0, 4.2); ax.axis("off")
    w, gap = 1.6, 0.4
    for i, s in enumerate(steps):
        x = 0.2 + i * (w + gap)
        box(ax, x, 2.3, w, 1.0, s, NAVY)
        box(ax, x + 0.1, 0.9, w - 0.2, 0.75, "¿Confirma?\nSí / No, revisar", AMBER, fs=7.5)
        arrow(ax, x + w / 2, 2.3, x + w / 2, 1.68, AMBER)
        if i < len(steps) - 1:
            arrow(ax, x + w - 0.1, 1.27, x + w + gap + 0.1, 2.6, TEAL)
            ax.annotate("", xy=(x + w, 3.05), xytext=(x + w + gap, 3.05),
                        arrowprops=dict(arrowstyle="-|>", color=ROSE, lw=1.1, ls="--"))
    ax.text(0.2, 3.85, "Asistente Enviar a Implementación: verificación antes de avanzar y Atrás en cada paso",
            fontsize=11, fontweight="bold", color=NAVY)
    ax.text(0.2, 0.25, "Verde: avanza solo tras confirmar   ·   Rojo punteado: Atrás al paso anterior (los datos se conservan)",
            fontsize=8, color=SLATE)
    p = f"{IMG}/wizard.png"; fig.savefig(p, bbox_inches="tight"); plt.close(fig); return p


def multiproject_chart():
    fig, ax = plt.subplots(figsize=(9, 3.8), dpi=160)
    ax.set_xlim(0, 12); ax.set_ylim(0, 5); ax.axis("off")
    quotes = [("Cotización A\nRIF 1 · Banco X", 3.6), ("Cotización B\nRIF 2 · Banco Y", 2.3), ("Cotización C\nRIF 3 · Banco X+Z", 1.0)]
    for t, y in quotes:
        box(ax, 0.2, y, 2.6, 0.95, t, SLATE)
        arrow(ax, 2.85, y + 0.47, 4.3, 2.55)
    box(ax, 4.2, 1.8, 3.2, 1.5, "UN Multiproyecto\nbancos y servicios de todas\nequipos por RIF y sucursal", TEAL, fs=8.5)
    outs = [("Matriz propia por sucursal", 3.7), ("Resumen Ejecutivo por\ncotización (Ficha y PDF)", 2.3), ("Cotizaciones al Histórico\n(no reutilizables)", 0.9)]
    for t, y in outs:
        arrow(ax, 7.4, 2.55, 8.6, y + 0.45)
        box(ax, 8.65, y, 3.1, 0.9, t, NAVY, fs=8.5)
    ax.text(0.2, 4.75, "Multiproyectos: varias cotizaciones del mismo Grupo, Marca o RIF en un solo proyecto",
            fontsize=11, fontweight="bold", color=NAVY)
    p = f"{IMG}/multi.png"; fig.savefig(p, bbox_inches="tight"); plt.close(fig); return p


def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def build():
    imgs = dict(areas=bar_chart(), weekly=weekly_chart(), wizard=wizard_chart(), multi=multiproject_chart())
    d = Document()
    st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)
    for s in d.sections:
        s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2)

    t = d.add_paragraph(); r = t.add_run("Gestor - CRM"); r.font.size = Pt(12); r.font.color.rgb = RGBColor(0x0F, 0x76, 0x6E); r.bold = True
    t = d.add_paragraph(); r = t.add_run("Mejoras en la Gestión de Proyectos"); r.font.size = Pt(24); r.bold = True; r.font.color.rgb = RGBColor(0x14, 0x29, 0x4A)
    t = d.add_paragraph(); r = t.add_run("Período: octubre – noviembre 2026 (incluye entregas al 1 de diciembre)"); r.font.size = Pt(11); r.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    d.add_heading("1. Resumen ejecutivo", level=1)
    total = sum(len(i) for _, i in AREAS)
    d.add_paragraph(
        f"En los últimos dos meses se entregaron {total} mejoras funcionales en la Gestión de Proyectos, agrupadas en cinco áreas. "
        "El foco estuvo en tres objetivos: (1) crear proyectos con menos errores y con toda la información de origen, "
        "(2) dar visibilidad y control sobre el avance y sus responsables, y (3) dejar trazabilidad auditable de cada decisión "
        "(justificaciones, evidencias y bitácora).")
    for b in ["Multiproyectos: varias cotizaciones consolidadas en un solo proyecto, sin perder el detalle de cada una.",
              "Asistente de Enviar a Implementación con verificación y retroceso en cada paso.",
              "Bitácora con evidencias (imágenes, PDF, correos) y criterio objetivo para marcar un proyecto Al día.",
              "Motivo del Avance, Reporte de Seguimiento y KPI de anulados para el control gerencial.",
              "Proyectos de Integración con expediente digital, certificados controlados y suspensiones justificadas."]:
        d.add_paragraph(b, style="List Bullet")
    d.add_picture(imgs["areas"], width=Cm(16))
    d.add_picture(imgs["weekly"], width=Cm(16))
    p = d.add_paragraph("El gráfico de ritmo incluye todos los cambios publicados del sistema; la mayor intensidad se concentró en noviembre.")
    p.runs[0].italic = True; p.runs[0].font.size = Pt(9)

    for n, (area, items) in enumerate(AREAS, start=2):
        d.add_heading(f"{n}. {area}", level=1)
        if area.startswith("Creación"):
            d.add_picture(imgs["multi"], width=Cm(16.5))
            d.add_picture(imgs["wizard"], width=Cm(16.5))
        tb = d.add_table(rows=1, cols=2); tb.alignment = WD_TABLE_ALIGNMENT.CENTER; tb.style = "Table Grid"
        h = tb.rows[0].cells
        for c, txt in zip(h, ["Mejora", "Qué cambia para el usuario"]):
            c.text = ""; rr = c.paragraphs[0].add_run(txt); rr.bold = True; rr.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF); shade(c, "14294A")
        for i, (name, desc) in enumerate(items):
            row = tb.add_row().cells
            row[0].text = ""; rr = row[0].paragraphs[0].add_run(name); rr.bold = True
            row[1].text = desc
            if i % 2: [shade(c, "F1F5F9") for c in row]
        for row in tb.rows:
            row.cells[0].width = Cm(5); row.cells[1].width = Cm(11.5)

    d.add_heading(f"{len(AREAS) + 2}. Beneficios esperados", level=1)
    tb = d.add_table(rows=1, cols=2); tb.style = "Table Grid"
    for c, txt in zip(tb.rows[0].cells, ["Objetivo", "Cómo lo apoyan las mejoras"]):
        c.text = ""; rr = c.paragraphs[0].add_run(txt); rr.bold = True; rr.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF); shade(c, "0F766E")
    for a, b in [("Menos errores al crear proyectos", "Verificación paso a paso, retroceso sin perder datos, validación de certificación del integrador."),
                 ("Información completa de origen", "Multiproyectos con matriz y resumen por cotización; Directorio de Contactos por nivel; características particulares."),
                 ("Control del avance", "Motivo del Avance, semáforo SLA en el Reporte de Seguimiento, KPI de anulados, avance parcial ponderado."),
                 ("Trazabilidad y auditoría", "Justificación obligatoria en Edición Maestra, eliminación y suspensión; evidencias en Bitácora; permisos específicos."),
                 ("Comunicación oportuna", "Chat interno por proyecto, CC por defecto, adjuntos ampliados y títulos sin repeticiones.")]:
        r = tb.add_row().cells; r[0].text = a; r[1].text = b
    d.add_paragraph()
    p = d.add_paragraph("Documento generado a partir del registro de cambios del Gestor - CRM.")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.runs[0].font.size = Pt(8.5); p.runs[0].italic = True
    out = f"{OUT_DIR}/Mejoras_Gestion_Proyectos_Oct-Nov_2026.docx"
    d.save(out); print(out)


build()
