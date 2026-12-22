"""Actualiza data/live.json con las fuentes del panel.

Lo corre GitHub Actions cada 25 minutos. Cada fuente va en su propio
try/except: si una falla, se conserva el último dato bueno, el resto sigue y
queda anotado en "errores" desde cuándo falla.
Usa la biblioteca estándar de Python, pdftotext (poppler-utils) y pypdf.
"""
import datetime as dt
import html
import json
import os
import re
import ssl
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

import boletin
import ordenes

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = os.path.join(RAIZ, "data", "live.json")
BASE = os.path.join(RAIZ, "data", "base.json")
AR = dt.timezone(dt.timedelta(hours=-3))
HOY = dt.datetime.now(AR)
UA = "Mozilla/5.0"  # un UA de navegador completo dispara el desafío anti-bots del Senado
HCD = "https://hcdcorrientes.gov.ar"


_CTX = ssl.create_default_context()
# La cadena tiene que terminar en una raíz del sistema: los intermedios que se suman abajo
# ayudan a armarla, pero no alcanzan por sí solos.
_CTX.verify_flags &= ~getattr(ssl, "VERIFY_X509_PARTIAL_CHAIN", 0)
_COMPLETADOS = set()


def _completar_cadena(host):
    """Algunos sitios oficiales no envían el certificado intermedio. Se lo baja de la
    dirección que indica el propio certificado (AIA) y se suma al contexto: la
    verificación sigue siendo completa."""
    _COMPLETADOS.add(host)
    cert = ssl.get_server_certificate((host, 443))
    for _ in range(3):  # a veces falta más de un eslabón
        texto_cert = subprocess.run(["openssl", "x509", "-noout", "-text"], input=cert,
                                    capture_output=True, text=True).stdout
        m = re.search(r"CA Issuers - URI:(http\S+)", texto_cert)
        if not m:
            return
        der = urllib.request.urlopen(m.group(1), timeout=30).read()
        cert = der.decode() if der.startswith(b"-----BEGIN") else ssl.DER_cert_to_PEM_cert(der)
        try:
            _CTX.load_verify_locations(cadata=cert)
        except ssl.SSLError:  # el último eslabón suele venir en otro formato (.p7c) y ya no hace falta
            return


def get(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "es-AR,es"})
    host = [urllib.parse.urlparse(url).hostname]

    class Sigue(urllib.request.HTTPRedirectHandler):
        """Anota a qué sitio lleva cada redirección: el certificado que falla puede ser el del destino."""

        def redirect_request(self, *a):
            host[0] = urllib.parse.urlparse(a[-1]).hostname
            return super().redirect_request(*a)

    for intento in range(4):  # como mucho: certificado de dos sitios y un reintento por saturación
        try:
            abridor = urllib.request.build_opener(Sigue, urllib.request.HTTPSHandler(context=_CTX))
            with abridor.open(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 502, 503, 504) or intento:
                raise
            time.sleep(6)
        except urllib.error.URLError as e:
            if "CERTIFICATE_VERIFY_FAILED" not in str(e) or host[0] in _COMPLETADOS:
                raise
            _completar_cadena(host[0])
    raise urllib.error.URLError(f"no se pudo leer {url}")


def texto(url):
    b = get(url)
    for enc in ("utf-8", "latin-1"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            pass
    return b.decode("utf-8", "ignore")


def limpio(s):
    s = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", " ", s)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]+")


def sin_emojis(t):
    return re.sub(r"\s{2,}", " ", EMOJI.sub("", t)).strip()


def rss(url, n=12):
    raiz = ET.fromstring(get(url))
    items = []
    for it in raiz.iter("item"):
        t = (it.findtext("title") or "").strip()
        fuente = it.findtext("source") or ""
        if fuente and t.endswith(" - " + fuente):
            t = t[: -len(fuente) - 3]
        items.append({
            "titulo": sin_emojis(html.unescape(t)),
            "link": (it.findtext("link") or "").strip(),
            "fecha": (it.findtext("pubDate") or "").strip(),
            "fuente": fuente.strip(),
        })
        if len(items) >= n:
            break
    return items


def gnews(q, n=12):
    url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
        {"q": q, "hl": "es-419", "gl": "AR", "ceid": "AR:es-419"})
    return rss(url, n)


def pdf_a_texto(url):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "a.pdf")
        with open(p, "wb") as f:
            f.write(get(url, 60))
        return subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True,
                              text=True, timeout=60).stdout


# ---------------------------------------------------------------- fuentes

def con_anterior(nuevo, viejo, campo):
    """Suma "antes", el valor del día hábil anterior, para mostrar cuánto se movió en el día."""
    fin_de_semana = dt.date.fromisoformat(nuevo["fecha"]).weekday() > 4
    if viejo.get("fecha") and (fin_de_semana or nuevo["fecha"] <= viejo["fecha"]):
        nuevo["fecha"], antes = viejo["fecha"], viejo.get("antes")
    else:
        antes = viejo.get(campo) if viejo.get("fecha") else None
    return dict(nuevo, antes=antes) if antes else nuevo


