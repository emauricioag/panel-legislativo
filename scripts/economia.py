"""Arma el informe diario de datos económicos para redes.

Lo corre GitHub Actions junto con actualizar.py. No usa Claude ni gasta cupo.
Fuentes oficiales:
- INDEC, a través de la API de series de tiempo de datos.gob.ar (IPC nacional y
  NEA, EMAE, índice de salarios). Va uno o dos meses atrás del informe del INDEC.
- BCRA, API de estadísticas v4.0 (reservas y dólar mayorista), al día.

Salidas:
- data/economia.json: los indicadores y el último período visto de cada uno.
- informes/economia/AAMMDD Informe Datos económicos B1.md: el informe del día.
- informes/economia/ultimo.md: copia del último informe.

Cada indicador va en su propio try/except: si una fuente falla, se conserva el
dato anterior y el informe lo avisa.
"""
import csv
import datetime as dt
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from actualizar import get  # noqa: E402  (misma descarga, con el arreglo de certificados)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(RAIZ, "data", "economia.json")
CARPETA = os.path.join(RAIZ, "informes", "economia")
AR = dt.timezone(dt.timedelta(hours=-3))
HOY = dt.datetime.now(AR)

SERIES = "https://apis.datos.gob.ar/series/api/series?format=csv&ids={ids}&start_date={desde}"
BCRA = "https://api.bcra.gob.ar/estadisticas/v4.0/monetarias/{var}?desde={desde}&hasta={hasta}&limit=3000"
ID_IPC = "148.3_INIVELNAL_DICI_M_26"
ID_IPC_NEA = "148.3_INIVELNEA_DICI_M_21"
ID_EMAE_DES = "143.3_NO_PR_2004_A_31"
ID_EMAE_ORI = "143.3_NO_PR_2004_A_21"
ID_SALARIOS = "149.1_TL_INDIIOS_OCTU_0_21"
INICIO_GESTION = dt.date(2023, 12, 7)

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
ETIQUETA = {"buena": "🟢 Buena noticia", "mixta": "🟡 Dato mixto", "mala": "🔴 Titular negativo"}
HASHTAGS = "#Corrientes #LaLibertadAvanza #Economía"


# ---------- formato ----------

def num(x, dec=1):
    s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(x, dec=1, signo=False):
    v = x * 100
    s = num(abs(v), dec) + "%"
    if v < 0:
        return "−" + s
    return ("+" + s) if signo else s


def mes(fecha):
    return f"{MESES[fecha.month - 1]} {fecha.year}"


def fecha_corta(f):
    return f.strftime("%d/%m/%Y")


# ---------- fuentes ----------

def series(ids, desde):
    """Devuelve {id: [(fecha, valor), ...]} de la API de series de tiempo."""
    url = SERIES.format(ids=",".join(ids), desde=desde.isoformat())
    texto = get(url).decode("utf-8")
    filas = list(csv.reader(io.StringIO(texto)))
    salida = {i: [] for i in ids}
    for fila in filas[1:]:
        f = dt.date.fromisoformat(fila[0])
        for i, v in zip(ids, fila[1:]):
            if v not in ("", None):
                salida[i].append((f, float(v)))
    return salida


def bcra(var, desde, hasta):
    url = BCRA.format(var=var, desde=desde.isoformat(), hasta=hasta.isoformat())
    js = json.loads(get(url).decode("utf-8"))
    res = js.get("results") or []
    detalle = res[0].get("detalle", []) if res and isinstance(res[0], dict) and "detalle" in res[0] else res
    puntos = sorted((dt.date.fromisoformat(d["fecha"][:10]), float(d["valor"])) for d in detalle)
    return puntos


def valor_al(puntos, fecha):
    """Último valor publicado en o antes de la fecha."""
    previos = [p for p in puntos if p[0] <= fecha]
    return previos[-1] if previos else None


# ---------- indicadores ----------

def var_mensual(serie, k=-1):
    return serie[k][1] / serie[k - 1][1] - 1


def var_interanual(serie, k=-1):
    f = serie[k][0]
    hace = [v for d, v in serie if d == dt.date(f.year - 1, f.month, 1)]
    return serie[k][1] / hace[0] - 1 if hace else None


def var_acumulada(serie, k=-1):
    f = serie[k][0]
    dic = [v for d, v in serie if d == dt.date(f.year - 1, 12, 1)]
    return serie[k][1] / dic[0] - 1 if dic else None


