def obtener_servicios_cloud(cantidad, velocidad_mbps="200"):
    if cantidad == 0:
        return []

    try:
        vel_num = int(str(velocidad_mbps).strip())
    except ValueError:
        vel_num = 0

    licencias_antivirus = "2 Licencias Antivirus" if vel_num >= 850 else "1 Licencia Antivirus"
    licencias_m365 = "2 Licencias Business Basic" if vel_num >= 1000 else "1 Licencia Business Basic"

    # Planes 200 Mbps y 300 Mbps (3 herramientas: Drive + Antivirus + Facturador Claro)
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