def dolar(previo):
    viejos = {d["casa"]: d for d in previo or []}
    out = []
    for d in json.loads(get("https://dolarapi.com/v1/dolares")):
        if d.get("casa") in ("oficial", "blue", "bolsa", "contadoconliqui", "mayorista"):
            dia = dt.datetime.fromisoformat(d["fechaActualizacion"].replace("Z", "+00:00")).astimezone(AR).date()
            out.append(con_anterior({"casa": d["nombre"], "compra": d.get("compra"), "venta": d.get("venta"),
                                     "fecha": dia.isoformat()}, viejos.get(d["nombre"], {}), "venta"))
    return out


def riesgo_pais(previo):
    d = json.loads(get("https://api.argentinadatos.com/v1/finanzas/indices/riesgo-pais/ultimo"))
    return con_anterior({"valor": d["valor"], "fecha": d["fecha"]}, previo or {}, "valor")


def hcd_ordenes():
    """Último orden del día de la HCD Corrientes, con sus asuntos y los enlaces a los anteriores."""
    def lista(pagina):
        return [(u, r.strip()) for u, r in re.findall(r"href='([^']+\.pdf)'[^>]*class='item-lista'\s*>([^<]+)",
                                                      texto(f"{HCD}/sesiones/{pagina}/"))]
    def fecha(rotulo):  # "09/12/2026 - 2ª - S. Extraord." y "09/12/26 2ª S.E." son la misma sesión
        return re.sub(r"^(\d\d/\d\d/)(?:20)?(\d\d)\b.*", r"\1\2", rotulo)
    informes = {fecha(r): u for u, r in lista("informe-del-orden-del-dia")}
    ods = [{"rotulo": r, "pdf": u, "informe": "" if "Asamblea" in r else informes.get(fecha(r), "")}
           for u, r in lista("orden-del-dia")[:7]]
    return {**ordenes.leer(pdf_a_texto(ods[0]["pdf"])), **ods[0], "anteriores": ods[1:]}


def hcd_noticias():
    return rss(HCD + "/feed/", 8)


def senado_corrientes():
    s = texto("https://senadoctes.gov.ar/ordenes.php")
    ods = re.findall(r'href="(ordenes/\d{4}/(\d\d)-(\d\d)-(\d{4})\.pdf)"[^>]*>\s*(\d+)', s)
    out = []
    for href, d, m, a, n in ods[:3]:
        out.append({"numero": n, "fecha": f"{a}-{m}-{d}",
                    "pdf": "https://senadoctes.gov.ar/" + href})
    return out


def expedientes_leconte(base, previo):
    """Revisa la ficha de cada expediente y marca los que cambiaron."""
    nuevos = []
    try:
        for i in rss(HCD + "/?autor-res=Leconte&post_type=expedientes&feed=rss2", 20):
            n = re.match(r"\d+", i["titulo"])
            if n:
                nuevos.append(n.group(0))
    except Exception as e:  # noqa: BLE001
        print("feed Leconte:", e)
    conocidos = [p["expte"] for p in base["proyectos"] if p["expte"]]
    lista = conocidos + [n for n in nuevos if n not in conocidos]
    estado = {}
    for ex in lista:
        ant = previo.get(ex, {})
        try:
            t = limpio(texto(f"{HCD}/expedientes/{ex}/"))
            asunto = re.search(r"Asunto:\s*(.*?)\s*Autor(?:/es|es)?\s*:", t)  # no cortar en "Autorizaciones"
            comision = re.search(r"Comisi[oó]n:\s*(.*?)\s*Expediente completo", t)
            tipo = re.search(r"Tipo de Proyecto:\s*(\w+)", t)
            reg = {
                "asunto": asunto.group(1) if asunto else "",
                "comision": comision.group(1).rstrip(".") if comision else "",
                "tipo": tipo.group(1) if tipo else "",
            }
        except Exception as e:  # noqa: BLE001
            print("expediente", ex, e)
            if ant:
                estado[ex] = ant
            continue
        reg["nuevo"] = ex not in conocidos
        reg["visto"] = ant.get("visto", HOY.date().isoformat())
        # un asunto que antes salía cortado y ahora sale completo no es un cambio
        asunto_cambio = ant.get("asunto") != reg["asunto"] and not reg["asunto"].startswith(ant.get("asunto") or "\0")
        if ant and (asunto_cambio or ant.get("comision") != reg["comision"]):
            reg["cambio"] = HOY.date().isoformat()
            reg["antes"] = ant.get("asunto", "")
        else:
            reg["cambio"] = ant.get("cambio", "")
            reg["antes"] = ant.get("antes", "")
        estado[ex] = reg
    return estado