def ind_ipc(s, nea):
    ipc = s[ID_IPC]
    m, m_ant = var_mensual(ipc), var_mensual(ipc, -2)
    f = ipc[-1][0]
    clase = "buena" if m < m_ant - 0.0005 else ("mala" if m > m_ant + 0.0005 else "mixta")
    titular = (f"La inflación de {MESES[f.month - 1]} bajó de {pct(m_ant)} a {pct(m)}." if clase == "buena" else
               f"La inflación de {MESES[f.month - 1]} fue de {pct(m)} (el mes anterior, {pct(m_ant)}).")
    filas = [("Mensual", pct(m)), ("Mes anterior", pct(m_ant)),
             ("Interanual", pct(var_interanual(ipc))), ("Acumulada del año", pct(var_acumulada(ipc)))]
    angulos = []
    if clase == "buena":
        angulos.append(titular)
    menores = [d for d in range(2, 25) if len(ipc) > d + 1 and var_mensual(ipc, -d) <= m]
    if clase == "buena" and menores:
        d = menores[0]
        if d > 3:
            angulos.append(f"Es la inflación mensual más baja desde {mes(ipc[-d][0])}.")
    ig = (f"Sigue bajando la inflación 📉\n\nSegún el INDEC, la inflación de {MESES[f.month - 1]} fue de {pct(m)}, "
          f"por debajo del {pct(m_ant)} del mes anterior. La interanual se ubicó en {pct(var_interanual(ipc))}.\n\n"
          f"El orden de las cuentas sigue dando resultados.\n\n👉 Guardá esta publicación y compartila.\n\n{HASHTAGS} #Inflación")
    x = (f"📉 La inflación de {MESES[f.month - 1]} fue de {pct(m)} (INDEC), por debajo del {pct(m_ant)} del mes anterior. "
         f"#LaLibertadAvanza #Corrientes")
    return dict(clave="ipc", nombre="Inflación nacional (IPC)", periodo=f.isoformat(), periodo_txt=mes(f),
                cifra=pct(m), clase=clase, titular=titular, filas=filas, angulos=angulos, ig=ig, x=x,
                nota="Fuente: INDEC, IPC cobertura nacional (serie " + ID_IPC + ").")


def ind_ipc_nea(s):
    nea, nac = s[ID_IPC_NEA], s[ID_IPC]
    m, m_ant = var_mensual(nea), var_mensual(nea, -2)
    f = nea[-1][0]
    m_nac = None
    if nac and nac[-1][0] == f:
        m_nac = var_mensual(nac)
    debajo = m_nac is not None and m < m_nac - 0.0005
    if debajo or m < m_ant - 0.0005:
        clase = "buena"
    elif m > m_ant + 0.0005 and (m_nac is None or m > m_nac):
        clase = "mala"
    else:
        clase = "mixta"
    if debajo:
        titular = f"La inflación de {MESES[f.month - 1]} en el NEA fue {pct(m)}, por debajo de la nacional ({pct(m_nac)})."
    else:
        titular = f"La inflación de {MESES[f.month - 1]} en el NEA fue {pct(m)} (el mes anterior, {pct(m_ant)})."
    acum_nea, acum_nac = var_acumulada(nea), (var_acumulada(nac) if m_nac is not None else None)
    filas = [("Mensual NEA", pct(m)), ("Mensual nacional", pct(m_nac) if m_nac is not None else "s/d"),
             ("Mes anterior NEA", pct(m_ant)), ("Interanual NEA", pct(var_interanual(nea))),
             ("Acumulada NEA", pct(acum_nea)), ("Acumulada nacional", pct(acum_nac) if acum_nac is not None else "s/d")]
    angulos = [titular] if clase == "buena" else []
    if clase == "buena" and m < m_ant:
        angulos.append(f"En el NEA la inflación bajó de {pct(m_ant)} a {pct(m)}.")
    aviso = None
    if acum_nac is not None and acum_nea > acum_nac:
        aviso = f"Ojo: el acumulado del año en el NEA ({pct(acum_nea)}) está por encima del nacional ({pct(acum_nac)}). No protagonizar."
    comp = f", por debajo del {pct(m_nac)} nacional" if debajo else ""
    ig = (f"Baja la inflación en Corrientes y el NEA 📉\n\nSegún el INDEC, en {MESES[f.month - 1]} los precios en la región "
          f"NEA (Corrientes, Chaco, Misiones y Formosa) subieron {pct(m)}{comp}.\n\n"
          f"El orden macroeconómico llega a la mesa de los correntinos.\n\n👉 Guardá esta publicación y compartila.\n\n{HASHTAGS} #NEA")
    x = f"📉 En {MESES[f.month - 1]} la inflación del NEA fue {pct(m)}{comp} (INDEC). #Corrientes #LaLibertadAvanza"
    return dict(clave="ipc_nea", nombre="Inflación en el NEA (IPC regional)", periodo=f.isoformat(), periodo_txt=mes(f),
                cifra=pct(m), clase=clase, titular=titular, filas=filas, angulos=angulos, ig=ig, x=x, aviso=aviso,
                nota="Fuente: INDEC, IPC región Noreste (serie " + ID_IPC_NEA + ").")


