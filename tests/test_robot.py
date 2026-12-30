"""Pruebas del robot y de los datos. Se corren solas en GitHub con cada cambio (workflow "Pruebas")
y a mano con:  python3 -m unittest discover -s tests

No usan internet: los lectores se prueban con textos guardados en tests/datos/.
"""
import datetime as dt
import glob
import json
import os
import pathlib
import re
import sys
import tempfile
import unittest
import urllib.error

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "scripts"))
import actualizar  # noqa: E402
import avisos  # noqa: E402
import boletin  # noqa: E402
import fichas  # noqa: E402
import ordenes  # noqa: E402

AR = dt.timezone(dt.timedelta(hours=-3))


def dato(nombre):
    return pathlib.Path(RAIZ, "tests", "datos", nombre).read_text(encoding="utf-8")


def data(nombre):
    return json.loads(pathlib.Path(RAIZ, "data", nombre + ".json").read_text(encoding="utf-8"))


class Datos(unittest.TestCase):
    """Los archivos que se editan a mano: si uno queda mal, el panel no abre."""

    def test_todos_los_json_se_pueden_leer(self):
        for f in glob.glob(os.path.join(RAIZ, "data", "*.json")) + [os.path.join(RAIZ, "manifest.webmanifest")]:
            with self.subTest(os.path.basename(f)):
                json.loads(pathlib.Path(f).read_text(encoding="utf-8"))

    def test_base(self):
        b = data("base")
        for clave in ("periodos", "proyectos", "diputados", "partidos", "comisiones", "senadores"):
            self.assertIn(clave, b)
        self.assertEqual(len(b["diputados"]), 30, "la Cámara tiene 30 diputados")
        for p in b["proyectos"]:
            self.assertIn("expte", p)
            self.assertRegex(p["expte"], r"^\d*$", "el expediente va sin punto: 20619")
        for d in b["diputados"]:
            self.assertTrue(d.get("apellido") and d.get("nombre"))
            if d.get("foto"):
                self.assertTrue(os.path.exists(os.path.join(RAIZ, d["foto"])), "falta la foto " + d["foto"])
        for p in b["periodos"]:
            self.assertLessEqual(dt.date.fromisoformat(p["desde"]), dt.date.fromisoformat(p["hasta"]))

    def test_datos_electorales_con_fecha(self):
        for n in ("elecciones", "encuestas", "intendencias"):
            dt.date.fromisoformat(data(n)["actualizado"])

    def test_la_copia_sin_conexion_no_pide_archivos_que_no_existen(self):
        sw = pathlib.Path(RAIZ, "sw.js").read_text(encoding="utf-8")
        for ruta in re.findall(r"'((?:assets|data)/[^']+|index\.html|manifest\.webmanifest)'", sw):
            self.assertTrue(os.path.exists(os.path.join(RAIZ, ruta)), ruta)


class Textos(unittest.TestCase):
    """La copia del PDF de cada proyecto (textos/), que usa el botón de descargar."""

    def test_baja_cada_pdf_una_sola_vez(self):
        pedidos = []

        def bajar(n):
            pedidos.append(n)
            if n == "20002":  # la Cámara todavía no lo publicó
                raise urllib.error.HTTPError("", 404, "Not Found", {}, None)
            return b"<html>no es un PDF</html>" if n == "20003" else b"%PDF-1.4 texto"

        with tempfile.TemporaryDirectory() as d:
            lista = ["20001", "20002", "20003", "20004", "", "../20005"]
            self.assertEqual(actualizar.textos_proyectos(lista, d, bajar, 0), ["20001", "20004"])
            self.assertEqual(pedidos, ["20001", "20002", "20003", "20004"])
            self.assertEqual(sorted(os.listdir(d)), ["20001.pdf", "20004.pdf"])
            actualizar.textos_proyectos(["20001", "20004"], d, bajar, 0)
            self.assertEqual(len(pedidos), 4, "lo que ya está guardado no se vuelve a pedir")

    def test_si_la_camara_no_responde_no_insiste(self):
        pedidos = []

        def bajar(n):
            pedidos.append(n)
            raise TimeoutError("sin respuesta")

        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(actualizar.textos_proyectos(["20001", "20002"], d, bajar, 0), [])
        self.assertEqual(pedidos, ["20001"])

    def test_lo_que_anuncia_live_esta_guardado(self):
        for n in data("live").get("textos", []):
            self.assertTrue(os.path.exists(os.path.join(RAIZ, "textos", n + ".pdf")), f"falta textos/{n}.pdf")

    def test_fecha_de_ingreso(self):
        self.assertEqual(actualizar._iso("18/11/2026"), "2026-11-18")
        self.assertEqual(actualizar._iso("09-12-2026"), "2026-12-09")
        self.assertEqual(actualizar._iso(""), "")