def noticias_corrientes():
    vistos, out = set(), []
    for q in ["Corrientes provincia when:1d", "Corrientes Valdés OR Legislatura OR diputados when:2d"]:
        for i in gnews(q, 15):
            clave = i["titulo"].lower()[:60]
            if clave not in vistos:
                vistos.add(clave)
                out.append(i)
    return out[:20]


def noticias_nacionales():
    """Titulares nacionales: portada de Google Noticias Argentina (sección Nacional)."""
    url = "https://news.google.com/rss/headlines/section/topic/NATION?hl=es-419&gl=AR&ceid=AR:es-419"
    vistos, out = set(), []
    for i in rss(url, 30):
        clave = i["titulo"].lower()[:60]
        if clave not in vistos:
            vistos.add(clave)
            out.append(i)
    return out[:16]


def medios_afines():
    """La Derecha Diario (solo política y economía)."""
    ldd = [dict(i, fuente="La Derecha Diario") for i in rss("https://derechadiario.com.ar/rss", 60)
           if re.search(r"derechadiario\.com\.ar/(politica|economia)/", i["link"])][:8]
    return {"derecha_diario": ldd}


def finanzas_argy():
    """Últimos mensajes del canal público de Telegram de Finanzas Argy (t.me/s/ se lee sin cuenta)."""
    s = texto("https://t.me/s/FinanzasArgy")
    out = []
    for b in s.split('<div class="tgme_widget_message_wrap')[1:]:
        num = re.search(r'data-post="[^"/]+/(\d+)"', b)
        cuando = re.search(r'<time datetime="([^"]+)"', b)
        cuerpo = re.search(r'<div class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', b, re.S)
        if not (num and cuando and cuerpo):
            continue  # fotos o videos sin texto
        t = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", "\n", cuerpo.group(1))))
        renglones = [re.sub(r"\s+([:.,;%])", r"\1", sin_emojis(x)).strip(" -|") for x in t.split("\n")]
        renglones = [r for r in renglones if r]
        if not renglones:
            continue
        # Si el primer renglón es un rótulo corto ("Jornada financiera"), se le suman los que siguen.
        titulo = renglones[0]
        if len(titulo) < 40:
            for r in renglones[1:]:
                if len(titulo) + len(r) > 230:
                    break
                titulo += (": " if titulo == renglones[0] and not titulo.endswith((":", ".")) else " · ") + r
        if len(titulo) > 280:
            titulo = titulo[:277].rsplit(" ", 1)[0] + "…"
        out.append({"titulo": titulo, "fecha": cuando.group(1), "fuente": "Finanzas Argy",
                    "link": f"https://t.me/FinanzasArgy/{num.group(1)}"})
    if not out:
        raise ValueError("el canal no trajo mensajes con texto")
    return sorted(out, key=lambda i: i["fecha"], reverse=True)[:12]


# ---------------------------------------------------------------- main

def main():
    try:
        previo = json.load(open(LIVE, encoding="utf-8"))
    except Exception:  # noqa: BLE001
        previo = {}
    base = json.load(open(BASE, encoding="utf-8"))
    live = dict(previo)
    live.pop("mercado", None)  # el resumen del canal que lo traía dejó de publicarse (22/12)
    errores = {}

    def correr(clave, fn):
        try:
            live[clave] = fn()
        except Exception as e:  # noqa: BLE001
            print(f"[{clave}] falló: {e}")
            antes = previo.get("errores", {}).get(clave)
            desde = antes["desde"] if isinstance(antes, dict) else HOY.isoformat(timespec="minutes")
            errores[clave] = {"desde": desde, "detalle": str(e)[:200]}

    correr("dolar", lambda: dolar(previo.get("dolar")))
    correr("riesgo_pais", lambda: riesgo_pais(previo.get("riesgo_pais")))
    correr("bo_corrientes", lambda: boletin.leer(get, previo.get("bo_corrientes")))
    correr("hcd_od", hcd_ordenes)
    correr("hcd_noticias", hcd_noticias)
    correr("senado_corrientes", senado_corrientes)
    correr("noticias", noticias_corrientes)
    correr("nacionales", noticias_nacionales)
    correr("medios", medios_afines)
    correr("finanzas_argy", finanzas_argy)
    correr("expedientes", lambda: expedientes_leconte(base, previo.get("expedientes", {})))

    live["errores"] = errores
    sin_hora = {k: v for k, v in live.items() if k != "actualizado"}
    previo_sin_hora = {k: v for k, v in previo.items() if k != "actualizado"}
    live["actualizado"] = HOY.isoformat(timespec="minutes")
    if sin_hora == previo_sin_hora:
        print("Sin cambios.")
        return
    with open(LIVE, "w", encoding="utf-8") as f:
        json.dump(live, f, ensure_ascii=False, indent=1)
    print("live.json actualizado.")


if __name__ == "__main__":
    main()