def ind_salarios(s):
    sal, ipc = s[ID_SALARIOS], s[ID_IPC]
    f = sal[-1][0]
    ipc_mes = [i for i, (d, _) in enumerate(ipc) if d == f]
    nom = var_mensual(sal)
    filas = [("Salarios (nominal, mensual)", pct(nom, signo=True))]
    if not ipc_mes:
        raise ValueError("falta el IPC del mes de salarios")
    k = ipc_mes[0] - len(ipc)
    inf = var_mensual(ipc, k)
    real = (1 + nom) / (1 + inf) - 1
    clase = "buena" if real > 0.0005 else ("mala" if real < -0.0005 else "mixta")
    titular = (f"El salario real subió {pct(real)} en {MESES[f.month - 1]}." if clase == "buena" else
               f"El salario real cayó {pct(-real)} en {MESES[f.month - 1]}." if clase == "mala" else
               f"Los salarios empataron con la inflación en {MESES[f.month - 1]}.")
    ia_sal, ia_ipc = var_interanual(sal), var_interanual(ipc, k)
    filas += [("Inflación del mes", pct(inf)), ("Salario real (mensual)", pct(real, signo=True))]
    if ia_sal is not None and ia_ipc is not None:
        filas.append(("Salario real (interanual)", pct((1 + ia_sal) / (1 + ia_ipc) - 1, signo=True)))
    ig = (f"Los salarios le ganan a la inflación 💪\n\nSegún el INDEC, en {MESES[f.month - 1]} los salarios subieron "
          f"{pct(nom)} y la inflación fue de {pct(inf)}: el salario real creció {pct(real)}.\n\n"
          f"👉 Guardá esta publicación y compartila.\n\n{HASHTAGS} #Salarios")
    x = f"💪 En {MESES[f.month - 1]} los salarios subieron {pct(nom)} y la inflación fue {pct(inf)} (INDEC). #LaLibertadAvanza"
    return dict(clave="salarios", nombre="Salario real", periodo=f.isoformat(), periodo_txt=mes(f),
                cifra=pct(real, signo=True), clase=clase, titular=titular, filas=filas,
                angulos=[titular] if clase == "buena" else [], ig=ig, x=x,
                nota="Salario real = índice de salarios del INDEC (serie " + ID_SALARIOS + ") deflactado por el IPC nacional. Cálculo propio con datos del INDEC.")


def ind_emae(s):
    des, ori = s[ID_EMAE_DES], s[ID_EMAE_ORI]
    f = des[-1][0]
    m = var_mensual(des)
    ia = var_interanual(ori) if ori and ori[-1][0] == f else None
    positivos = (m > 0) + (ia is not None and ia > 0)
    clase = "buena" if positivos == 2 else ("mixta" if positivos == 1 else "mala")
    partes = []
    if ia is not None:
        partes.append(f"{'creció' if ia > 0 else 'cayó'} {pct(abs(ia))} interanual")
    partes.append(f"{'creció' if m > 0 else 'cayó'} {pct(abs(m))} frente a {MESES[(f.month - 2) % 12]} (sin estacionalidad)")
    titular = "La actividad económica " + " y ".join(partes) + "."
    filas = [("Mensual, desestacionalizada", pct(m, signo=True))]
    if ia is not None:
        filas.append(("Interanual, serie original", pct(ia, signo=True)))
    ig = (f"La economía crece 📈\n\nSegún el INDEC, en {MESES[f.month - 1]} la actividad económica "
          + " y ".join(partes) + f".\n\n👉 Guardá esta publicación y compartila.\n\n{HASHTAGS} #Actividad")
    x = "📈 " + titular + " (INDEC, EMAE) #LaLibertadAvanza"
    return dict(clave="emae", nombre="Actividad económica (EMAE)", periodo=f.isoformat(), periodo_txt=mes(f),
                cifra=pct(ia if ia is not None else m, signo=True), clase=clase, titular=titular, filas=filas,
                angulos=[titular] if clase == "buena" else [], ig=ig, x=x,
                nota="Fuente: INDEC, EMAE (series " + ID_EMAE_DES + " y " + ID_EMAE_ORI + ").")


