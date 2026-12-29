"""Avisa cuando el robot tiene un problema que dura: abre un "issue" en GitHub y, si está
configurado, manda un mail. Cuando el problema se arregla, cierra el issue y avisa.

Lo corre el workflow al final de cada corrida. Avisa una sola vez por problema (mientras el
issue siga abierto no repite) y nunca hace fallar la corrida.

- Una fuente que lleva más de un día sin responder, o que responde con datos atrasados.
- Un script del robot que terminó con error (variable FALLARON, separados por espacios).

GitHub le manda el issue por mail al dueño del repositorio. Para que además llegue a otras
direcciones hay que cargar tres secretos del repositorio (ver docs/robot.md): MAIL_USUARIO,
MAIL_CLAVE y MAIL_PARA. Las direcciones no se escriben acá porque el repositorio es público.
"""
import datetime as dt
import json
import os
import smtplib
import urllib.request
from email.message import EmailMessage

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AR = dt.timezone(dt.timedelta(hours=-3))
ETIQUETA = "robot"
PANEL = "https://emauricioag.github.io/panel-legislativo/"
NOMBRES = {
    "hcd_od": "Orden del día de Diputados", "expedientes": "Fichas de los proyectos", "hcd_noticias": "Novedades de la Cámara",
    "senado_corrientes": "Senado de Corrientes", "bo_corrientes": "Boletín Oficial", "noticias": "Noticias de Corrientes",
    "nacionales": "Noticias nacionales", "medios": "La Derecha Diario", "finanzas_argy": "Finanzas Argy", "dolar": "Dólar",
    "riesgo_pais": "Riesgo país",
}
SCRIPTS = {"actualizar": "el lector principal (actualizar.py): el panel no recibe datos nuevos",
           "diputados": "el lector de asistencias y proyectos de los diputados (diputados.py)",
           "economia": "el informe diario de datos económicos (economia.py)"}


def problemas(live, ahora, fallaron=()):
    """{clave: (título, explicación)} de lo que hay que avisar ahora."""
    out = {}
    for k, e in (live.get("errores") or {}).items():
        desde = dt.datetime.fromisoformat(e["desde"])
        if (ahora - desde).total_seconds() <= 86400:
            continue  # los cortes de menos de un día se arreglan solos
        nombre, dia = NOMBRES.get(k, k), f"{desde.day}/{desde.month}"
        viejo = e.get("detalle", "").startswith("la fuente responde")
        out["fuente:" + k] = (f"{nombre}: {'sin datos nuevos' if viejo else 'sin respuesta'} desde el {dia}",
                              f"El robot del panel no consigue datos nuevos de **{nombre}** desde el {dia}. "
                              f"El panel sigue mostrando lo último que se pudo leer.\n\nMotivo: `{e.get('detalle', '')}`\n\n"
                              "Si dura varios días, lo más probable es que el sitio haya cambiado y haya que ajustar el robot "
                              "(ver docs/robot.md, \"Fuentes con mañas\").")
    for s in fallaron:
        if s in SCRIPTS:
            out["script:" + s] = (f"Falló {s}.py", f"Terminó con error {SCRIPTS[s]}. El detalle está en la pestaña Actions del "
                                  "repositorio, en la última corrida de \"Actualizar datos del panel\".")
    return out


def api(metodo, ruta, datos=None):
    req = urllib.request.Request(f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/{ruta}", method=metodo,
                                 data=json.dumps(datos).encode() if datos is not None else None,
                                 headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"], "Accept": "application/vnd.github+json",
                                          "User-Agent": "panel-bot"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read() or b"null")


def mail(asunto, cuerpo):
    usuario, clave, para = (os.environ.get(k, "").strip() for k in ("MAIL_USUARIO", "MAIL_CLAVE", "MAIL_PARA"))
    if not (usuario and clave and para):
        return
    m = EmailMessage()
    m["Subject"], m["From"], m["To"] = "Panel legislativo: " + asunto, usuario, ", ".join(para.replace(";", ",").split(","))
    m.set_content(cuerpo.replace("**", "").replace("`", "") + f"\n\nPanel: {PANEL}\nMensaje automático del robot del panel. No gasta tokens.")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as s:
        s.login(usuario, clave.replace(" ", ""))
        s.send_message(m)


def main():
    live = json.load(open(os.path.join(RAIZ, "data", "live.json"), encoding="utf-8"))
    hay = problemas(live, dt.datetime.now(AR), os.environ.get("FALLARON", "").split())
    abiertos = {}
    for i in api("GET", f"issues?state=open&labels={ETIQUETA}&per_page=100"):
        marca = i["body"].split("<!-- clave: ")[-1].split(" -->")[0] if "<!-- clave: " in (i.get("body") or "") else ""
        abiertos[marca] = i
    for clave, (titulo, texto) in hay.items():
        if clave in abiertos:
            continue
        api("POST", "issues", {"title": titulo, "body": f"{texto}\n\n<!-- clave: {clave} -->", "labels": [ETIQUETA],
                               "assignees": [os.environ.get("GITHUB_REPOSITORY_OWNER", "")]})
        print("aviso:", titulo)
        try:
            mail(titulo, texto)
        except Exception as e:  # noqa: BLE001
            print("mail:", e)
    for clave, i in abiertos.items():
        if clave and clave not in hay:
            api("POST", f"issues/{i['number']}/comments", {"body": "Se normalizó: el robot volvió a leerlo bien."})
            api("PATCH", f"issues/{i['number']}", {"state": "closed"})
            print("resuelto:", i["title"])
            try:
                mail("se normalizó. " + i["title"], "Ya funciona de nuevo: " + i["title"] + ".")
            except Exception as e:  # noqa: BLE001
                print("mail:", e)


if __name__ == "__main__":
    main()