class Fichas(unittest.TestCase):
    def test_varios_autores_sin_bloque(self):
        f = fichas.leer(dato("ficha-19838.txt"))
        self.assertEqual(f["autores"], "Dips. Canteros, Fernández Recalde y Gortari.")
        self.assertEqual((f["tipo"], f["ingreso"], f["comision"]), ("Resolución", "15/04/2026", "Hacienda, Presupuesto e Impuestos."))

    def test_un_autor_con_bloque_y_asunto_con_la_palabra_autorizaciones(self):
        f = fichas.leer(dato("ficha-20619.txt"))
        self.assertEqual(f["autores"], "Dip. Leconte")
        self.assertEqual(f["asunto"], "Ley de Silencio Positivo en las Autorizaciones Administrativas Regladas.")
        self.assertEqual(f["partido"], "La Libertad Avanza")

    def test_sin_autor(self):
        f = fichas.leer(dato("ficha-20527.txt"))
        self.assertEqual(f["autores"], "")
        self.assertTrue(f["asunto"].startswith("De interés la Sexagésima"))
        self.assertIn("Aprobación: 14/10/2026", f["comision"])

    def test_del_senado_y_del_ejecutivo(self):
        f = fichas.leer(dato("ficha-20375.txt"))
        self.assertEqual((f["origen"], f["autores"], f["ingreso"]), ("Honorable Senado", "Varios señores Senadores", "16/09/2026"))
        f = fichas.leer(dato("ficha-20683.txt"))
        self.assertEqual((f["origen"], f["autores"], f["tipo"]), ("Poder Ejecutivo", "Poder Ejecutivo", "Ley"))
        self.assertIn("Ley: 6771", f["comision"])


class Ordenes(unittest.TestCase):
    def test_ordinaria(self):
        r = ordenes.leer(dato("od-261118-ordinaria.txt"))
        self.assertEqual((r["sesion"], r["fecha"], r["hora"]), ("19ª Sesión Ordinaria", "2026-11-18", "11"))
        self.assertEqual(len(r["asuntos"]), 81)
        self.assertEqual(sum(a["votar"] for a in r["asuntos"]), 2)
        self.assertIn("20619", [a["expte"] for a in r["asuntos"] if a["leconte"]])

    def test_extraordinarias(self):
        r = ordenes.leer(dato("od-261201-extraordinaria.txt"))
        self.assertEqual((r["sesion"], r["fecha"], r["hora"], len(r["asuntos"])), ("1ª Sesión Extraordinaria", "2026-12-01", "12:30", 6))
        r = ordenes.leer(dato("od-261209-extraordinaria.txt"))
        self.assertEqual((r["fecha"], len(r["asuntos"])), ("2026-12-09", 3))
        self.assertTrue(all(a["votar"] and a.get("despacho") for a in r["asuntos"]))
        self.assertIn("20683", [a["expte"] for a in r["asuntos"]])


class Boletin(unittest.TestCase):
    def test_verbo_y_mayusculas(self):
        self.assertEqual(boletin.prolijo("DESÍGNASE al Dr. JUAN PÉREZ, D.N.I. N° 12.345.678, en el cargo de Director. Artículo 2°"),
                         "Designa al Dr. Juan Pérez, en el cargo de Director")

    def test_preposiciones_y_meses_en_minuscula(self):
        self.assertEqual(boletin.prolijo("APRUÉBASE el Convenio entre la DELEGACIÓN ARGENTINA ANTE LA COMISIÓN TÉCNICA MIXTA DE SALTO GRANDE y la PROVINCIA DE CORRIENTES"),
                         "Aprueba el Convenio entre la Delegación Argentina ante la Comisión Técnica Mixta de Salto Grande y la Provincia de Corrientes")
        self.assertEqual(boletin.prolijo("CRÉASE el PROGRAMA DE ASISTENCIA, DESDE EL 1 DE ENERO HASTA EL 31 DE DICIEMBRE"),
                         "Crea el Programa de Asistencia, desde el 1 de enero hasta el 31 de diciembre")
        # un artículo que abre el nombre conserva su mayúscula
        self.assertEqual(boletin.prolijo("ACÉPTASE la renuncia del intendente de LA CRUZ, a propuesta de LA LIBERTAD AVANZA"),
                         "Acepta la renuncia del intendente de La Cruz, a propuesta de La Libertad Avanza")

    def test_norma_con_su_articulo_primero(self):
        pagina = "\n".join(["Decreto N° 1795", "Corrientes, 10 de diciembre de 2026", "VISTO: el expediente; y CONSIDERANDO: que corresponde.",
                            "EL GOBERNADOR DE LA PROVINCIA DECRETA:", "ARTÍCULO 1°: APRUÉBASE el convenio marco de cooperación con la Universidad.",
                            "ARTÍCULO 2°: Comuníquese."])
        a = boletin.actos([pagina])
        self.assertEqual(len(a), 1)
        self.assertEqual((a[0]["norma"], a[0]["fecha"]), ("Decreto 1795", "2026-12-10"))
        self.assertTrue(a[0]["que"].startswith("Aprueba el convenio marco"))

    def test_nombre_de_archivos(self):
        self.assertEqual(boletin._nombre("Boletín Oficial 21-12-2026.pdf"), "Edición completa")
        self.assertEqual(boletin._nombre("Anexo BO 21-12-2026 - ACOBE.pdf"), "Anexo: ACOBE")