def ind_reservas(pts):
    f, v = pts[-1]
    hace30 = valor_al(pts, f - dt.timedelta(days=30))
    fin_ano = valor_al(pts, dt.date(f.year - 1, 12, 31))
    gestion = valor_al(pts, INICIO_GESTION)
    d30 = v - hace30[1] if hace30 else None
    dano = v - fin_ano[1] if fin_ano else None
    dges = v - gestion[1] if gestion else None
    clase = "buena" if (d30 or 0) > 0 else ("mixta" if (dano or 0) > 0 else "mala")

    def mill(x):
        return ("+" if x > 0 else "−") + "US$ " + num(abs(x), 0) + " M"

    titular = (f"Las reservas subieron US$ {num(d30, 0)} M en los últimos 30 días." if clase == "buena" else
               f"Las reservas bajaron US$ {num(-d30, 0)} M en los últimos 30 días.")
    filas = [(f"Reservas brutas al {fecha_corta(f)}", "US$ " + num(v, 0) + " M")]
    if d30 is not None:
        filas.append(("Variación 30 días", mill(d30)))
    if dano is not None:
        filas.append((f"Variación en {f.year}", mill(dano)))
    if dges is not None:
        filas.append(("Variación desde el 07/12/2023", mill(dges)))
    angulos = []
    if d30 and d30 > 0:
        angulos.append(titular)
    if dano and dano > 0:
        angulos.append(f"En {f.year} las reservas aumentaron US$ {num(dano, 0)} M.")
    if dges and dges > 0:
        angulos.append(f"Desde diciembre de 2023 las reservas crecieron US$ {num(dges, 0)} M.")
    ig = (f"Crecen las reservas del país 📈\n\nSegún el BCRA, las reservas internacionales llegaron a US$ {num(v, 0)} M "
          f"al {fecha_corta(f)}." + (f" En lo que va de {f.year} sumaron US$ {num(dano, 0)} M" if dano and dano > 0 else "")
          + (f", y desde diciembre de 2023, US$ {num(dges, 0)} M." if dges and dges > 0 else ".")
          + f"\n\nMás reservas son más respaldo para la moneda.\n\n👉 Guardá esta publicación y compartila.\n\n{HASHTAGS} #Reservas")
    x = (f"📈 Las reservas del BCRA llegaron a US$ {num(v, 0)} M ({fecha_corta(f)})"
         + (f": +US$ {num(dges, 0)} M desde diciembre de 2023" if dges and dges > 0 else "") + ". #LaLibertadAvanza")
    return dict(clave="reservas", nombre="Reservas del BCRA", periodo=f.isoformat(), periodo_txt=fecha_corta(f),
                cifra="US$ " + num(v, 0) + " M", clase=clase, titular=titular, filas=filas, angulos=angulos,
                ig=ig, x=x, diario=True, nota="Fuente: BCRA, API de estadísticas, variable 1 (reservas internacionales).")


def ind_dolar(pts):
    f, v = pts[-1]
    hace30 = valor_al(pts, f - dt.timedelta(days=30))
    d30 = v / hace30[1] - 1 if hace30 else 0
    clase = "buena" if abs(d30) <= 0.02 else "mixta"
    titular = (f"El dólar mayorista se mantuvo estable: {pct(d30, signo=True)} en 30 días." if clase == "buena" else
               f"El dólar mayorista varió {pct(d30, signo=True)} en 30 días.")
    filas = [(f"Dólar mayorista ({fecha_corta(f)})", "$ " + num(v, 2)), ("Variación 30 días", pct(d30, signo=True))]
    ig = (f"Dólar estable 💵\n\nSegún el BCRA, el dólar mayorista cerró en $ {num(v, 2)} el {fecha_corta(f)}, "
          f"con una variación de {pct(d30, signo=True)} en los últimos 30 días.\n\n👉 Guardá esta publicación y compartila.\n\n{HASHTAGS}")
    x = f"💵 Dólar mayorista: $ {num(v, 2)} ({fecha_corta(f)}), {pct(d30, signo=True)} en 30 días (BCRA). #LaLibertadAvanza"
    return dict(clave="dolar", nombre="Dólar mayorista", periodo=f.isoformat(), periodo_txt=fecha_corta(f),
                cifra="$ " + num(v, 2), clase=clase, titular=titular, filas=filas,
                angulos=[titular] if clase == "buena" else [], ig=ig, x=x, diario=True,
                nota="Fuente: BCRA, API de estadísticas, variable 5 (tipo de cambio mayorista, Com. A 3500).")


