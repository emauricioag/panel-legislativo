"""Boletín Oficial de Corrientes: las últimas ediciones, sus PDF y qué normas trae cada una.

Lo usa actualizar.py. El detalle de cada norma es el comienzo de su artículo 1º: no se resume
ni se interpreta, solo se acomodan el verbo ("DESÍGNASE" pasa a "Designa"), las mayúsculas y
las fechas. Si un PDF viene escaneado o cambia de formato, la edición sale igual, sin el detalle.
"""
import html
import io
import re

SITIO = "https://boletin.corrientes.gob.ar"
EDICIONES = 6
MESES = {m: n for n, m in enumerate(
    "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(), 1)}
MESES["setiembre"] = 9

# El encabezado de una norma va solo en su renglón: "Decreto N° 1795". Las que aparecen en medio
# de un párrafo son citas. Las ordenanzas quedan afuera: el texto no dice de qué municipio son.
CABEZA = re.compile(r"^(Ley|Decreto(?: Ley|-Ley)?|Resolución(?: General| Conjunta)?|Disposición|Acordada)"
                    r"\s*(?:N\s*[°ºo.]+\s*[°º]?)?\s*(\d[\d.]*(?:\s*/\s*\d{2,4})?)\s*[.\-]*$", re.I)
OPERATIVA = re.compile(r"\b(?:decretan?|resuelven?|disponen?|acuerdan?)\s*:?\s*(?=.{0,80}?\bart[íi]culo)", re.I)
PRIMERO = re.compile(r"\bart[íi]culo\s*(?:1|primero|único)\s*[°ºo]?[\s°º.:)\-–—]*", re.I)
SEGUNDO = re.compile(r"\bART[ÍI]CULO\s*(?:2(?!\d)|SEGUNDO)|[.;]\s*Art[íi]culo\s*(?:2(?!\d)|segundo)")  # "del artículo 2°" es una cita
FECHA = re.compile(r"(\d{1,2})\s*[°ºo]?\s*de\s+(" + "|".join(MESES) + r")\s+(?:del?\s+)?(2\.?0\d\d)", re.I)
# Documentos y claves de personas: están en el Boletín, pero acá no hacen falta.
DOCUMENTO = re.compile(r"[\s,]*[-–(]?\s*\b(?:D\.?\s?N\.?\s?I|C\.?U\.?I\.?[TL]|L\.?\s?E|M\.?\s?P)\b\.?\s*"
                       r"(?:N\s*[°ºro.]*)?\s*\d[\d.\-]*\)?", re.I)
# Lo que sigue al objeto de la norma: anexos, fundamentos, fojas, detalles de pago.
COLA = re.compile(r"\s*(?:,?\s*\b(?:la|el|los|las) (?:que|cual|cuales),?"
                  r"(?: como anexo| forman?\b| se\b| será|\s*$| quedan? redactad)"
                  r"|,\s*(?:conforme|de conformidad|de acuerdo|por los argumentos|por las razones|en virtud"
                  r"|cuyos?|cuyas?|que como anexo)\b|\s+obrantes?\b|;|:\s*\*).*$", re.I)
ABREVIATURAS = "dr dra sr sra srta ing lic arq prof esc cr cdor cdora cpn art arts inc incs fs nro no núm tel pcia ctes av bs as".split()
CHICAS = set("de del la las el los y e o u para por en a al con sin ante bajo contra desde entre hacia hasta según sobre tras".split())
ARTICULOS = set("la las el los".split())  # al empezar un nombre pueden ser parte de él: "La Cruz", "El Sombrero"


def _junta(linea):
    """'A R T Í C U LO  1 ° :' a 'ARTÍCULO 1° :': así salen los renglones muy espaciados."""
    partes = linea.split()
    if len(partes) > 8 and sum(len(p) == 1 for p in partes) > len(partes) * 0.6:
        linea = re.sub(r"(?<=\S) (?=\S)", "", linea.replace("\xa0", " "))
    return re.sub(r"\s+", " ", linea).strip()


def _sin_marco(pagina):
    """Saca el número de página, el de edición y, en la segunda, la lista de ministros."""
    pagina = re.sub(r"(?s)\n?\s*PAG\.\s*N[º°]\s*2\s*\n(?=.*Ministr).*$", "\n", pagina)
    pagina = re.sub(r"(?m)^\s*PAG\.\s*N[º°]\s*\d+\s*$", "", pagina)
    return re.sub(r"(?m)^\s*N[º°]\s*[\d.]+\s+CORRIENTES,\s*\d+\s+DE\s+\w+\s+DE\s+\d{4}\s*$", "", pagina)


def _titulo(m):
    """'HORACIO DAVID ORTEGA' a 'Horacio David Ortega'. Una palabra suelta queda en minúscula.

    Las preposiciones y los meses van en minúscula ("ANTE LA COMISIÓN" a "ante la Comisión", "1 DE ENERO"
    a "1 de enero"). Un artículo que abre el tramo en mayúsculas conserva la suya: puede ser parte del nombre.
    """
    palabras = m.group(0).split(" ")
    if len(palabras) == 1:
        p = palabras[0]
        return p.lower() if len(p) > 4 and p.isalpha() else p
    sigue = bool(re.search(r"[\da-záéíóúñ] $", m.string[:m.start()]))  # el tramo continúa una frase: "del 1 DE ENERO"

    def chica(i, p):
        p = p.lower().strip(",")
        return p in MESES or p in CHICAS and (i > 0 or sigue and p not in ARTICULOS)
    return " ".join(p.lower() if chica(i, p) else
                    (p if "." in p or len(p.strip(",")) < 3 and p.lower() not in CHICAS else p.capitalize())
                    for i, p in enumerate(palabras))


def _verbo(m):
    """'DESÍGNANSE' a 'Designa'. 'AMPLÍASE' conserva la tilde del hiato: 'Amplía'."""
    v = m.group(1).lower()
    for con, sin in zip("áéíóú", "aeiou"):
        v = re.sub(con + ("(?![ae]$)" if con in "íú" else ""), sin, v)
    return v.capitalize() + " "


def prolijo(t, sin_cola=True):
    """Deja legible el objeto de una norma sin cambiar lo que dice."""
    t = DOCUMENTO.sub("", t)
    t = re.sub(r"PESOS [A-ZÁÉÍÓÚÑ ]+\(\s*\$\s*([\d.]+)(?:,00)?((?:,\d+)?)\s*\)", r"$ \1\2", t)
    t = re.sub(r"\b[A-ZÁÉÍÓÚÑ]+(?: [A-ZÁÉÍÓÚÑ]+)* POR CIENTO \(\s*(\d+(?:,\d+)?)\s*%\s*\)", r"\1 %", t)
    t = re.sub(r"^[\s,.:;)\-–—°º]+", "", t)
    t = re.sub(r"^(?!t[ée]nga|clase|frase)([a-záéíóúñ]{3,}[aeé])n?se\b,?\s*", _verbo, t, flags=re.I)
    t = re.sub(r"\bde fecha 0?(\d{1,2}) de (" + "|".join(MESES) + r") (?:de|del) (\d{4})",
               lambda m: f"del {m.group(1)}/{MESES[m.group(2).lower()]}/{m.group(3)}", t, flags=re.I)
    t = re.sub(r"\bdel? 0(\d) de (?=[a-z]+ )", lambda m: m.group(0).replace("0", "", 1), t)
    t = re.sub(r"\bde 2\.0(\d\d)\b", r"de 20\1", t)
    t = re.sub(r"(?<![.\w])[A-ZÁÉÍÓÚÑ]{2,}(?:,? (?:[A-ZÁÉÍÓÚÑ]{1,}\b(?!\.)))*(?![.\w])", _titulo, t)
    t = re.sub(r"\s+([,.;:)])", r"\1", re.sub(r"\s+", " ", t)).strip()
    t = re.sub(r"([,;])(?=[A-Za-zÁÉÍÓÚÑáéíóúñ\"“])", r"\1 ", t)
    if sin_cola:
        t = COLA.sub("", t)
    # corta en el primer punto que cierra una oración (no en "Dr." ni en "N.")
    for m in re.finditer(r"\.\s+(?=[A-ZÁÉÍÓÚÑ\"“])", t):
        previa = re.search(r"([\wáéíóúñ]+)$", t[:m.start()])
        if previa and (previa.group(1).lower() in ABREVIATURAS or len(previa.group(1)) == 1):
            continue
        t = t[:m.start()]
        break
    t = t.strip(" ,.;:-–")
    if t.count("(") > t.count(")"):
        t = t[:t.rfind("(")].rstrip(" ,")
    return t[:1].upper() + t[1:]


def recorta(t, n):
    """Corta en la última palabra entera y lo avisa con puntos suspensivos."""
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(" ,;:.-–") + "…"


def _fecha(texto):
    m = FECHA.search(texto)
    return f"{m.group(3).replace('.', '')}-{MESES[m.group(2).lower()]:02d}-{int(m.group(1)):02d}" if m else ""


def actos(paginas):
    """Leyes, decretos, resoluciones, disposiciones y acordadas de una edición, en su orden."""
    renglones = [_junta(r) for p in paginas for r in _sin_marco(p).split("\n")]
    cabezas = [(i, m) for i, m in ((i, CABEZA.match(r)) for i, r in enumerate(renglones)) if m]
    lista = {}
    for k, (i, m) in enumerate(cabezas):
        fin = cabezas[k + 1][0] if k + 1 < len(cabezas) else min(len(renglones), i + 250)
        cuerpo = " ".join(r for r in renglones[i + 1:fin] if r)
        op = OPERATIVA.search(cuerpo)
        uno = PRIMERO.search(cuerpo, op.end()) if op else None
        if not uno:
            continue
        que = cuerpo[uno.end():uno.end() + 900]
        dos = SEGUNDO.search(que)
        que = que[:dos.start()] if dos else que
        if re.search(r"\brecurso\b.{0,60}\b(jer[áa]rquico|apelaci[óo]n|revocatoria|reconsideraci[óo]n)", que[:200], re.I):
            que = "Resuelve un recurso administrativo"  # son planteos de particulares: sin nombres
        else:
            que = prolijo(que)
        norma = m.group(1).capitalize() + " " + re.sub(r"[.\s]", "", m.group(2))
        if len(que) > 12:
            lista.setdefault(norma, {"norma": norma, "fecha": _fecha(cuerpo[:220]), "que": recorta(que, 420)})
    return list(lista.values())


def leyes(paginas):
    """Las leyes van en un anexo aparte, con el decreto que las promulga y dice de qué se tratan."""
    t = " ".join(_junta(r) for p in paginas for r in p.split("\n"))
    salida = []
    for m in re.finditer(r"proyecto de Ley N\s*[°º.]*\s*([\d.]+)\s+tiene por objeto,?\s*(.{20,700}?)"
                         r"\.\s*(?:Que\b|Por ello)", t):
        numero = m.group(1).replace(".", "")
        if len(numero) == 4 and not any(s["norma"] == f"Ley {numero}" for s in salida):
            que = prolijo(m.group(2), sin_cola=False)
            que = "Tiene por objeto " + que[:1].lower() + que[1:]  # así lo dice el decreto que la promulga
            salida.append({"norma": f"Ley {numero}", "fecha": "", "que": recorta(que, 420)})
    return salida


def _nombre(archivo):
    """'Anexo BO 21-12-2026 - ACOBE.pdf' a 'Anexo: ACOBE'."""
    n = re.sub(r"\.pdf\s*$", "", archivo, flags=re.I).strip()
    if re.fullmatch(r"(?:bolet[íi]n(?: oficial)?\s*)?\d{1,2}[-./ ]\d{1,2}[-./ ]\d{2,4}(?:\s*v?\d*)?", n, re.I):
        return "Edición completa"
    if re.match(r"sucesorios", n, re.I):
        return "Sucesorios"
    n = re.sub(r"^anexo\s*(?:bo)?\s*\d{1,2}[-./ ]\d{1,2}[-./ ]\d{2,4}\s*-?\s*", "", n, flags=re.I).strip(" -")
    n = re.sub(r"\s*-\s*(?=ley\b)", " y ", n, flags=re.I)
    return "Anexo: " + (n[:1].upper() + n[1:]) if n else "Anexo"


def _paginas(pdf):
    from pypdf import PdfReader  # si falta, la edición sale sin el detalle
    # La ligadura "fi" de la tipografía del Boletín llega como un carácter nulo.
    return [(p.extract_text() or "").replace("\x00", "fi") for p in PdfReader(io.BytesIO(pdf)).pages]


def leer(get, previo=None):
    """get(url) devuelve bytes. previo es lo último publicado: las ediciones ya leídas no se bajan de nuevo."""
    leidas = {e["link"]: e for e in (previo or {}).get("items", []) if "actos" in e}
    indice = get(SITIO + "/boletinoficial").decode("utf-8", "ignore")
    rutas = list(dict.fromkeys(re.findall(r'href="(/\d+/boletin-oficial-[\d-]+)"', indice)))[:EDICIONES]
    if not rutas:
        raise ValueError("sin ediciones en la página")
    items = []
    for ruta in rutas:
        link = SITIO + ruta
        d, m, a = re.search(r"(\d{1,2})-(\d{1,2})-(\d{4})$", ruta).groups()
        ed = {"fecha": f"{a}-{int(m):02d}-{int(d):02d}", "link": link, "archivos": []}
        try:
            pagina = get(link).decode("utf-8", "ignore")
            pares = re.findall(r'archivos-descripcion">([^<]+)</div>.*?href="(/articuloarchivo/[^"]+)"', pagina, re.S)
            archivos = [(_nombre(html.unescape(n)), SITIO + html.unescape(u)) for n, u in pares]
            orden = {"Edición completa": 0, "Sucesorios": 2}
            archivos.sort(key=lambda x: orden.get(x[0], 1) - (0.5 if re.search(r"\bley\b", x[0], re.I) else 0))
            ed["archivos"] = [{"nombre": n, "link": u} for n, u in archivos]
            vieja = leidas.get(link)
            if vieja and len(vieja.get("archivos", [])) == len(archivos):
                ed["numero"], ed["actos"] = vieja.get("numero", ""), vieja["actos"]
            else:
                ed["numero"], ed["actos"] = "", []
                for nombre, url in archivos:
                    es_ley = re.search(r"\bley(es)?\b", nombre, re.I)
                    if nombre != "Edición completa" and not es_ley:
                        continue
                    pags = _paginas(get(url, 90))
                    n = re.search(r"N\s*[°º]\s*(\d\d\.\d{3})", pags[0] if pags else "")
                    ed["numero"] = ed["numero"] or (n.group(1) if n else "")
                    ed["actos"] = (leyes(pags) + ed["actos"]) if es_ley else (ed["actos"] + actos(pags))
        except Exception as e:  # noqa: BLE001  (una edición que falla no tapa a las demás)
            print("boletín", ruta, e)
            if link in leidas:
                ed = leidas[link]
            else:
                ed.pop("actos", None)  # sin "actos" se vuelve a intentar en la próxima corrida
        items.append(ed)
    return {"modo": "directo", "items": items}
