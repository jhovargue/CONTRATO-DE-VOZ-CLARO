import io
import json
import os
import tempfile
from pathlib import Path
from datetime import datetime
import streamlit as st
import streamlit.components.v1 as components
import requests
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.graphics.shapes import Drawing, Rect, String

st.set_page_config(
    page_title="Formato de Contrato y Validación de Voz Claro",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown(
    """
    <script>document.documentElement.setAttribute('translate', 'no');</script>
    <meta name="google" content="notranslate">
    """,
    unsafe_allow_html=True
)

DIR_LOCAL = Path.home() / ".claro_contratos"
try:
    DIR_LOCAL.mkdir(parents=True, exist_ok=True)
    DB_FILE_PATH = str(DIR_LOCAL / "registros_contratos.json")
except Exception:
    DB_FILE_PATH = os.path.join(tempfile.gettempdir(), "registros_contratos.json")

def cargar_registros():
    try:
        if os.path.exists(DB_FILE_PATH):
            with open(DB_FILE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {}

def guardar_registros(registros):
    try:
        with open(DB_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(registros, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False

def consultar_sunat_online(ruc: str):
    ruc = ruc.strip()
    if len(ruc) != 11 or not ruc.isdigit():
        return ""
    if os.path.exists("padron_ruc.json"):
        try:
            with open("padron_ruc.json", "r", encoding="utf-8") as f:
                data_local = json.load(f)
                if ruc in data_local:
                    return data_local[ruc]
        except Exception:
            pass

    try:
        url = f"https://api.decolecta.com/v1/ruc/{ruc}"
        resp = requests.get(url, timeout=3)
        if resp.status_code == 200:
            d = resp.json()
            return d.get("razon_social", d.get("nombre", ""))
    except Exception:
        pass
    return ""

def es_ruc_persona_natural(ruc: str) -> bool:
    ruc_limpio = str(ruc or "").strip()
    return ruc_limpio.startswith(("10", "15"))

if "db_clientes" not in st.session_state:
    st.session_state.db_clientes = cargar_registros()

if "form_data" not in st.session_state:
    st.session_state.form_data = {
        "asesor": "JHONNIER VARELA",
        "fecha": datetime.now().strftime("%d/%m/%Y"),
        "hora": datetime.now().strftime("%I:%M %p"),
        "ruc": "",
        "razon_social": "",
        "titular": "",
        "tipo_doc": "DNI",
        "num_doc": "",
        "lugar_fecha_nac": "",
        "padres": "",
        "contacto": "",
        "direccion": "",
        "correo": "",
        "indicar": "SI ACEPTO",
        "tipo_solicitud": "Línea Nueva (Alta)",
        "num_portar": "",
        "operador": "MOVISTAR",
        "modalidad_porta": "POSTPAGO",
        "campana_sel": "REGULAR",
        "servicio_sel": "2 PLAY I+C",
        "tec_elegida": "FTTH",
        "internet_val": "700",
        "variante_300_2play_it": "Descuento x 6 meses (S/ 64.00)",
        "variante_300_2play_ic": "Descuento x 6 meses (S/ 99.00)",
        "variante_300_3play": "Descuento x 6 meses (S/ 104.00)",
        "variante_700_1play": "Descuento x 6 meses (S/ 69.00)",
        "variante_700_2play_ic": "Descuento x 6 meses (S/ 109.00)",
        "variante_700_2play_it": "Descuento x 6 meses (S/ 74.00)",
        "variante_700_3play": "Descuento x 6 meses (S/ 114.00)",
        "variante_1500": "Estándar S/285",
        "tipo_instalacion_pago": "Sin Pago Adelantado (S/0)",
        "monto_inst_total": 0.0,
        "monto_pago_adelantado": 0.0,
        "monto_cuota_inst": 0.0,
        "total_mesh_solicitados": 0,
        "cant_decos": 0,
        "costo_decos_adc": 0.0,
        "tiene_soundbox": False,
        "costo_soundbox": 0.0,
        "tiene_grabacion": False,
        "es_full_claro": False,
        "full_claro_opcion": "Sí respondió SÍ y aceptó Full Claro en la venta",
        "bono_full_claro": "100"
    }

def normalizar_nombre_servicio(servicio):
    if servicio in ["2 PLAY I+C", "2 PLAY I+T"]:
        return "2 PLAY"
    return servicio

SVG_CLARO_EMPRESAS = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 65" style="height: 38px; width: auto; display: block;">
  <text x="5" y="48" font-family="'Segoe UI', Arial, sans-serif" font-size="46" font-weight="900" fill="#DA291C" letter-spacing="-1.5">Claro</text>
  <rect x="108" y="11" width="4.5" height="13" rx="2.25" fill="#DA291C" />
  <rect x="119" y="21" width="4.5" height="13" rx="2.25" transform="rotate(45 121.25 27.5)" fill="#DA291C" />
  <rect x="123" y="38" width="13" height="4.5" rx="2.25" fill="#DA291C" />
  <text x="144" y="48" font-family="'Segoe UI', Arial, sans-serif" font-size="42" font-weight="900" fill="#000000" letter-spacing="-1">empresas</text>
</svg>
"""

def dibujar_logo_claro_empresas_pdf():
    d = Drawing(145, 30)
    d.add(String(2, 6, "Claro", fontName="Helvetica-Bold", fontSize=18, fillColor=colors.HexColor("#DA291C")))
    d.add(Rect(44, 18, 2, 5.5, rx=1, ry=1, fillColor=colors.HexColor("#DA291C"), strokeColor=None))
    d.add(Rect(48, 14, 5.5, 2, rx=1, ry=1, fillColor=colors.HexColor("#DA291C"), strokeColor=None))
    d.add(String(58, 6, "empresas", fontName="Helvetica-Bold", fontSize=16, fillColor=colors.black))
    return d

CATALOGO_PRECIOS = {
    "1 PLAY": {
        "200": {"reg": 69.0, "promo": 69.0, "bono": "400", "meses_bono": 6, "meses_promo": 0, "cloud_count": 3},
        "300": {"reg": 79.0, "promo": 79.0, "bono": "600", "meses_bono": 6, "meses_promo": 0, "cloud_count": 3},
        "700": {"reg": 89.0, "promo": 69.0, "bono": "1000", "meses_bono": 12, "meses_promo": 6, "cloud_count": 6},
        "850": {"reg": 100.0, "promo": 89.0, "bono": "1000", "meses_bono": 12, "meses_promo": 6, "cloud_count": 7},
        "1000": {"reg": 145.0, "promo": 119.0, "bono": "1000", "meses_bono": 12, "meses_promo": 6, "cloud_count": 7},
        "1500": {"reg": 200.0, "promo": 200.0, "bono": "-", "meses_bono": 0, "meses_promo": 0, "cloud_count": 7}
    },
    "1 PLAY TELF": {
        "NO APLICA": {"reg": 49.0, "promo": 49.0, "bono": "-", "meses_bono": 0, "meses_promo": 0, "cloud_count": 0}
    },
    "2 PLAY I+T": {
        "200": {"reg": 74.0, "promo": 64.0, "bono": "400", "meses_bono": 6, "meses_promo": 6, "cloud_count": 3},
        "300": {"reg": 84.0, "promo": 64.0, "bono": "600", "meses_bono": 6, "meses_promo": 6, "cloud_count": 3},
        "700": {"reg": 94.0, "promo": 74.0, "bono": "1000", "meses_bono": 12, "meses_promo": 6, "cloud_count": 6},
        "850": {"reg": 105.0, "promo": 105.0, "bono": "1000", "meses_bono": 12, "meses_promo": 0, "cloud_count": 7},
        "1000": {"reg": 150.0, "promo": 150.0, "bono": "1000", "meses_bono": 12, "meses_promo": 0, "cloud_count": 7},
        "1500": {"reg": 205.0, "promo": 205.0, "bono": "-", "meses_bono": 0, "meses_promo": 0, "cloud_count": 7}
    },
    "2 PLAY I+C": {
        "200": {"reg": 150.0, "promo": 89.0, "bono": "400", "meses_bono": 6, "meses_promo": 6, "cloud_count": 3},
        "300": {"reg": 160.0, "promo": 99.0, "bono": "600", "meses_bono": 6, "meses_promo": 6, "cloud_count": 3},
        "700": {"reg": 170.0, "promo": 109.0, "bono": "1000", "meses_bono": 12, "meses_promo": 6, "cloud_count": 6},
        "850": {"reg": 185.0, "promo": 125.0, "bono": "1000", "meses_bono": 12, "meses_promo": 6, "cloud_count": 7},
        "1000": {"reg": 230.0, "promo": 159.0, "bono": "1000", "meses_bono": 12, "meses_promo": 6, "cloud_count": 7},
        "1500": {"reg": 285.0, "promo": 285.0, "bono": "-", "meses_bono": 0, "meses_promo": 0, "cloud_count": 7}
    },
    "3 PLAY": {
        "200": {"reg": 155.0, "promo": 94.0, "bono": "400", "meses_bono": 6, "meses_promo": 6, "cloud_count": 3},
        "300": {"reg": 165.0, "promo": 104.0, "bono": "600", "meses_bono": 6, "meses_promo": 6, "cloud_count": 3},
        "700": {"reg": 175.0, "promo": 114.0, "bono": "1000", "meses_bono": 12, "meses_promo": 6, "cloud_count": 6},
        "850": {"reg": 190.0, "promo": 130.0, "bono": "1000", "meses_bono": 12, "meses_promo": 6, "cloud_count": 7},
        "1000": {"reg": 235.0, "promo": 164.0, "bono": "1000", "meses_bono": 12, "meses_promo": 6, "cloud_count": 7},
        "1500": {"reg": 290.0, "promo": 290.0, "bono": "-", "meses_bono": 0, "meses_promo": 0, "cloud_count": 7}
    }
}

def obtener_servicios_cloud(cantidad, velocidad_mbps="200"):
    if cantidad == 0:
        return []

    try:
        vel_num = int(str(velocidad_mbps).strip())
    except ValueError:
        vel_num = 0

    licencias_antivirus = "2 Licencias Antivirus" if vel_num >= 850 else "1 Licencia Antivirus"
    licencias_m365 = "2 Licencias Business Basic" if vel_num >= 1000 else "1 Licencia Business Basic"

    if cantidad == 3:
        return [
            "1. Claro Drive Negocio: 100 GB",
            f"2. Seguridad Empresas: {licencias_antivirus}",
            "3. Facturación Electrónica POS: Facturador Claro"
        ]
    
    if cantidad == 5:
        return [
            "1. Claro Drive Negocio: 100 GB",
            "2. Claro Back Up: 15 GB para un equipo",
            f"3. Seguridad Empresas: {licencias_antivirus}",
            "4. Email Empresas: 2 cuentas",
            "5. Facturación Electrónica POS: Facturador Claro"
        ]

    if cantidad == 6:
        return [
            "1. Claro Drive Negocio: 100 GB",
            "2. Claro Back Up: 15 GB para un equipo",
            f"3. Seguridad Empresas: {licencias_antivirus}",
            "4. Email Empresas: 2 cuentas",
            "5. Tienda Virtual: Plan Comienza",
            "6. Facturación Electrónica POS: Facturador Claro"
        ]

    lista = [
        "1. Claro Drive Negocio: 100 GB",
        "2. Claro Back Up: 15 GB para un equipo",
        f"3. Seguridad Empresas: {licencias_antivirus}",
        "4. Email Empresas: 2 cuentas",
        f"5. Microsoft 365 (Business Basic): {licencias_m365}",
        "6. Tienda Virtual: Plan Comienza",
        "7. Facturación Electrónica POS: Facturador Claro"
    ]
    return lista[:cantidad]

def calcular_equipos_y_mesh(velocidad_mbps, tiene_tv, total_mesh_solicitados):
    try:
        vel_num = int(str(velocidad_mbps).strip())
    except ValueError:
        vel_num = 0

    decos_incluidos = 0
    if tiene_tv:
        decos_incluidos = 2 if vel_num >= 850 else 1

    max_gratis = 0
    if vel_num >= 1000:
        max_gratis = 2
    elif vel_num >= 850:
        max_gratis = 1

    total_solicitados = max(0, int(total_mesh_solicitados))
    mesh_gratis = min(total_solicitados, max_gratis)
    mesh_pagados = max(0, total_solicitados - max_gratis)

    return decos_incluidos, mesh_gratis, mesh_pagados

def generar_pdf_contratos_completo(datos, plan_info):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.4 * cm,
        leftMargin=1.4 * cm,
        topMargin=1.2 * cm,
        bottomMargin=1.2 * cm
    )
    story = []

    t_centro1 = ParagraphStyle("TC1", fontName="Helvetica-Bold", fontSize=11, leading=14, alignment=1, textColor=colors.black)
    p_body = ParagraphStyle("PBody", fontName="Helvetica", fontSize=8.5, leading=12.5, textColor=colors.black)
    p_bold = ParagraphStyle("PBold", fontName="Helvetica-Bold", fontSize=8.5, leading=12.5, textColor=colors.black)
    p_legal = ParagraphStyle("PLegal", fontName="Helvetica", fontSize=7.0, leading=9.5, textColor=colors.HexColor("#333333"), alignment=4)

    logo_izq = dibujar_logo_claro_empresas_pdf()
    col_cen = Paragraph("SPEECH LEGAL (CONTRATO DE VOZ)<br/>PLANES FIJOS CLARO EMPRESAS", t_centro1)

    t_header = Table([[logo_izq, col_cen]], colWidths=[6.0 * cm, 12.0 * cm])
    t_header.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4)
    ]))
    story.append(t_header)
    story.append(Spacer(1, 0.3 * cm))

    texto_intro = f"Yo <b>{datos['asesor'] or '________________'}</b> Asesor (a) de Claro, voy a grabar su solicitud, hoy {datos['fecha']} a las {datos['hora']}. Por favor indique lo siguiente:"
    story.append(Paragraph(texto_intro, p_body))
    story.append(Spacer(1, 0.25 * cm))

    if es_ruc_persona_natural(datos["ruc"]):
        linea_ruc = f"<b>1) Numero de RUC:</b> {datos['ruc'] or ''}"
    else:
        linea_ruc = f"<b>1) Numero de RUC:</b> {datos['ruc'] or ''}&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<b>2) Nombre de Razón Social:</b> {datos['razon_social'] or ''}"

    lineas = [
        linea_ruc,
        f"<b>1) Nombres y apellidos completos:</b> {datos['titular'] or ''}",
        f"<b>2) Tipo y número de documento de identidad:</b> {datos['doc_completo'] or ''}",
        f"<b>3) Lugar y fecha de nacimiento:</b> {datos['lugar_fecha_nac'] or ''}",
        f"<b>4) Nombre de sus padres:</b> {datos['padres'] or ''}",
        f"<b>5) Numero de contacto:</b> {datos['contacto'] or ''}",
        f"<b>6) Dirección de instalación y facturación:</b> {datos['direccion'] or ''}",
        f"<b>7) Correo electrónico, ya que por ese medio se enviarán las condiciones de su plan y recibo del servicio:</b><br/>{datos['correo'] or ''}"
    ]

    for l in lineas:
        story.append(Paragraph(l, p_body))
        story.append(Spacer(1, 0.12 * cm))

    if plan_info["es_portabilidad"]:
        story.append(Spacer(1, 0.2 * cm))
        story.append(Paragraph("<b>Por favor indique lo siguiente:</b>", p_body))
        story.append(Paragraph(f"• Número que desea portar: <b>{plan_info['num_portar']}</b>", p_body))
        story.append(Paragraph(f"• Empresa operadora actual: <b>{plan_info['operador']}</b>", p_body))
        story.append(Paragraph(f"• Modalidad de servicio: <b>{plan_info['modalidad_porta']}</b>", p_body))
        story.append(Paragraph("La portabilidad es gratuita y demora 24 horas desde la solicitud.", p_body))
        story.append(Spacer(1, 0.2 * cm))
    else:
        story.append(Spacer(1, 0.2 * cm))

    nom_tec = "Fibra Óptica" if plan_info["tecnologia"] == "FTTH" else "Fibra Coaxial"
    nombre_plan_mostrar = normalizar_nombre_servicio(plan_info["servicio"])
    p1 = f"Ud, solicitó el paquete <b>{nombre_plan_mostrar} {nom_tec}</b> con costo mensual de <b>S/{plan_info['tarifa_reg']:.2f}</b> (incluido I.G.V). La contratación y activación del paquete está sujeta a la verificación de facilidades técnicas en el domicilio indicado. Para lo cual, CLARO se contactará con Ud. al número brindado para coordinar la fecha de la visita de instalación."
    story.append(Paragraph(p1, p_body))
    story.append(Spacer(1, 0.12 * cm))

    if plan_info["tipo_instalacion_pago"] == "Con Pago Adelantado":
        p_inst = (
            f"La tarifa de instalación es de <b>S/{plan_info['monto_inst_total']:.2f}</b> (incluido I.G.V). "
            f"Deberá realizar un pago adelantado de <b>S/{plan_info['monto_pago_adelantado']:.2f}</b> antes de la instalación, "
            f"y la diferencia en 6 cuotas mensuales de <b>S/{plan_info['monto_cuota_inst']:.2f}</b> durante 6 meses, a partir del primer mes. "
            "Si cancela el servicio antes de los 6 meses, deberá pagar el monto restante."
        )
    else:
        t_inst = plan_info["monto_inst_total"]
        c_inst = plan_info["monto_cuota_inst"]
        p_inst = (
            f"La tarifa de instalación es de <b>S/{t_inst:g}</b> (incluido I.G.V). "
            f"El cual se pagará en cuotas mensuales de <b>S/{c_inst:g}</b> durante 6 meses, a partir del primer recibo. "
            "Si cancela el servicio antes de los 6 meses, deberá pagar el monto restante."
        )
    story.append(Paragraph(p_inst, p_body))
    story.append(Spacer(1, 0.18 * cm))

    story.append(Paragraph("<b>El paquete incluye:</b>", p_bold))
    if plan_info["tiene_net"]:
        p_net = f"• Internet fijo con velocidad de <b>{plan_info['internet']} Mbps</b>. CLARO garantiza el 70% de la velocidad contratada."
        story.append(Paragraph(p_net, p_body))

    clouds = obtener_servicios_cloud(plan_info["cloud_count"], plan_info["internet"])
    if clouds:
        p_cloud_tit = f"• Servicios Cloud: Recibirá {len(clouds)} herramientas digitales (servicios cloud), las cuales son:"
        story.append(Paragraph(p_cloud_tit, p_body))
        for c in clouds:
            story.append(Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;{c}", p_body))
        story.append(Paragraph("Se comunicaran con usted para efectuar la activación del beneficio si lo requiere.", p_body))

    if plan_info["tiene_telf"]:
        p_telf = "• Telefonía fija con 5000 minutos para llamar a destinos nacionales fijo y móvil; 100 minutos para fijos de: EE.UU.(incluido Alaska y Hawái), México, Puerto Rico y Canadá."
        story.append(Paragraph(p_telf, p_body))

    decos_inc, mesh_gratis, mesh_pagados = calcular_equipos_y_mesh(
        plan_info["internet"],
        plan_info["tiene_tv"],
        plan_info["total_mesh_solicitados"]
    )

    if plan_info["tiene_tv"]:
        if plan_info["tecnologia"] == "FTTH":
            p_tv = "• <b>Claro TV+ Estándar Pro con 105 canales</b>."
        else:
            p_tv = "• <b>Claro TV Estándar Pro con 62 canales en HD y 102 canales en Standard</b>."
        story.append(Paragraph(p_tv, p_body))

        if decos_inc == 2:
            story.append(Paragraph("• Incluye 2 decodificadores de TV (1 decodificador incluido con el plan de TV y un adicional sin costo).", p_body))
        else:
            story.append(Paragraph("• Incluye 1 decodificador de TV (el que viene por defecto con el plan de TV).", p_body))

    if mesh_gratis == 1:
        story.append(Paragraph("• Recibirá Un servicio WIFI 360 sin costo que incluye el equipo repetidor en préstamo.", p_body))
    elif mesh_gratis >= 2:
        story.append(Paragraph("• Recibirá Dos servicios WIFI 360 sin costo que incluyen los equipos repetidores en préstamo.", p_body))

    if plan_info["bono"] != "-":
        m_bono = plan_info.get("meses_bono", 12)
        p_bono = f"• Por promoción los {m_bono} primeros meses navegará a una velocidad de <b>{plan_info['bono']} Megabits por segundo</b>."
        story.append(Paragraph(p_bono, p_body))

    if plan_info["meses_promo"] > 0 and plan_info["tarifa_promo"] < plan_info["tarifa_reg"]:
        p_promo = f"• Además, por los {plan_info['meses_promo']} primeros meses <b>DEBERÁ PAGAR S/ {plan_info['tarifa_promo']:.2f} al mes</b> (incluido I.G.V). Luego se le cobrará la tarifa regular. Los servicios adicionales no están incluidos en la promoción."
        story.append(Paragraph(p_promo, p_body))

    story.append(Paragraph("Perderá la promoción si solicita la baja de uno o más de los servicios contratados, realice un cambio a un plan inferior, cambio de titularidad o cambio de número.", p_body))
    story.append(Spacer(1, 0.15 * cm))

    cant_decos_adc = plan_info["cant_decos"]
    tiene_sb = plan_info["tiene_soundbox"]
    tiene_grab = plan_info["tiene_grabacion"]

    if mesh_pagados > 0 or cant_decos_adc > 0 or tiene_sb or tiene_grab:
        story.append(Paragraph("<b>Además, Ud solicitó los siguientes servicios adicionales:</b>", p_bold))
        if mesh_pagados > 0:
            costo_m = mesh_pagados * 10.0
            story.append(Paragraph(f"• Servicio Wifi 360 por S/ {costo_m:.2f} al mes (incluido I.G.V) adicional a su paquete, el cual permite extender la señal del internet, gestionar y monitorear su WIFI. Incluye {mesh_pagados} repetidor(es) entregado(s) en calidad de préstamo.", p_body))
        if tiene_sb:
            story.append(Paragraph(f"• Decodificador Soundbox por S/ {plan_info['costo_soundbox']:.2f} al mes adicional (incluido I.G.V) a su paquete: Este equipo le permite disfrutar de sonido envolvente en contenidos compatibles con Dolby, gestionar funciones mediante el Asistente de Google por voz y acceder a contenido en resolución 4K, siempre que el dispositivo y el contenido lo permitan.", p_body))
        if plan_info["tiene_tv"] and cant_decos_adc > 0:
            tipo_deco_txt = "Claro TV+" if plan_info["tecnologia"] == "FTTH" else "Claro TV HDTV"
            story.append(Paragraph(f"• Puntos adicionales de TV por un total de S/ {plan_info['costo_decos_adc']:.2f} al mes (incluido I.G.V) adicional a su paquete, compuesto por {cant_decos_adc} de {tipo_deco_txt}.", p_body))
        if tiene_grab:
            if plan_info["tecnologia"] == "FTTH":
                story.append(Paragraph("• Paquete Grabación 100 horas (FTTH): El decodificador CLARO TV IPTV le brinda Grabación 100 horas por un costo de S/ 20 soles mensuales (incluido I.G.V).", p_body))
            else:
                story.append(Paragraph("• Paquete con Deco IPTV - Grabación 100 horas (HFC): El servicio adicional de Grabación de 100 horas incluye un decodificador CLARO TV IPTV por un costo de S/ 20 soles mensuales (Incluido I.G.V).", p_body))
        story.append(Spacer(1, 0.15 * cm))

    story.append(Paragraph("<b>Ud. obtendrá equipos que serán entregados en préstamo y que deberá devolver en su totalidad al término de su contrato:</b>", p_bold))
    if plan_info["tiene_telf"]:
        story.append(Paragraph("• 1 equipo telefónico con pantalla", p_body))
    if plan_info["tiene_net"]:
        tipo_router_pdf = "ONT" if plan_info["tecnologia"] == "FTTH" else "EMTA"
        story.append(Paragraph(f"• 1 equipo router {tipo_router_pdf}. Incluye 4 puertos Ethernet y conexión Wifi.", p_body))
    if plan_info["tiene_tv"]:
        total_decos = decos_inc + cant_decos_adc + (1 if tiene_sb else 0)
        story.append(Paragraph(f"• {total_decos} Decodificadores que se incluyen en el plan", p_body))
    total_mesh_final = mesh_gratis + mesh_pagados
    if total_mesh_final > 0:
        palabra_rep = "equipo repetidor" if total_mesh_final == 1 else "equipos repetidores"
        story.append(Paragraph(f"• {total_mesh_final} {palabra_rep} Wifi 360", p_body))
    story.append(Paragraph("De no devolverlos, deberá pagar una penalidad.", p_body))
    story.append(Spacer(1, 0.18 * cm))

    if clouds:
        p_reglas_cloud = (
            "Para activar el servicio Cloud es obligatorio brindar la siguiente información: Nombre, número, correo de la persona de contacto y correo empresarial.<br/>"
            "• Para velocidades desde 600 Mbps, si el cliente tiene Email Empresas y Microsoft 365, debe contar con un dominio propio para cada servicio; de lo contrario, solo podrá elegir uno (son excluyentes).<br/>"
            "• Para Email Empresas, Microsoft 365 y Tienda Virtual, el cliente debe contar con dominio propio. Si no tiene uno, Claro entregará un dominio .com gratis por 12 meses.<br/>"
            "<b>Más información sobre Servicios Cloud: https://www.claro.com.pe/negocios/soluciones/cloud/</b>"
        )
        story.append(Paragraph(p_reglas_cloud, p_legal))
        story.append(Spacer(1, 0.2 * cm))

    story.append(Paragraph(f'<b>"PARA COMPLETAR EL REGISTRO DE SU SOLICITUD, POR FAVOR, DIGA: "{datos["indicar"]}".</b>', p_bold))
    story.append(Spacer(1, 0.15 * cm))

    if plan_info["tiene_net"] and plan_info["es_full_claro"]:
        story.append(Paragraph("<b>Full Claro:</b>", p_bold))
        story.append(Paragraph("Una vez se active su servicio fijo y cuente con un plan móvil Postpago Max desde S/. 29.90 al mes, será Full Claro. Podrá acceder a más velocidad en su negocio y en su móvil postpago ¿Le gustaría saber más?", p_body))
        story.append(Paragraph("<b>POR FAVOR RESPONDA: SI O NO</b>", p_bold))
        fc_op = plan_info["full_claro_opcion"]
        if fc_op == "Sí respondió SÍ y aceptó Full Claro en la venta":
            story.append(Paragraph(f"Recibirá un bono de <b>{plan_info['bono_full_claro']} Megabits por segundo</b>, adicional a su plan internet Claro Empresas Digital y un bono de Gigas adicionales a su plan Max en alta velocidad hasta en 10 líneas móviles postpago, beneficios que disfrutará por todo el tiempo que se mantenga siendo Full Claro. Para más información visite nuestra página web: claro.com.pe", p_body))
        elif fc_op == "Sí respondió SÍ, pero NO aceptó Full Claro en la venta":
            story.append(Paragraph("Puede solicitar la activación de su beneficio vía WhatsApp al 915020030, llamando al 123 o acercándose a un Centro de Atención y Ventas de CLARO.", p_body))
        else:
            story.append(Paragraph("No hay problema, si desea saber más de Full Claro ingrese nuestra página web: claro.com.pe", p_body))
        story.append(Spacer(1, 0.18 * cm))

    p_datos_personales = (
        "Le informo que CLARO, ubicado en Av. Nicolás Arriola N° 480, Santa Catalina, La Victoria, Lima, es el responsable del tratamiento "
        "de sus datos, los cuales se registran en el banco de datos de 'Clientes' para gestionar la contratación de los servicios solicitados. "
        "CLARO podrá compartirlos con proveedores que realizan servicios por encargo, los cuales podrá conocer en la Política de Privacidad "
        "publicada en Claro.pe. Los datos brindados son necesarios para atender su solicitud, de lo contrario no podría ser atendida. "
        "Podrá ejercer sus derechos de Acceso, Rectificación, Cancelación y Oposición al correo electrónico proteccióndedatos@claro.com.pe."
    )
    story.append(Paragraph(p_datos_personales, p_legal))
    story.append(Spacer(1, 0.2 * cm))

    story.append(Paragraph("<b>Su código de solicitud es su número de documento de identidad</b>", p_bold))
    story.append(Paragraph("<b>¡Te damos la bienvenida A LA FAMILIA CLARO!</b>", ParagraphStyle("Bienvenida", fontName="Helvetica-Bold", fontSize=9, textColor=colors.HexColor("#DA291C"))))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

st.markdown(
    """
    <div style="background-color: #0d0d0e; padding: 12px 20px; border-radius: 8px; color: white; display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
        <h3 style="margin: 0; color: #DA291C;">CLARO EMPRESAS <span style="color: white; font-size: 16px;">| Speech Legal (Contrato de Voz) Oficial</span></h3>
        <span style="font-size: 12px; color: #bbb;">Actualizado al formato vigente (11/11/26)</span>
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown("### 🗂️ Registro y Consulta de Clientes Guardados")
col_reg1, col_reg2, col_reg3, col_reg4 = st.columns([2.2, 1, 1, 1.2])

opciones_clientes = ["-- Nuevo Cliente (Formulario Vacío) --"] + [
    f"{k} · {v.get('razon_social', '')}" for k, v in st.session_state.db_clientes.items()
]

with col_reg1:
    cliente_seleccionado = st.selectbox("Seleccionar Cliente Guardado para Cargar / Modificar:", opciones_clientes)

if cliente_seleccionado != "-- Nuevo Cliente (Formulario Vacío) --":
    ruc_elegido = cliente_seleccionado.split(" · ")[0].strip()
    if st.session_state.get("last_loaded_ruc") != ruc_elegido:
        datos_guardados = st.session_state.db_clientes[ruc_elegido]
        st.session_state.form_data.update(datos_guardados)
        st.session_state.last_loaded_ruc = ruc_elegido
        st.rerun()

with col_reg2:
    st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
    if st.button("🗑️ Eliminar Registro", use_container_width=True):
        if cliente_seleccionado != "-- Nuevo Cliente (Formulario Vacío) --":
            ruc_a_borrar = cliente_seleccionado.split(" · ")[0].strip()
            if ruc_a_borrar in st.session_state.db_clientes:
                del st.session_state.db_clientes[ruc_a_borrar]
                guardar_registros(st.session_state.db_clientes)
                st.session_state.last_loaded_ruc = None
                st.success("Cliente eliminado del registro.")
                st.rerun()

with col_reg3:
    st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
    if st.button("✨ Formulario Nuevo", use_container_width=True):
        st.session_state.form_data = {
            "asesor": "JHONNIER VARELA",
            "fecha": datetime.now().strftime("%d/%m/%Y"),
            "hora": datetime.now().strftime("%I:%M %p"),
            "ruc": "", "razon_social": "", "titular": "", "tipo_doc": "DNI", "num_doc": "",
            "lugar_fecha_nac": "", "padres": "", "contacto": "", "direccion": "",
            "correo": "", "indicar": "SI ACEPTO", "tipo_solicitud": "Línea Nueva (Alta)",
            "num_portar": "", "operador": "MOVISTAR", "modalidad_porta": "POSTPAGO",
            "campana_sel": "REGULAR",
            "servicio_sel": "1 PLAY", "tec_elegida": "FTTH", "internet_val": "700",
            "variante_300_2play_it": "Descuento x 6 meses (S/ 64.00)",
            "variante_300_2play_ic": "Descuento x 6 meses (S/ 99.00)",
            "variante_300_3play": "Descuento x 6 meses (S/ 104.00)",
            "variante_700_1play": "Descuento x 6 meses (S/ 69.00)",
            "variante_700_2play_ic": "Descuento x 6 meses (S/ 109.00)",
            "variante_700_2play_it": "Descuento x 6 meses (S/ 74.00)",
            "variante_700_3play": "Descuento x 6 meses (S/ 114.00)",
            "variante_1500": "Estándar S/285",
            "tipo_instalacion_pago": "Sin Pago Adelantado (S/0)",
            "monto_inst_total": 0.0,
            "monto_pago_adelantado": 0.0,
            "monto_cuota_inst": 0.0,
            "total_mesh_solicitados": 0,
            "cant_decos": 0,
            "costo_decos_adc": 0.0,
            "tiene_soundbox": False,
            "costo_soundbox": 0.0,
            "tiene_grabacion": False,
            "es_full_claro": False,
            "full_claro_opcion": "Sí respondió SÍ y aceptó Full Claro en la venta",
            "bono_full_claro": "100"
        }
        st.session_state.last_loaded_ruc = None
        st.rerun()

with col_reg4:
    st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
    json_backup = json.dumps(st.session_state.db_clientes, ensure_ascii=False, indent=2)
    st.download_button(
        label="📥 Descargar Backup",
        data=json_backup,
        file_name="clientes_claro_backup.json",
        mime="application/json",
        use_container_width=True
    )

with st.expander("📤 Restaurar clientes desde archivo JSON de respaldo"):
    tab_archivo, tab_pegar = st.tabs(["📁 Subir archivo", "📋 Pegar texto JSON"])
    
    with tab_archivo:
        archivo_subido = st.file_uploader("Sube tu archivo clientes_claro_backup.json:", type=["json"])
        if archivo_subido is not None:
            try:
                datos_importados = json.load(archivo_subido)
                if isinstance(datos_importados, dict):
                    st.session_state.db_clientes.update(datos_importados)
                    guardar_registros(st.session_state.db_clientes)
                    st.success(f"¡{len(datos_importados)} clientes restaurados exitosamente!")
                    st.rerun()
                else:
                    st.error("El archivo no tiene el formato de diccionario esperado.")
            except Exception as e:
                st.error(f"Error al leer el archivo: {e}")
                
    with tab_pegar:
        st.caption("Si tu navegador bloquea el cargador de archivos, pega aquí el contenido copiado de tu archivo JSON:")
        texto_json = st.text_area("Contenido JSON:", height=100, placeholder='{"20552912170": { ... }}')
        if st.button("Restaurar desde texto pegado", use_container_width=True):
            if texto_json.strip():
                try:
                    datos_pegados = json.loads(texto_json)
                    if isinstance(datos_pegados, dict):
                        st.session_state.db_clientes.update(datos_pegados)
                        guardar_registros(st.session_state.db_clientes)
                        st.success(f"¡{len(datos_pegados)} clientes restaurados exitosamente!")
                        st.rerun()
                    else:
                        st.error("El texto ingresado no es un diccionario JSON válido.")
                except Exception as e:
                    st.error(f"Error al parsear el texto JSON: {e}")
            else:
                st.warning("Pega el texto de tu respaldo primero.")

st.markdown("---")

col_form, col_preview = st.columns([1.05, 1.35], gap="medium")
fd = st.session_state.form_data

# --- COLUMNA 1: FORMULARIO ---
with col_form:
    st.markdown("#### 📝 Llenar / Modificar Datos")

    with st.expander("🎙️ 1. Datos del Asesor y Grabación", expanded=True):
        fd["asesor"] = st.text_input("Nombre del Asesor (a):", value=fd["asesor"])
        c_f1, c_f2 = st.columns(2)
        with c_f1:
            fd["fecha"] = st.text_input("Fecha:", value=fd["fecha"])
        with c_f2:
            fd["hora"] = st.text_input("Hora:", value=fd["hora"])

    with st.expander("🏢 2. Datos de la Empresa y RUC", expanded=True):
        col_ruc_input, col_ruc_btn = st.columns([2.5, 1.2])
        with col_ruc_input:
            input_ruc_nuevo = st.text_input("Número de RUC:", value=fd["ruc"], placeholder="Ej. 20601816254 o 10456789012", max_chars=11)
        with col_ruc_btn:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            buscar_ruc_btn = st.button("🔍 Buscar SUNAT", use_container_width=True)

        if buscar_ruc_btn or (len(input_ruc_nuevo.strip()) == 11 and input_ruc_nuevo.strip() != fd["ruc"]):
            fd["ruc"] = input_ruc_nuevo.strip()
            if not es_ruc_persona_natural(fd["ruc"]):
                rz_encontrada = consultar_sunat_online(fd["ruc"])
                if rz_encontrada:
                    fd["razon_social"] = rz_encontrada
                    st.success(f"Encontrado: {rz_encontrada}")
                    st.rerun()
                elif buscar_ruc_btn:
                    st.info("No se encontró automáticamente. Puedes escribir la Razón Social abajo.")

        fd["ruc"] = input_ruc_nuevo
        if es_ruc_persona_natural(fd["ruc"]):
            fd["razon_social"] = ""
            st.caption("ℹ️ **RUC Persona Natural (10/15):** Se omite el campo Razón Social en el contrato.")
        else:
            fd["razon_social"] = st.text_input("Nombre de Razón Social:", value=fd["razon_social"], placeholder="Ej. RINCONCITO PUNTO Y SABOR S.A.C.")

    with st.expander("👤 3. Datos del Titular y Preguntas de Seguridad", expanded=True):
        fd["titular"] = st.text_input("Nombres y apellidos completos:", value=fd["titular"], placeholder="Ej. WADNER MATEO FLORES CANTARO")
        
        col_tdoc, col_ndoc = st.columns([1, 1.4])
        tipos_doc_lista = ["DNI", "Carnet de Extranjería (CE)", "Pasaporte", "RUC 10"]
        tipo_actual = fd.get("tipo_doc", "DNI")
        idx_tdoc = tipos_doc_lista.index(tipo_actual) if tipo_actual in tipos_doc_lista else 0
        with col_tdoc:
            fd["tipo_doc"] = st.selectbox("Tipo de documento:", tipos_doc_lista, index=idx_tdoc)
        with col_ndoc:
            fd["num_doc"] = st.text_input("Número de documento:", value=fd.get("num_doc", ""), placeholder="Ej. 09353910")

        lfn_val = fd.get("lugar_fecha_nac", "").replace('"', '')
        fd["lugar_fecha_nac"] = st.text_input("Lugar y fecha de nacimiento:", value=lfn_val, placeholder="Ej. JUNIN - HUANCAYO 18/05/1967")
        fd["padres"] = st.text_input("Nombre de sus padres:", value=fd["padres"], placeholder="Ej. JUSTINA y BONIFACIO")
        fd["contacto"] = st.text_input("Numero de contacto:", value=fd["contacto"], placeholder="Ej. 993083718", max_chars=9)

    with st.expander("📍 4. Dirección, Facturación y Conformidad", expanded=True):
        fd["direccion"] = st.text_area("Dirección de instalación y facturación:", value=fd["direccion"], placeholder="Ej. CALLE FRANCISCO LAZO NRO. 2055 LINCE", height=60)
        fd["correo"] = st.text_input("Correo electrónico:", value=fd["correo"], placeholder="Ej. contacto@empresa.com")
        idx_ind = 0 if fd["indicar"] == "SI ACEPTO" else 1
        fd["indicar"] = st.selectbox("INDICAR CONFORMIDAD:", ["SI ACEPTO", "NO ACEPTO"], index=idx_ind)

    with st.expander("📞 5. Modalidad de Instalación (Alta o Portabilidad)", expanded=True):
        idx_tsol = 0 if fd["tipo_solicitud"] == "Línea Nueva (Alta)" else 1
        fd["tipo_solicitud"] = st.radio("Tipo de Solicitud:", ["Línea Nueva (Alta)", "Portabilidad"], index=idx_tsol, horizontal=True)

        if fd["tipo_solicitud"] == "Portabilidad":
            col_p1, col_p2 = st.columns(2)
            with col_p1:
                fd["num_portar"] = st.text_input("Número que desea portar:", value=fd["num_portar"], placeholder="Ej. 12350253", max_chars=9)
                lista_op = ["MOVISTAR", "ENTEL", "BITEL"]
                idx_op = lista_op.index(fd["operador"]) if fd["operador"] in lista_op else 0
                fd["operador"] = st.selectbox("Empresa operadora actual:", lista_op, index=idx_op)
            with col_p2:
                lista_mod = ["POSTPAGO", "CONTROL", "PREPAGO"]
                idx_mod = lista_mod.index(fd["modalidad_porta"]) if fd["modalidad_porta"] in lista_mod else 0
                fd["modalidad_porta"] = st.selectbox("Modalidad de servicio:", lista_mod, index=idx_mod)
        else:
            fd["num_portar"] = ""
            fd["operador"] = ""
            fd["modalidad_porta"] = ""

    with st.expander("🌐 6. Campaña, Paquete, Tecnología y Tarifas", expanded=True):
        lista_camp = ["REGULAR", "PROMO 1 SOL"]
        idx_camp = lista_camp.index(fd.get("campana_sel", "REGULAR")) if fd.get("campana_sel", "REGULAR") in lista_camp else 0
        fd["campana_sel"] = st.selectbox("Campaña:", lista_camp, index=idx_camp)

        lista_serv = ["1 PLAY", "1 PLAY TELF", "2 PLAY I+C", "2 PLAY I+T", "3 PLAY"]
        idx_serv = lista_serv.index(fd["servicio_sel"]) if fd["servicio_sel"] in lista_serv else 4
        fd["servicio_sel"] = st.selectbox("SERVICIO:", lista_serv, index=idx_serv)

        lista_tec = ["FTTH", "HFC"]
        idx_tec = lista_tec.index(fd["tec_elegida"]) if fd["tec_elegida"] in lista_tec else 0
        fd["tec_elegida"] = st.selectbox("Tecnología:", lista_tec, index=idx_tec)

        tiene_net = fd["servicio_sel"] in ["1 PLAY", "2 PLAY I+C", "2 PLAY I+T", "3 PLAY"]
        if tiene_net:
            lista_spd = ["200", "300", "700", "850", "1000", "1500"]
            if fd["internet_val"] == "600":
                fd["internet_val"] = "700"
            if fd["internet_val"] not in lista_spd:
                fd["internet_val"] = "200"
            idx_spd = lista_spd.index(fd["internet_val"])
            nueva_velocidad = st.selectbox("internet (Velocidad Mbps):", lista_spd, index=idx_spd)
            if nueva_velocidad != fd["internet_val"]:
                fd["internet_val"] = nueva_velocidad
                vel_n = int(nueva_velocidad)
                if vel_n >= 1000:
                    fd["total_mesh_solicitados"] = 2
                elif vel_n >= 850:
                    fd["total_mesh_solicitados"] = 1
                else:
                    fd["total_mesh_solicitados"] = 0
                st.rerun()

            tarifa_base = CATALOGO_PRECIOS.get(fd["servicio_sel"], CATALOGO_PRECIOS["1 PLAY"]).get(
                fd["internet_val"],
                {"reg": 69.0, "promo": 69.0, "bono": "400", "meses_bono": 6, "meses_promo": 0, "cloud_count": 3}
            )
            tarifa_obj = dict(tarifa_base)

            if fd["servicio_sel"] == "2 PLAY I+T" and fd["internet_val"] == "300":
                opciones_300_it = [
                    "Descuento x 6 meses (S/ 64.00)",
                    "Descuento x 12 meses (S/ 70.00)",
                    "Sin descuento (Regular S/ 84.00)"
                ]
                var_300_act = fd.get("variante_300_2play_it", opciones_300_it[0])
                idx_300 = opciones_300_it.index(var_300_act) if var_300_act in opciones_300_it else 0
                fd["variante_300_2play_it"] = st.selectbox("Promoción 2 PLAY I+T 300 Mbps:", opciones_300_it, index=idx_300)
                if "64.00" in fd["variante_300_2play_it"]:
                    tarifa_obj["reg"] = 84.0
                    tarifa_obj["promo"] = 64.0
                    tarifa_obj["meses_promo"] = 6
                elif "70.00" in fd["variante_300_2play_it"]:
                    tarifa_obj["reg"] = 84.0
                    tarifa_obj["promo"] = 70.0
                    tarifa_obj["meses_promo"] = 12
                else:
                    tarifa_obj["reg"] = 84.0
                    tarifa_obj["promo"] = 84.0
                    tarifa_obj["meses_promo"] = 0

            if fd["servicio_sel"] == "2 PLAY I+C" and fd["internet_val"] == "300":
                opciones_300_ic = [
                    "Descuento x 6 meses (S/ 99.00)",
                    "Descuento x 12 meses (S/ 129.00)",
                    "Sin descuento (Regular S/ 160.00)"
                ]
                var_300_ic_act = fd.get("variante_300_2play_ic", opciones_300_ic[0])
                idx_300_ic = opciones_300_ic.index(var_300_ic_act) if var_300_ic_act in opciones_300_ic else 0
                fd["variante_300_2play_ic"] = st.selectbox("Promoción 2 PLAY I+C 300 Mbps:", opciones_300_ic, index=idx_300_ic)
                if "99.00" in fd["variante_300_2play_ic"]:
                    tarifa_obj["reg"] = 160.0
                    tarifa_obj["promo"] = 99.0
                    tarifa_obj["meses_promo"] = 6
                elif "129.00" in fd["variante_300_2play_ic"]:
                    tarifa_obj["reg"] = 160.0
                    tarifa_obj["promo"] = 129.0
                    tarifa_obj["meses_promo"] = 12
                else:
                    tarifa_obj["reg"] = 160.0
                    tarifa_obj["promo"] = 160.0
                    tarifa_obj["meses_promo"] = 0

            if fd["servicio_sel"] == "3 PLAY" and fd["internet_val"] == "300":
                opciones_300_3p = [
                    "Descuento x 6 meses (S/ 104.00)",
                    "Descuento x 12 meses (S/ 134.00)",
                    "Sin descuento (Regular S/ 165.00)"
                ]
                var_300_3p_act = fd.get("variante_300_3play", opciones_300_3p[0])
                idx_300_3p = opciones_300_3p.index(var_300_3p_act) if var_300_3p_act in opciones_300_3p else 0
                fd["variante_300_3play"] = st.selectbox("Promoción 3 PLAY 300 Mbps:", opciones_300_3p, index=idx_300_3p)
                if "104.00" in fd["variante_300_3play"]:
                    tarifa_obj["reg"] = 165.0
                    tarifa_obj["promo"] = 104.0
                    tarifa_obj["meses_promo"] = 6
                elif "134.00" in fd["variante_300_3play"]:
                    tarifa_obj["reg"] = 165.0
                    tarifa_obj["promo"] = 134.0
                    tarifa_obj["meses_promo"] = 12
                else:
                    tarifa_obj["reg"] = 165.0
                    tarifa_obj["promo"] = 165.0
                    tarifa_obj["meses_promo"] = 0

            if fd["servicio_sel"] == "1 PLAY" and fd["internet_val"] == "700":
                opciones_700_1p = [
                    "Descuento x 6 meses (S/ 69.00)",
                    "Descuento x 12 meses (S/ 75.00)",
                    "Sin descuento (Regular S/ 89.00)"
                ]
                var_700_1p_act = fd.get("variante_700_1play", opciones_700_1p[0])
                idx_700_1p = opciones_700_1p.index(var_700_1p_act) if var_700_1p_act in opciones_700_1p else 0
                fd["variante_700_1play"] = st.selectbox("Promoción 1 PLAY 700 Mbps:", opciones_700_1p, index=idx_700_1p)
                if "69.00" in fd["variante_700_1play"]:
                    tarifa_obj["reg"] = 89.0
                    tarifa_obj["promo"] = 69.0
                    tarifa_obj["meses_promo"] = 6
                elif "75.00" in fd["variante_700_1play"]:
                    tarifa_obj["reg"] = 89.0
                    tarifa_obj["promo"] = 75.0
                    tarifa_obj["meses_promo"] = 12
                else:
                    tarifa_obj["reg"] = 89.0
                    tarifa_obj["promo"] = 89.0
                    tarifa_obj["meses_promo"] = 0

            if fd["servicio_sel"] == "2 PLAY I+C" and fd["internet_val"] == "700":
                opciones_700_ic = [
                    "Descuento x 6 meses (S/ 109.00)",
                    "Descuento x 12 meses (S/ 139.00)",
                    "Sin descuento (Regular S/ 170.00)"
                ]
                var_700_ic_act = fd.get("variante_700_2play_ic", opciones_700_ic[0])
                idx_700_ic = opciones_700_ic.index(var_700_ic_act) if var_700_ic_act in opciones_700_ic else 0
                fd["variante_700_2play_ic"] = st.selectbox("Promoción 2 PLAY I+C 700 Mbps:", opciones_700_ic, index=idx_700_ic)
                if "109.00" in fd["variante_700_2play_ic"]:
                    tarifa_obj["reg"] = 170.0
                    tarifa_obj["promo"] = 109.0
                    tarifa_obj["meses_promo"] = 6
                elif "139.00" in fd["variante_700_2play_ic"]:
                    tarifa_obj["reg"] = 170.0
                    tarifa_obj["promo"] = 139.0
                    tarifa_obj["meses_promo"] = 12
                else:
                    tarifa_obj["reg"] = 170.0
                    tarifa_obj["promo"] = 170.0
                    tarifa_obj["meses_promo"] = 0

            if fd["servicio_sel"] == "2 PLAY I+T" and fd["internet_val"] == "700":
                opciones_700_it = [
                    "Descuento x 6 meses (S/ 74.00)",
                    "Descuento x 12 meses (S/ 80.00)",
                    "Sin descuento (Regular S/ 94.00)"
                ]
                var_700_it_act = fd.get("variante_700_2play_it", opciones_700_it[0])
                idx_700_it = opciones_700_it.index(var_700_it_act) if var_700_it_act in opciones_700_it else 0
                fd["variante_700_2play_it"] = st.selectbox("Promoción 2 PLAY I+T 700 Mbps:", opciones_700_it, index=idx_700_it)
                if "74.00" in fd["variante_700_2play_it"]:
                    tarifa_obj["reg"] = 94.0
                    tarifa_obj["promo"] = 74.0
                    tarifa_obj["meses_promo"] = 6
                elif "80.00" in fd["variante_700_2play_it"]:
                    tarifa_obj["reg"] = 94.0
                    tarifa_obj["promo"] = 80.0
                    tarifa_obj["meses_promo"] = 12
                else:
                    tarifa_obj["reg"] = 94.0
                    tarifa_obj["promo"] = 94.0
                    tarifa_obj["meses_promo"] = 0

            if fd["servicio_sel"] == "3 PLAY" and fd["internet_val"] == "700":
                opciones_700_3p = [
                    "Descuento x 6 meses (S/ 114.00)",
                    "Descuento x 12 meses (S/ 144.00)",
                    "Sin descuento (Regular S/ 175.00)"
                ]
                var_700_3p_act = fd.get("variante_700_3play", opciones_700_3p[0])
                idx_700_3p = opciones_700_3p.index(var_700_3p_act) if var_700_3p_act in opciones_700_3p else 0
                fd["variante_700_3play"] = st.selectbox("Promoción 3 PLAY 700 Mbps:", opciones_700_3p, index=idx_700_3p)
                if "114.00" in fd["variante_700_3play"]:
                    tarifa_obj["reg"] = 175.0
                    tarifa_obj["promo"] = 114.0
                    tarifa_obj["meses_promo"] = 6
                elif "144.00" in fd["variante_700_3play"]:
                    tarifa_obj["reg"] = 175.0
                    tarifa_obj["promo"] = 144.0
                    tarifa_obj["meses_promo"] = 12
                else:
                    tarifa_obj["reg"] = 175.0
                    tarifa_obj["promo"] = 175.0
                    tarifa_obj["meses_promo"] = 0

            if fd["internet_val"] == "1500":
                if fd["servicio_sel"] == "2 PLAY I+C":
                    opciones_1500 = [
                        "Estándar Pro S/285 (Sin Descuento)",
                        "Estándar Pro S/325 (Promo S/255 x 6 meses)"
                    ]
                    sel_var = st.selectbox("Modalidad Plan 1500 Mbps:", opciones_1500, index=0)
                    if "S/325" in sel_var:
                        tarifa_obj["reg"] = 325.0
                        tarifa_obj["promo"] = 255.0
                        tarifa_obj["meses_promo"] = 6
                    else:
                        tarifa_obj["reg"] = 285.0
                        tarifa_obj["promo"] = 285.0
                        tarifa_obj["meses_promo"] = 0

                elif fd["servicio_sel"] == "3 PLAY":
                    opciones_1500 = [
                        "Estándar S/290 (Sin Descuento)",
                        "Superior S/330 (Promo S/260 x 6 meses)"
                    ]
                    sel_var = st.selectbox("Modalidad Plan 1500 Mbps:", opciones_1500, index=0)
                    if "S/330" in sel_var:
                        tarifa_obj["reg"] = 330.0
                        tarifa_obj["promo"] = 260.0
                        tarifa_obj["meses_promo"] = 6
                    else:
                        tarifa_obj["reg"] = 290.0
                        tarifa_obj["promo"] = 290.0
                        tarifa_obj["meses_promo"] = 0
        else:
            fd["internet_val"] = "NO APLICA"
            tarifa_obj = dict(CATALOGO_PRECIOS["1 PLAY TELF"]["NO APLICA"])
            st.selectbox("internet (Velocidad Mbps):", ["NO APLICA (Solo Telefonía)"], disabled=True)

        if fd["campana_sel"] == "PROMO 1 SOL":
            if fd["servicio_sel"] == "1 PLAY" and fd["internet_val"] in ["400", "600", "700"]:
                tarifa_obj["promo"] = 1.00
                tarifa_obj["meses_promo"] = 2
            else:
                st.warning("⚠️ La campaña PROMO 1 SOL aplica únicamente para el paquete 1 PLAY de 700 Mbps. Se aplicará la tarifa regular.")

        if tarifa_obj["meses_promo"] > 0 and tarifa_obj["promo"] < tarifa_obj["reg"]:
            st.info(f"💡 **Tarifa Regular:** S/ {tarifa_obj['reg']:.2f} | **Promo:** S/ {tarifa_obj['promo']:.2f} por {tarifa_obj['meses_promo']} meses | **Bono:** {tarifa_obj['bono']} Mbps ({tarifa_obj.get('meses_bono', 12)} meses)")
        else:
            bono_txt = f" | **Bono:** {tarifa_obj['bono']} Mbps ({tarifa_obj.get('meses_bono', 12)} meses)" if tarifa_obj['bono'] != "-" else ""
            st.info(f"💡 **Tarifa Mensual:** S/ {tarifa_obj['reg']:.2f}{bono_txt}")

        lista_inst = ["Sin Pago Adelantado (S/0)", "Sin Pago Adelantado (Financiado)", "Con Pago Adelantado"]
        inst_actual = fd.get("tipo_instalacion_pago", "Sin Pago Adelantado (S/0)")
        idx_inst = lista_inst.index(inst_actual) if inst_actual in lista_inst else 0
        fd["tipo_instalacion_pago"] = st.selectbox("Evaluación Crediticia SEC (Instalación):", lista_inst, index=idx_inst)

        if fd["tipo_instalacion_pago"] == "Sin Pago Adelantado (S/0)":
            fd["monto_inst_total"] = 0.0
            fd["monto_pago_adelantado"] = 0.0
            fd["monto_cuota_inst"] = 0.0
        elif fd["tipo_instalacion_pago"] == "Sin Pago Adelantado (Financiado)":
            c_i1, c_i2 = st.columns(2)
            with c_i1:
                fd["monto_inst_total"] = st.number_input("Tarifa instalación total (S/):", min_value=0.0, value=float(fd.get("monto_inst_total", 120.0)), step=10.0)
            with c_i2:
                fd["monto_cuota_inst"] = st.number_input("Cuota mensual x 6 meses (S/):", min_value=0.0, value=float(fd.get("monto_cuota_inst", 20.0)), step=5.0)
            fd["monto_pago_adelantado"] = 0.0
        else:
            c_i1, c_i2, c_i3 = st.columns(3)
            with c_i1:
                fd["monto_inst_total"] = st.number_input("Tarifa total (S/):", min_value=0.0, value=float(fd.get("monto_inst_total", 120.0)), step=10.0)
            with c_i2:
                fd["monto_pago_adelantado"] = st.number_input("Adelanto (S/):", min_value=0.0, value=float(fd.get("monto_pago_adelantado", 60.0)), step=10.0)
            with c_i3:
                fd["monto_cuota_inst"] = st.number_input("Cuota x 6m (S/):", min_value=0.0, value=float(fd.get("monto_cuota_inst", 10.0)), step=5.0)

    with st.expander("📦 7. Repetidores WiFi 360, Decos y Full Claro", expanded=True):
        tiene_tv = fd["servicio_sel"] in ["2 PLAY I+C", "3 PLAY"]
        
        col_eq1, col_eq2 = st.columns(2)
        with col_eq1:
            fd["total_mesh_solicitados"] = st.number_input(
                "Total Repetidores WiFi 360 solicitados:",
                min_value=0,
                max_value=6,
                value=int(fd.get("total_mesh_solicitados", 0)),
                step=1
            )
            decos_inc, mesh_gratis, mesh_pagados = calcular_equipos_y_mesh(
                fd["internet_val"],
                tiene_tv,
                fd["total_mesh_solicitados"]
            )
            st.caption(f"🟢 Gratis: **{mesh_gratis}** | 💰 Con costo (S/10 c/u): **{mesh_pagados}**")

        with col_eq2:
            if tiene_tv:
                fd["cant_decos"] = st.number_input("Decos TV Adicionales (con costo):", min_value=0, max_value=4, value=int(fd.get("cant_decos", 0)), step=1)
                if fd["cant_decos"] > 0:
                    fd["costo_decos_adc"] = st.number_input("Costo total mensual decos adc (S/):", min_value=0.0, value=float(fd.get("costo_decos_adc", 0.0)), step=5.0)
                else:
                    fd["costo_decos_adc"] = 0.0
                st.caption(f"🟢 Decos incluidos en plan: **{decos_inc}**")
            else:
                fd["cant_decos"] = 0
                fd["costo_decos_adc"] = 0.0
                st.selectbox("Decos TV Adicionales:", ["NO APLICA (Sin TV)"], disabled=True)

        if tiene_tv:
            c_tv_ex1, c_tv_ex2 = st.columns(2)
            with c_tv_ex1:
                fd["tiene_soundbox"] = st.checkbox("¿Deco Soundbox adicional?", value=bool(fd.get("tiene_soundbox", False)))
                if fd["tiene_soundbox"]:
                    fd["costo_soundbox"] = st.number_input("Costo Soundbox (S/):", min_value=0.0, value=float(fd.get("costo_soundbox", 15.0)), step=5.0)
                else:
                    fd["costo_soundbox"] = 0.0
            with c_tv_ex2:
                fd["tiene_grabacion"] = st.checkbox("¿Grabación 100h (S/20)?", value=bool(fd.get("tiene_grabacion", False)))
        else:
            fd["tiene_soundbox"] = False
            fd["costo_soundbox"] = 0.0
            fd["tiene_grabacion"] = False

        if tiene_net:
            st.markdown("---")
            fd["es_full_claro"] = st.checkbox("¿Aplica Full Claro / Mi Claro? (Mostrar en contrato)", value=bool(fd.get("es_full_claro", False)))
            if fd["es_full_claro"]:
                lista_fc = [
                    "Sí respondió SÍ y aceptó Full Claro en la venta",
                    "Sí respondió SÍ, pero NO aceptó Full Claro en la venta",
                    "Respondió NO (No desea información)"
                ]
                fc_actual = fd.get("full_claro_opcion", lista_fc[0])
                idx_fc = lista_fc.index(fc_actual) if fc_actual in lista_fc else 0
                fd["full_claro_opcion"] = st.selectbox("Locución Full Claro (Respuesta del cliente):", lista_fc, index=idx_fc)
                if fd["full_claro_opcion"] == lista_fc[0]:
                    fd["bono_full_claro"] = st.text_input("Bono velocidad Full Claro (Mbps):", value=str(fd.get("bono_full_claro", "100")))
        else:
            fd["es_full_claro"] = False

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("💾 Guardar / Actualizar Datos del Cliente", type="primary", use_container_width=True):
        if not fd["ruc"].strip():
            st.warning("Ingresa un número de RUC para guardar el cliente.")
        else:
            st.session_state.db_clientes[fd["ruc"].strip()] = dict(fd)
            guardar_registros(st.session_state.db_clientes)
            st.success(f"¡Registro guardado exitosamente para {fd['ruc']} - {fd['razon_social'] or fd['titular']}!")
            st.rerun()

tiene_telf = fd["servicio_sel"] in ["1 PLAY TELF", "2 PLAY I+T", "3 PLAY"]
tiene_tv = fd["servicio_sel"] in ["2 PLAY I+C", "3 PLAY"]

doc_tipo_sel = fd.get("tipo_doc", "DNI")
doc_num_ingresado = fd.get("num_doc", "").strip()
doc_completo_texto = f"{doc_tipo_sel} N°: {doc_num_ingresado}" if doc_num_ingresado else ""

datos_actuales = {
    "asesor": fd["asesor"],
    "fecha": fd["fecha"],
    "hora": fd["hora"],
    "ruc": fd["ruc"],
    "razon_social": fd["razon_social"],
    "titular": fd["titular"],
    "tipo_doc": doc_tipo_sel,
    "num_doc": doc_num_ingresado,
    "doc_completo": doc_completo_texto,
    "lugar_fecha_nac": fd["lugar_fecha_nac"],
    "padres": fd["padres"],
    "contacto": fd["contacto"],
    "direccion": fd["direccion"],
    "correo": fd["correo"],
    "indicar": fd["indicar"]
}

plan_info_actual = {
    "campana": fd.get("campana_sel", "REGULAR"),
    "servicio": fd["servicio_sel"],
    "tecnologia": fd["tec_elegida"],
    "internet": fd["internet_val"],
    "tarifa_reg": tarifa_obj["reg"],
    "tarifa_promo": tarifa_obj["promo"],
    "bono": tarifa_obj["bono"],
    "meses_bono": tarifa_obj.get("meses_bono", 12),
    "meses_promo": tarifa_obj["meses_promo"],
    "cloud_count": tarifa_obj["cloud_count"],
    "tiene_telf": tiene_telf,
    "tiene_tv": tiene_tv,
    "tiene_net": tiene_net,
    "tipo_instalacion_pago": fd.get("tipo_instalacion_pago", "Sin Pago Adelantado (S/0)"),
    "monto_inst_total": float(fd.get("monto_inst_total", 0.0)),
    "monto_pago_adelantado": float(fd.get("monto_pago_adelantado", 0.0)),
    "monto_cuota_inst": float(fd.get("monto_cuota_inst", 0.0)),
    "total_mesh_solicitados": int(fd["total_mesh_solicitados"]),
    "cant_decos": int(fd["cant_decos"]),
    "costo_decos_adc": float(fd.get("costo_decos_adc", 0.0)),
    "tiene_soundbox": bool(fd.get("tiene_soundbox", False)),
    "costo_soundbox": float(fd.get("costo_soundbox", 0.0)),
    "tiene_grabacion": bool(fd.get("tiene_grabacion", False)),
    "es_full_claro": bool(fd.get("es_full_claro", False)),
    "full_claro_opcion": fd.get("full_claro_opcion", "Sí respondió SÍ y aceptó Full Claro en la venta"),
    "bono_full_claro": str(fd.get("bono_full_claro", "100")),
    "es_portabilidad": (fd["tipo_solicitud"] == "Portabilidad"),
    "num_portar": fd["num_portar"],
    "operador": fd["operador"],
    "modalidad_porta": fd["modalidad_porta"]
}

if es_ruc_persona_natural(fd["ruc"]):
    linea_ruc_html = f"<b>1) Numero de RUC:</b> {fd['ruc'] or ''}"
else:
    linea_ruc_html = f"<b>1) Numero de RUC:</b> {fd['ruc'] or ''}&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<b>2) Nombre de Razón Social:</b> {fd['razon_social'] or ''}"

# --- COLUMNA 2: SELECTOR DE VISTA Y VISUALIZACIÓN ---
with col_preview:
    st.markdown("#### 👁️ Seleccionar Vista Previa")
    vista_seleccionada = st.radio(
        "Modo de vista:",
        ["📋 Validación de Datos (Puntos 1 al 7)", "📑 Speech Legal Completo"],
        horizontal=True,
        label_visibility="collapsed"
    )

    if vista_seleccionada == "📋 Validación de Datos (Puntos 1 al 7)":
        html_validacion_separada = f"""
        <!DOCTYPE html>
        <html>
        <head>
        <meta charset="utf-8">
        <style>
            body {{
                margin: 0;
                padding: 16px;
                background-color: transparent;
                font-family: 'Segoe UI', Arial, sans-serif;
                color: #111111;
            }}
            .caja-validacion {{
                background: #ffffff;
                border: 2px solid #0056b3;
                border-radius: 6px;
                padding: 30px 34px;
                line-height: 1.8;
                font-size: 14.5px;
                box-shadow: 0 4px 14px rgba(0,0,0,0.12);
            }}
            .linea-val {{
                margin-bottom: 12px;
            }}
            .linea-val b {{
                color: #000000;
                font-weight: 700;
            }}
            .correo-link {{
                color: #0044cc;
                text-decoration: underline;
                font-weight: 500;
            }}
            .box-indicar {{
                margin-top: 24px;
                background-color: #ffff00;
                padding: 8px 14px;
                display: inline-block;
                font-weight: 900;
                color: #d90000;
                font-size: 14px;
                border-radius: 3px;
                border: 1px solid #e6e600;
            }}
        </style>
        </head>
        <body>
            <div class="caja-validacion">
                <div class="linea-val">
                    {linea_ruc_html}
                </div>
                <div class="linea-val">
                    <b>1) Nombres y apellidos completos:</b> {fd['titular'] or ''}
                </div>
                <div class="linea-val">
                    <b>2) Tipo y número de documento de identidad:</b> {doc_completo_texto}
                </div>
                <div class="linea-val">
                    <b>3) Lugar y fecha de nacimiento:</b> {fd['lugar_fecha_nac'] or ''}
                </div>
                <div class="linea-val">
                    <b>4) Nombre de sus padres:</b> {fd['padres'] or ''}
                </div>
                <div class="linea-val">
                    <b>5) Numero de contacto:</b> {fd['contacto'] or ''}
                </div>
                <div class="linea-val">
                    <b>6) Dirección de instalación y facturación:</b> {fd['direccion'] or ''}
                </div>
                <div class="linea-val">
                    <b>7) Correo electrónico, ya que por ese medio se enviarán las condiciones de su plan y recibo del servicio:</b><br>
                    <span class="correo-link">{fd['correo'] or ''}</span>
                </div>
                <div class="box-indicar">
                    INDICAR: {fd['indicar']}
                </div>
            </div>
        </body>
        </html>
        """
        components.html(html_validacion_separada, height=520, scrolling=True)

    else:
        nom_tec_html = "Fibra Óptica" if fd["tec_elegida"] == "FTTH" else "Fibra Coaxial"
        nombre_plan_mostrar_html = normalizar_nombre_servicio(fd["servicio_sel"])
        lista_cloud = obtener_servicios_cloud(tarifa_obj["cloud_count"], fd["internet_val"])
        cloud_items_html = "".join([f"<div>&nbsp;&nbsp;&nbsp;&nbsp;{c}</div>" for c in lista_cloud])
        decos_inc, mesh_gratis, mesh_pagados = calcular_equipos_y_mesh(
            fd["internet_val"],
            tiene_tv,
            fd["total_mesh_solicitados"]
        )

        portabilidad_html = ""
        if fd["tipo_solicitud"] == "Portabilidad":
            portabilidad_html = f"""
            <div style="margin-top: 14px; margin-bottom: 14px; padding: 10px 14px; background-color: #fcfcfc; border-left: 3px solid #DA291C;">
                <div style="font-weight: bold; margin-bottom: 6px;">Por favor indique lo siguiente:</div>
                <div>• Número que desea portar: <b>{fd['num_portar'] or '_________'}</b></div>
                <div>• Empresa operadora actual: <b>{fd['operador'] or '_________'}</b></div>
                <div>• Modalidad de servicio: <b>{fd['modalidad_porta'] or '_________'}</b></div>
                <div style="margin-top: 4px;">La portabilidad es gratuita y demora 24 horas desde la solicitud.</div>
            </div>
            """

        if plan_info_actual["tipo_instalacion_pago"] == "Con Pago Adelantado":
            inst_html = f"""
            <p style="margin: 0 0 10px 0; text-align: justify;">
                La tarifa de instalación es de <b>S/{plan_info_actual['monto_inst_total']:.2f}</b> (incluido I.G.V). Deberá realizar un pago adelantado de <b>S/{plan_info_actual['monto_pago_adelantado']:.2f}</b> antes de la instalación, y la diferencia en 6 cuotas mensuales de <b>S/{plan_info_actual['monto_cuota_inst']:.2f}</b> durante 6 meses, a partir del primer mes. Si cancela el servicio antes de los 6 meses, deberá pagar el monto restante.
            </p>
            """
        else:
            t_inst = plan_info_actual["monto_inst_total"]
            c_inst = plan_info_actual["monto_cuota_inst"]
            inst_html = f"""
            <p style="margin: 0 0 10px 0; text-align: justify;">
                La tarifa de instalación es de <b>S/{t_inst:g}</b> (incluido I.G.V). El cual se pagará en cuotas mensuales de <b>S/{c_inst:g}</b> durante 6 meses, a partir del primer recibo. Si cancela el servicio antes de los 6 meses, deberá pagar el monto restante.
            </p>
            """

        telf_html = ""
        if tiene_telf:
            telf_html = """
            <div style="margin-top: 6px;">• Telefonía fija con 5000 minutos para llamar a destinos nacionales fijo y móvil 100 minutos para fijos de: E.E.U.U.(incluido Alaska y Hawái), México, Puerto Rico y Canadá.</div>
            """

        tv_canales_html = ""
        if tiene_tv:
            if fd["tec_elegida"] == "FTTH":
                tv_canales_html = "<div style='margin-top: 6px;'>• <b>Claro TV+ Estándar Pro con 105 canales</b>.</div>"
            else:
                tv_canales_html = "<div style='margin-top: 6px;'>• <b>Claro TV Estándar Pro con 62 canales en HD y 102 canales en Standard</b>.</div>"
            if decos_inc == 2:
                tv_canales_html += "<div style='margin-top: 4px;'>• Incluye 2 decodificadores de TV (1 decodificador incluido con el plan de TV y un adicional sin costo).</div>"
            else:
                tv_canales_html += "<div style='margin-top: 4px;'>• Incluye 1 decodificador de TV (el que viene por defecto con el plan de TV).</div>"

        wifi_inc_html = ""
        if mesh_gratis == 1:
            wifi_inc_html = "<div style='margin-top: 6px;'>• Recibirá Un servicio WIFI 360 sin costo que incluye el equipo repetidor en préstamo.</div>"
        elif mesh_gratis >= 2:
            wifi_inc_html = "<div style='margin-top: 6px;'>• Recibirá Dos servicios WIFI 360 sin costo que incluyen los equipos repetidores en préstamo.</div>"

        bono_meses_val = tarifa_obj.get("meses_bono", 12)
        bono_html = ""
        if tarifa_obj["bono"] != "-":
            bono_html = f"<div style='margin-top: 6px;'>• Por promoción los {bono_meses_val} primeros meses navegará a una velocidad de <b>{tarifa_obj['bono']} Megabits por segundo</b>.</div>"

        promo_html = ""
        if tarifa_obj["meses_promo"] > 0 and tarifa_obj["promo"] < tarifa_obj["reg"]:
            promo_html = f"""
            <div style="margin-top: 6px;">• Además, por los {tarifa_obj['meses_promo']} primeros meses <b>DEBERÁ PAGAR S/ {tarifa_obj['promo']:.2f} al mes</b> (incluido I.G.V). Luego se le cobrará la tarifa regular. Los servicios adicionales no están incluidos en la promoción.</div>
            """

        cant_decos_adc = plan_info_actual["cant_decos"]
        tiene_sb = plan_info_actual["tiene_soundbox"]
        tiene_grab = plan_info_actual["tiene_grabacion"]

        adicionales_html = ""
        if mesh_pagados > 0 or cant_decos_adc > 0 or tiene_sb or tiene_grab:
            adicionales_html += "<div style='font-weight: bold; margin-top: 10px; margin-bottom: 4px;'>Además, Ud solicitó los siguientes servicios adicionales:</div>"
            if mesh_pagados > 0:
                costo_m = mesh_pagados * 10.0
                adicionales_html += f"<div>• Servicio Wifi 360 por S/ {costo_m:.2f} al mes (incluido I.G.V) adicional a su paquete, el cual permite extender la señal del internet, gestionar y monitorear su WIFI. Incluye {mesh_pagados} repetidor(es) entregado(s) en calidad de préstamo.</div>"
            if tiene_sb:
                adicionales_html += f"<div>• Decodificador Soundbox por S/ {plan_info_actual['costo_soundbox']:.2f} al mes adicional (incluido I.G.V) a su paquete: Este equipo le permite disfrutar de sonido envolvente en contenidos compatibles con Dolby, gestionar funciones mediante el Asistente de Google por voz y acceder a contenido en resolución 4K, siempre que el dispositivo y el contenido lo permitan.</div>"
            if tiene_tv and cant_decos_adc > 0:
                tipo_deco_txt = "Claro TV+" if fd["tec_elegida"] == "FTTH" else "Claro TV HDTV"
                adicionales_html += f"<div>• Puntos adicionales de TV por un total de S/ {plan_info_actual['costo_decos_adc']:.2f} al mes (incluido I.G.V) adicional a su paquete, compuesto por {cant_decos_adc} de {tipo_deco_txt}.</div>"
            if tiene_grab:
                if fd["tec_elegida"] == "FTTH":
                    adicionales_html += "<div>• Paquete Grabación 100 horas (FTTH): El decodificador CLARO TV IPTV le brinda Grabación 100 horas por un costo de S/ 20 soles mensuales (incluido I.G.V).</div>"
                else:
                    adicionales_html += "<div>• Paquete con Deco IPTV - Grabación 100 horas (HFC): El servicio adicional de Grabación de 100 horas incluye un decodificador CLARO TV IPTV por un costo de S/ 20 soles mensuales (Incluido I.G.V).</div>"

        tipo_router_html = "ONT" if fd["tec_elegida"] == "FTTH" else "EMTA"
        equipos_prestamo_html = ""
        if tiene_telf:
            equipos_prestamo_html += "<div>• 1 equipo telefónico con pantalla</div>"
        if tiene_net:
            equipos_prestamo_html += f"<div>• 1 equipo router {tipo_router_html}. Incluye 4 puertos Ethernet y conexión Wifi.</div>"
        if tiene_tv:
            total_decos = decos_inc + cant_decos_adc + (1 if tiene_sb else 0)
            equipos_prestamo_html += f"<div>• {total_decos} Decodificadores que se incluyen en el plan</div>"
        total_mesh_final = mesh_gratis + mesh_pagados
        if total_mesh_final > 0:
            palabra_rep_html = "equipo repetidor" if total_mesh_final == 1 else "equipos repetidores"
            equipos_prestamo_html += f"<div>• {total_mesh_final} {palabra_rep_html} Wifi 360</div>"

        texto_legal_cloud_html = ""
        if lista_cloud:
            texto_legal_cloud_html = """
            <div class="legal">
                Para activar el servicio Cloud es obligatorio brindar la siguiente información: Nombre, número, correo de la persona de contacto y correo empresarial.<br/>
                • Para velocidades desde 600 Mbps, si el cliente tiene Email Empresas y Microsoft 365, debe contar con un dominio propio para cada servicio; de lo contrario, solo podrá elegir uno (son excluyentes).<br/>
                • Para Email Empresas, Microsoft 365 y Tienda Virtual, el cliente debe contar con dominio propio. Si no tiene uno, Claro entregará un dominio .com gratis por 12 meses.<br/>
                <b>Más información sobre Servicios Cloud: https://www.claro.com.pe/negocios/soluciones/cloud/</b>
            </div>
            """

        full_claro_html = ""
        if tiene_net and plan_info_actual["es_full_claro"]:
            fc_op = plan_info_actual["full_claro_opcion"]
            if fc_op == "Sí respondió SÍ y aceptó Full Claro en la venta":
                fc_resp = f"Recibirá un bono de <b>{plan_info_actual['bono_full_claro']} Megabits por segundo</b>, adicional a su plan internet Claro Empresas Digital y un bono de Gigas adicionales a su plan Max en alta velocidad hasta en 10 líneas móviles postpago, beneficios que disfrutará por todo el tiempo que se mantenga siendo Full Claro. Para más información visite nuestra página web: claro.com.pe"
            elif fc_op == "Sí respondió SÍ, pero NO aceptó Full Claro en la venta":
                fc_resp = "Puede solicitar la activación de su beneficio vía WhatsApp al 915020030, llamando al 123 o acercándose a un Centro de Atención y Ventas de CLARO."
            else:
                fc_resp = "No hay problema, si desea saber más de Full Claro ingrese nuestra página web: claro.com.pe"

            full_claro_html = f"""
            <div style="margin-top: 12px; padding: 10px 12px; background-color: #f9f9f9; border-left: 3px solid #DA291C;">
                <div style="font-weight: bold;">Full Claro:</div>
                <div>Una vez se active su servicio fijo y cuente con un plan móvil Postpago Max desde S/. 29.90 al mes, será Full Claro. Podrá acceder a más velocidad en su negocio y en su móvil postpago ¿Le gustaría saber más?</div>
                <div style="font-weight: bold; margin: 4px 0;">POR FAVOR RESPONDA: SI O NO</div>
                <div>{fc_resp}</div>
            </div>
            """

        html_contrato_exacto = f"""
        <!DOCTYPE html>
        <html>
        <head>
        <meta charset="utf-8">
        <style>
            body {{
                margin: 0;
                padding: 12px;
                background-color: transparent;
                font-family: 'Segoe UI', Arial, sans-serif;
                color: #111111;
            }}
            .hoja {{
                background: #ffffff;
                border: 2px solid #0056b3;
                border-radius: 6px;
                padding: 30px 34px;
                line-height: 1.55;
                font-size: 13.5px;
                box-shadow: 0 4px 14px rgba(0,0,0,0.15);
            }}
            .header {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                border-bottom: 2px solid #eaeaea;
                padding-bottom: 12px;
                margin-bottom: 16px;
            }}
            .titulo-centro {{
                text-align: right;
            }}
            .titulo-centro .t1 {{
                font-weight: 800;
                font-size: 14px;
                letter-spacing: 0.5px;
                color: #000;
            }}
            .titulo-centro .t2 {{
                font-weight: bold;
                font-size: 11.5px;
                color: #333;
                margin-top: 2px;
            }}
            .renglon {{
                margin-bottom: 8px;
            }}
            .legal {{
                font-size: 11px;
                color: #444;
                line-height: 1.4;
                text-align: justify;
                margin-top: 10px;
            }}
        </style>
        </head>
        <body>
            <div class="hoja">
                <div class="header">
                    <div>{SVG_CLARO_EMPRESAS}</div>
                    <div class="titulo-centro">
                        <div class="t1">SPEECH LEGAL (CONTRATO DE VOZ)</div>
                        <div class="t2">PLANES FIJOS CLARO EMPRESAS</div>
                    </div>
                </div>

                <p style="margin: 0 0 14px 0; text-align: justify;">
                    Yo <b>{fd['asesor'] or '________________'}</b> Asesor (a) de Claro, voy a grabar su solicitud, hoy {fd['fecha']} a las {fd['hora']}. Por favor indique lo siguiente:
                </p>

                <div class="renglon">{linea_ruc_html}</div>
                <div class="renglon"><b>1) Nombres y apellidos completos:</b> {fd['titular']}</div>
                <div class="renglon"><b>2) Tipo y número de documento de identidad:</b> {doc_completo_texto}</div>
                <div class="renglon"><b>3) Lugar y fecha de nacimiento:</b> {fd['lugar_fecha_nac']}</div>
                <div class="renglon"><b>4) Nombre de sus padres:</b> {fd['padres']}</div>
                <div class="renglon"><b>5) Numero de contacto:</b> {fd['contacto']}</div>
                <div class="renglon"><b>6) Dirección de instalación y facturación:</b> {fd['direccion']}</div>
                <div class="renglon">
                    <b>7) Correo electrónico, ya que por ese medio se enviarán las condiciones de su plan y recibo del servicio:</b><br>
                    <span style="color: #0044cc; text-decoration: underline;">{fd['correo']}</span>
                </div>

                {portabilidad_html}

                <hr style="border: 0; border-top: 1px solid #ddd; margin: 16px 0;">

                <p style="margin: 0 0 10px 0; text-align: justify;">
                    Ud, solicitó el paquete <b>{nombre_plan_mostrar_html} {nom_tec_html}</b> con costo mensual de <b>S/{tarifa_obj['reg']:.2f}</b> (incluido I.G.V). La contratación y activación del paquete está sujeta a la verificación de facilidades técnicas en el domicilio indicado. Para lo cual, CLARO se contactará con Ud. al número brindado para coordinar la fecha de la visita de instalación.
                </p>

                {inst_html}

                <div style="font-weight: bold; margin-bottom: 4px;">El paquete incluye:</div>
                {'<div>• Internet fijo con velocidad de <b>' + str(fd['internet_val']) + ' Mbps</b>. CLARO garantiza el 70% de la velocidad contratada.</div>' if tiene_net else ''}
                {('<div style="margin-top: 4px;">• Servicios Cloud: Recibirá ' + str(len(lista_cloud)) + ' herramientas digitales (servicios cloud), las cuales son:</div>' + cloud_items_html + '<div style="font-size: 12px; color: #555; margin-top: 2px;">Se comunicaran con usted para efectuar la activación del beneficio si lo requiere.</div>') if lista_cloud else ''}
                
                {telf_html}
                {tv_canales_html}
                {wifi_inc_html}
                {bono_html}
                {promo_html}
                <div style="margin-top: 6px; font-size: 12px; color: #555;">Perderá la promoción si solicita la baja de uno o más de los servicios contratados, realice un cambio a un plan inferior, cambio de titularidad o cambio de número.</div>

                {adicionales_html}

                <div style="font-weight: bold; margin-top: 12px; margin-bottom: 4px;">Ud. obtendrá equipos que serán entregados en préstamo y que deberá devolver en su totalidad al término de su contrato:</div>
                {equipos_prestamo_html}
                <div style="font-size: 12px; color: #555;">De no devolverlos, deberá pagar una penalidad.</div>

                {texto_legal_cloud_html}

                <div style="margin-top: 14px; background-color: #ffff00; padding: 6px 10px; display: inline-block; font-weight: bold; color: red;">
                    "PARA COMPLETAR EL REGISTRO DE SU SOLICITUD, POR FAVOR, DIGA: "{fd['indicar']}".
                </div>

                {full_claro_html}

                <div class="legal" style="margin-top: 10px;">
                    Le informo que CLARO, ubicado en Av. Nicolás Arriola N° 480, Santa Catalina, La Victoria, Lima, es el responsable del tratamiento de sus datos, los cuales se registran en el banco de datos de "Clientes" para gestionar la contratación de los servicios solicitados. CLARO podrá compartirlos con proveedores que realizan servicios por encargo, los cuales podrá conocer en la Política de Privacidad publicada en Claro.pe. Los datos brindados son necesarios para atender su solicitud, de lo contrario no podría ser atendida. Podrá ejercer sus derechos de Acceso, Rectificación, Cancelación y Oposición al correo electrónico proteccióndedatos@claro.com.pe.
                </div>

                <div style="margin-top: 12px; font-weight: bold;">
                    Su código de solicitud es su número de documento de identidad
                </div>
                <div style="margin-top: 4px; font-weight: bold; color: #DA291C; font-size: 14px;">
                    ¡Te damos la bienvenida A LA FAMILIA CLARO!
                </div>
            </div>
        </body>
        </html>
        """
        components.html(html_contrato_exacto, height=750, scrolling=True)

    st.markdown("<br>", unsafe_allow_html=True)

    pdf_bytes = generar_pdf_contratos_completo(datos_actuales, plan_info_actual)
    nombre_archivo = f"Contrato_Voz_{fd['ruc'] if fd['ruc'].strip() else 'Borrador'}.pdf"

    st.download_button(
        label="📥 Descargar Contrato de Voz en PDF (Formato Oficial Completo)",
        data=pdf_bytes,
        file_name=nombre_archivo,
        mime="application/pdf",
        type="primary",
        use_container_width=True
    )