# ---------- informe ----------

def proximo_habil(d, n):
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def dia_txt(d):
    if d == HOY.date():
        return f"Hoy, {DIAS[d.weekday()]} {d.strftime('%d/%m')}"
    return f"{DIAS[d.weekday()].capitalize()} {d.day} de {MESES[d.month - 1]}"


def armar(inds, previo, errores):
    vistos = previo.get("periodos", {})
    for i in inds:
        i["nuevo"] = vistos.get(i["clave"]) != i["periodo"]
    # Qué publicar: los mensuales nuevos y buenos primero; las reservas, una vez por semana (viernes).
    agenda, n = [], 0
    for i in sorted(inds, key=lambda i: (not i["nuevo"], i.get("diario", False))):
        if i["clase"] != "buena":
            continue
        if i.get("diario"):
            if i["clave"] != "reservas":
                continue
            viernes = HOY.date() + dt.timedelta(days=(4 - HOY.weekday()) % 7)
            agenda.append((viernes, i, "Carrusel «Cuentas en orden»"))
        elif i["nuevo"]:
            agenda.append((proximo_habil(HOY.date(), n) if n else HOY.date(), i, "Destacado"))
            n += 1
    agenda.sort(key=lambda a: a[0])

    L = [f"# Datos económicos · Despacho del Dip. Leconte", "",
         f"{DIAS[HOY.weekday()].capitalize()} {HOY.day} de {MESES[HOY.month - 1]} de {HOY.year} · "
         "Fuentes oficiales: INDEC (vía API de datos.gob.ar) y BCRA. Informe automático: revisá cada dato antes de publicar.", ""]
    if errores:
        L += ["> ⚠️ No respondieron: " + "; ".join(errores) + ". Se muestran los últimos datos guardados.", ""]

    L += ["## Lo nuevo y qué hacer", "", "| Dato | Cifra | Lectura | Qué hacer |", "|---|---|---|---|"]
    nuevos = [i for i in inds if i["nuevo"]] or []
    for i in nuevos:
        en_agenda = [a for a in agenda if a[1] is i]
        hacer = (f"**Publicar** · {en_agenda[0][2]} · {dia_txt(en_agenda[0][0])}" if en_agenda else
                 "Solo como apoyo" if i["clase"] == "mixta" else "No publicar")
        L.append(f"| {i['nombre']} ({i['periodo_txt']}) | **{i['cifra']}** | {ETIQUETA[i['clase']]}: {i['titular']} | {hacer} |")
    if not nuevos:
        L.append("| Sin datos nuevos desde el último informe | | | |")
    L.append("")

    L += ["## Agenda de publicación", ""]
    if agenda:
        L += ["| Día | Qué | Formato |", "|---|---|---|"]
        for k, (d, i, formato) in enumerate(agenda, 1):
            L.append(f"| {dia_txt(d)} | {k}. {i['nombre']} | {formato} |")
    else:
        L.append("Nada para publicar hoy.")
    L.append("")

    if agenda:
        L += ["## Textos para publicar", ""]
        for k, (d, i, formato) in enumerate(agenda, 1):
            L += [f"### {k}. {i['nombre']} · {dia_txt(d)}", "", f"**Por qué:** {i['titular']}"]
            if i["angulos"]:
                L += ["", "**Ángulos (todos verdaderos, del más fuerte al más débil):**"]
                L += [f"{n}. {a}" for n, a in enumerate(i["angulos"], 1)]
            if i.get("aviso"):
                L += ["", "> " + i["aviso"]]
            L += ["", "**Instagram**", ""] + ["> " + r if r else ">" for r in i["ig"].split("\n")]
            L += ["", "**X**", "", "> " + i["x"], "", "_Texto automático: revisalo antes de publicar._", ""]

    L += ["## Todos los indicadores", "", "| Indicador | Período | Cifra | Lectura |", "|---|---|---|---|"]
    for i in inds:
        L.append(f"| {i['nombre']} | {i['periodo_txt']} | {i['cifra']} | {ETIQUETA[i['clase']]}: {i['titular']} |")
    L.append("")

    L += ["## Detalle", ""]
    for i in inds:
        L += [f"### {i['nombre']} · {i['periodo_txt']}", "", "| | |", "|---|---|"]
        L += [f"| {a} | {b} |" for a, b in i["filas"]]
        if i.get("aviso"):
            L += ["", "> " + i["aviso"]]
        L += ["", i["nota"], ""]

    L += ["---", "", "Los datos del INDEC llegan a la API de datos.gob.ar con uno o dos meses de atraso. "
          "Lo más nuevo (por ejemplo, el IPC publicado esta semana) lo suma la revisión semanal.", ""]
    return "\n".join(L)


