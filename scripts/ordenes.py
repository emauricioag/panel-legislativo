"""Orden del día de la Cámara de Diputados: pasa el texto del PDF a una lista de asuntos.

Lo usa actualizar.py. Hay dos formatos y un mismo PDF puede mezclarlos:
- Ordinarias: "d.62." bajo "d) PROYECTOS PRESENTADOS…:" y, al final, bajo ORDEN DEL DÍA,
  los expedientes que se votan, numerados "01.".
- Extraordinarias: "01." bajo títulos en mayúsculas ("PREFERENCIA - LEYES", "PODER EJECUTIVO:").
"""
import re

MESES = {m: n for n, m in enumerate(
    "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(), 1)}

# Títulos sin letra que abren una sección. Otras mayúsculas ("SANCIÓN FAVORABLE") son parte de un asunto.
TITULO = re.compile(r"^(?:PREFERENCIAS?\b.*|EXPEDIENTES?\b.*|TEMAS?\s+A\s+TRATAR|PODER EJECUTIVO|PROYECTOS?\b.*"
                    r"|COMUNICACI(?:ÓN|ONES)\s.*|HOMENAJES?.*|MOCI(?:ÓN|ONES).*|SOBRE TABLAS.*|ASUNTOS? .*)$")
TIPOS = {"LEYES": "Ley", "LEY": "Ley", "RESOLUCIONES": "Resolución", "RESOLUCIÓN": "Resolución",
         "DECLARACIONES": "Declaración", "DECLARACIÓN": "Declaración", "COMUNICACIONES": "Comunicación"}
FIRMA = re.compile(r"^\s{30,}(?:(?:Esc|Dra?|Lic|C\.P)\.\s|Pro?secretari|Secretari[oa]\b|H\. Cámara)")
AUTORES = re.compile(r"^(?:Dips?\.|Sdo?r?e?s?a?\.|Senador|Varios señores|Bloques?\s|Poder Ejecutivo\.?$|Superior Tribunal)")
DESPACHO = re.compile(
    r"^Despachos?\s+(?P<n>\d+)[^,]{0,40}? de las? Comisi(?:ón|ones) de (?P<com>.+?) que aconsejan?\s+"
    r"(?P<dic>(?:el pase al )?ARCHIVO|SANCIÓN FAVORABLE(?: (?:SIN|CON) MODIFICACIONES)?|RECHAZO|[A-ZÁÉÍÓÚÑ ]{6,50}?)\s+"
    r"(?:al|del|el)\s+proyecto(?: contenido en el Expte\. [\d.]+: Proyecto)?(?: de)? (?P<tipo>ley|resolución|declaración|comunicación)"
    r"(?P<pe> del Poder Ejecutivo)?(?P<sen>,? venido en revisión del Honorable Senado)?[\s,:]*(?P<tema>.*)$", re.S)


def _seccion(t):
    """'PROYECTOS PRESENTADOS POR LOS SEÑORES DIPUTADOS' a ('Proyectos de diputados', '')."""
    t = re.sub(r"\s+", " ", t).strip(" :").upper()
    for busca, corto in (("PROYECTOS PRESENTADOS POR", "Proyectos de diputados"), ("VENIDOS? EN REVISI", "Venidos del Senado"),
                         ("CON DESPACHO DE COMISI", "Con despacho de comisión"), ("PREFERENCIA", "Con preferencia"),
                         (r"A TRATAR$", "A tratar")):
        if re.search(busca, t):
            return corto, TIPOS.get(t.split(" ")[-1], "")
    return t.capitalize().replace("Poder ejecutivo", "Poder Ejecutivo"), ""


def _asunto(renglones, seccion, tipo, votar):
    cuerpo, autores = [renglones[0]], []
    for r in renglones[1:]:
        (autores if autores or AUTORES.match(r) else cuerpo).append(r)
    txt = re.sub(r"\s+", " ", " ".join(cuerpo)).strip()
    txt = re.sub(r"([A-ZÁÉÍÓÚÑ]{2,})- ([A-ZÁÉÍÓÚÑ]{2,})", r"\1\2", txt)  # palabra cortada al final del renglón
    m = re.match(r"((?:[a-z]\.)?\d+)\.?\s*[-–]?\s*(.*)", txt)
    if not m or not m.group(2):
        return None
    c = m.group(2)
    ex, nota = re.match(r"Expte\.?\s*(\d[\d.]*)", c), re.match(r"Notas?\s([\d.]+)", c)
    c = re.sub(r"^(?:Expte\.?\s*[\d.]+[^:]*:|Notas?\s[\d, y.]+:)\s*", "", c)
    a = {"item": m.group(1), "seccion": seccion, "tipo": tipo, "votar": votar,
         "expte": ex.group(1).replace(".", "") if ex else "", "nota": nota.group(1).replace(".", "") if nota else "",
         "texto": c[:700], "autores": re.sub(r"\s+", " ", " ".join(autores)).strip(" .") + ("." if autores else ""),
         "leconte": any("Leconte" in r for r in renglones)}
    d = DESPACHO.match(c)
    if d and d["tema"]:
        tema = re.sub(r"^(?:que|de la|del|de|sobre|por el que se)\s+", "", d["tema"])
        dictamen = d["dic"].lower().replace("el pase al archivo", "pase al archivo")
        a.update(tipo=d["tipo"].capitalize(), tema=(tema[:1].upper() + tema[1:])[:600],
                 despacho=d["n"], comision=re.sub(r"\s+", " ", d["com"]), dictamen=dictamen)
    return a


def leer(texto):
    """Devuelve {sesion, fecha, hora, asuntos}. Los asuntos que se votan llevan "votar": true."""
    t = texto.replace("\u200b", "").replace("\u00ad", "")
    con_letra = re.search(r"^\s*[a-z]\.\d+\.", t, re.M)
    item = re.compile(r"^[a-z]\.\d{1,3}\.") if con_letra else re.compile(r"^\d{1,3}\.\s*\S")
    asuntos, bloque = [], []
    seccion = tipo = ""
    votar = False

    def cerrar():
        if bloque:
            a = _asunto(bloque, seccion, tipo, votar)
            if a:
                asuntos.append(a)
            bloque.clear()

    for linea in t.splitlines():
        l = re.sub(r"\s+", " ", linea).strip()
        if not l or re.fullmatch(r"\d+", l):
            continue
        if FIRMA.match(linea):
            cerrar()
            continue
        if re.fullmatch(r"ORDEN DEL D[ÍI]A", l):
            cerrar()
            votar, seccion, tipo = True, "A tratar", ""
            item = re.compile(r"^\d{1,3}\.\s*\S")  # lo que se vota va siempre numerado "01."
            continue
        if re.fullmatch(r"ASUNTOS ENTRADOS", l):
            cerrar()
            votar = False
            continue
        ms = re.match(r"^[a-z]\)\s+(.+?)\s*:?$", l)
        titulo = ms.group(1) if ms and ms.group(1).isupper() else l.rstrip(" :") if l.isupper() else ""
        if titulo and (ms or titulo in TIPOS or TITULO.match(titulo)) and "REUNI" not in titulo:
            cerrar()
            if titulo in TIPOS and not ms:
                tipo = TIPOS[titulo]
            else:
                seccion, tipo = _seccion(titulo)
            continue
        if item.match(l):
            cerrar()
            bloque.append(l)
        elif bloque:
            bloque.append(l)
    cerrar()

    salida = {"sesion": "", "fecha": "", "hora": "", "asuntos": asuntos}
    m = re.search(r"(\d+ª\s+SESI[ÓO]N\s+\w+).*?\n\s*(\d{1,2})\s*º?\s+de\s+(\w+)\s+de\s+(\d{4})([^\n]*)", t, re.S)
    if m and m.group(3).lower() in MESES:
        h = re.search(r"Hora\s*(\d{1,2}(?::\d\d)?)", m.group(5), re.I)
        salida.update(sesion=re.sub(r"\s+", " ", m.group(1)).title(), hora=h.group(1) if h else "",
                      fecha=f"{m.group(4)}-{MESES[m.group(3).lower()]:02d}-{int(m.group(2)):02d}")
    return salida