class Cotizaciones(unittest.TestCase):
    def test_guarda_el_valor_del_dia_anterior(self):
        viejo = {"valor": 780, "fecha": "2026-12-22"}
        self.assertEqual(actualizar.con_anterior({"valor": 791, "fecha": "2026-12-23"}, viejo, "valor")["antes"], 780)
        mismo_dia = actualizar.con_anterior({"valor": 795, "fecha": "2026-12-23"}, {"valor": 791, "fecha": "2026-12-23", "antes": 780}, "valor")
        self.assertEqual(mismo_dia["antes"], 780)

    def test_riesgo_pais_usa_la_fuente_con_el_dato_mas_nuevo(self):
        hoy = actualizar.HOY.date()
        vieja = lambda: {"valor": 791, "fecha": (hoy - dt.timedelta(days=4)).isoformat()}  # noqa: E731
        nueva = lambda: {"valor": 803, "fecha": hoy.isoformat(), "antes": 794}  # noqa: E731

        def caida():
            raise OSError("sin respuesta")
        self.assertEqual(actualizar.riesgo_pais({}, (vieja, nueva)), {"valor": 803, "fecha": hoy.isoformat(), "antes": 794})
        self.assertEqual(actualizar.riesgo_pais({}, (caida, nueva))["valor"], 803)
        with self.assertRaises(ValueError):
            actualizar.riesgo_pais({}, (caida, caida))

    def test_riesgo_pais_de_ambito(self):
        original = actualizar.get
        actualizar.get = lambda url: b'{"ultimo":"803","fecha":"29-12-2026","variacion":"1,13%","class-variacion":"up-red"}'
        try:
            self.assertEqual(actualizar._riesgo_ambito(), {"valor": 803, "fecha": "2026-12-29", "antes": 794})
        finally:
            actualizar.get = original

    def test_dato_viejo(self):
        hoy = actualizar.HOY.date()
        self.assertEqual(actualizar.al_dia("x", hoy.isoformat()), "x")
        with self.assertRaises(actualizar.DatoViejo) as e:
            actualizar.al_dia("x", (hoy - dt.timedelta(days=9)).isoformat())
        self.assertEqual(e.exception.dato, "x")
        self.assertTrue(str(e.exception).startswith("la fuente responde"), "la página y avisos.py reconocen el dato viejo por este comienzo")


class Avisos(unittest.TestCase):
    AHORA = dt.datetime(2026, 12, 30, 12, 0, tzinfo=AR)

    def test_solo_avisa_lo_que_dura_mas_de_un_dia(self):
        live = {"errores": {"noticias": {"desde": "2026-12-30T09:00-03:00", "detalle": "HTTP Error 429"},
                            "bo_corrientes": {"desde": "2026-12-27T09:00-03:00", "detalle": "timed out"},
                            "riesgo_pais": {"desde": "2026-12-25T23:59-03:00", "detalle": "la fuente responde, pero su último dato es del 25/12"}}}
        p = avisos.problemas(live, self.AHORA)
        self.assertEqual(sorted(p), ["fuente:bo_corrientes", "fuente:riesgo_pais"])
        self.assertEqual(p["fuente:bo_corrientes"][0], "Boletín Oficial: sin respuesta desde el 27/12")
        self.assertEqual(p["fuente:riesgo_pais"][0], "Riesgo país: sin datos nuevos desde el 25/12")

    def test_scripts(self):
        p = avisos.problemas({}, self.AHORA, ["diputados", ""])
        self.assertEqual(list(p), ["script:diputados"])

    def test_los_nombres_de_las_fuentes_son_los_del_robot(self):
        fuente = pathlib.Path(RAIZ, "scripts", "actualizar.py").read_text(encoding="utf-8")
        self.assertEqual(sorted(avisos.NOMBRES), sorted(re.findall(r'correr\("(\w+)"', fuente)))


if __name__ == "__main__":
    unittest.main()