def main():
    previo = {}
    if os.path.exists(DATOS):
        with open(DATOS, encoding="utf-8") as fh:
            previo = json.load(fh)
    errores, inds = [], []
    desde = dt.date(HOY.year - 3, 1, 1)
    s = {}
    try:
        s = series([ID_IPC, ID_IPC_NEA, ID_EMAE_DES, ID_EMAE_ORI, ID_SALARIOS], desde)
        for i in (s[ID_IPC], s[ID_IPC_NEA], s[ID_EMAE_DES], s[ID_EMAE_ORI], s[ID_SALARIOS]):
            if not i:
                raise ValueError("serie vacía")
    except Exception as e:  # noqa: BLE001
        errores.append(f"API de series de tiempo ({e})")
        s = {}
    fabricas = [("ipc_nea", lambda: ind_ipc_nea(s)), ("ipc", lambda: ind_ipc(s, None)),
                ("salarios", lambda: ind_salarios(s)), ("emae", lambda: ind_emae(s))]
    try:
        res = bcra(1, INICIO_GESTION - dt.timedelta(days=10), HOY.date())
        fabricas.append(("reservas", lambda: ind_reservas(res)))
    except Exception as e:  # noqa: BLE001
        errores.append(f"BCRA, reservas ({e})")
        fabricas.append(("reservas", None))
    try:
        dol = bcra(5, HOY.date() - dt.timedelta(days=60), HOY.date())
        fabricas.append(("dolar", lambda: ind_dolar(dol)))
    except Exception as e:  # noqa: BLE001
        errores.append(f"BCRA, dólar ({e})")
        fabricas.append(("dolar", None))

    anteriores = {i["clave"]: i for i in previo.get("indicadores", [])}
    for clave, fab in fabricas:
        try:
            if fab is None or (not s and clave in ("ipc", "ipc_nea", "salarios", "emae")):
                raise LookupError
            inds.append(fab())
        except LookupError:
            if clave in anteriores:
                inds.append(anteriores[clave])
        except Exception as e:  # noqa: BLE001
            errores.append(f"{clave} ({e})")
            if clave in anteriores:
                inds.append(anteriores[clave])
    if not inds:
        print("Sin datos: no se escribe el informe.")
        return

    # Si nada cambió desde el último informe del día, no se reescribe.
    firma = json.dumps([(i["clave"], i["periodo"], i["cifra"]) for i in inds], ensure_ascii=False)
    nombre = HOY.strftime("%y%m%d") + " Informe Datos económicos B1.md"
    ruta = os.path.join(CARPETA, nombre)
    if previo.get("firma") == firma and previo.get("informe") == nombre and os.path.exists(ruta):
        print("Sin cambios en los datos económicos.")
        return

    # Los "nuevos" se miden contra lo visto en el informe del día anterior, no contra la corrida de hace un rato.
    base = previo if previo.get("informe") != nombre else previo.get("base_del_dia", {})
    texto = armar(inds, base, errores)
    os.makedirs(CARPETA, exist_ok=True)
    for r in (ruta, os.path.join(CARPETA, "ultimo.md")):
        with open(r, "w", encoding="utf-8") as fh:
            fh.write(texto)
    salida = {
        "actualizado": HOY.isoformat(timespec="minutes"),
        "informe": nombre,
        "firma": firma,
        "periodos": {i["clave"]: i["periodo"] for i in inds},
        "base_del_dia": base if previo.get("informe") == nombre else {"periodos": previo.get("periodos", {})},
        "indicadores": inds,
        "errores": errores,
    }
    with open(DATOS, "w", encoding="utf-8") as fh:
        json.dump(salida, fh, ensure_ascii=False, indent=1)
    print("Informe económico:", nombre)


if __name__ == "__main__":
    main()
