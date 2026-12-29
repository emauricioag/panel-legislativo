"""Ficha de un expediente en hcdcorrientes.gov.ar: pasa el texto de la página a sus campos.

La usan actualizar.py (expedientes de Leconte) y diputados.py (proyectos de cada diputado).
Las fichas no traen siempre los mismos campos: las de varios autores no tienen "Bloque", las
del Senado o del Ejecutivo suman "Origen" y "Media Sanción", y algunas no tienen autor. Por eso
cada campo termina donde empieza el rótulo que sigue, sea cual sea.
"""
import re

# En el orden en que aparecen. Cada rótulo se busca después del anterior y con sus dos puntos,
# para no cortar en palabras del asunto ("Autorizaciones", "la Comisión de…").
ROTULOS = [("origen", r"Origen"), ("expte_hs", r"N° expediente H\.S"), ("tipo", r"Tipo de Proyecto"), ("asunto", r"Asunto"),
           ("autores", r"Autor(?:/es|es)?"), ("bloque", r"Bloque"), ("partido", r"Partido"), ("media_sancion", r"Media Sanción H\.S"),
           ("ingreso", r"Ingreso H\.C\.D\."), ("comision", r"Comisi[oó]n"), ("fin", r"Expediente completo")]


def leer(t):
    """t es el texto de la página sin etiquetas. Devuelve los campos que haya; los que faltan, vacíos."""
    i = t.find("Datos Generales")
    t = t[i:] if i >= 0 else t
    cortes, pos = [], 0
    for clave, patron in ROTULOS:
        m = re.compile(patron + r"\s*:").search(t, pos)
        if m:
            cortes.append((clave, m.start(), m.end()))
            pos = m.end()
    campos = {clave: "" for clave, _ in ROTULOS if clave != "fin"}
    for (clave, _, desde), (_, hasta, _) in zip(cortes, cortes[1:] + [("", len(t), 0)]):
        if clave != "fin":
            campos[clave] = re.sub(r"\s*-->\s*", " ", t[desde:hasta]).strip()
    campos["tipo"] = campos["tipo"].split(" ")[0]
    return campos
