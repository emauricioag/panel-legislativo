"""Baja una vez los resultados oficiales de la Dirección Nacional Electoral (resultados.mininterior.gob.ar)
y arma data/resultados.json para la vista "Comparar elecciones" del Mapa electoral.
No corre en el robot: los resultados de 2023 y 2025 no cambian. Uso: python3 scripts/resultados.py
"""
import json, urllib.request, concurrent.futures as cf, time

API = 'https://resultados.mininterior.gob.ar/api/'
# Número de distrito de la DINE -> código de provincia del IGN (el del mapa)
IGN = {1: '02', 2: '06', 3: '10', 4: '14', 5: '18', 6: '22', 7: '26', 8: '30', 9: '34', 10: '38', 11: '42', 12: '46',
       13: '50', 14: '54', 15: '58', 16: '62', 17: '66', 18: '70', 19: '74', 20: '78', 21: '82', 22: '86', 23: '90', 24: '94'}
ELECCIONES = [
    {'id': 'gen2023', 'corto': 'Gen. 2023', 'nombre': 'Generales 2023 · Presidente', 'fecha': '2023-10-22', 'anio': 2023, 'eleccion': 2, 'cargo': 1},
    {'id': 'bal2023', 'corto': 'Balotaje 2023', 'nombre': 'Balotaje 2023 · Presidente', 'fecha': '2023-11-19', 'anio': 2023, 'eleccion': 3, 'cargo': 1},
    {'id': 'gen2025', 'corto': 'Leg. 2025', 'nombre': 'Legislativas 2025 · Diputados nacionales', 'fecha': '2025-10-26', 'anio': 2025, 'eleccion': 2, 'cargo': 3},
]
CORRIENTES = 5

def pedir(e, distrito, seccion=None):
    q = f"resultado/totalizado?a%C3%B1o={e['anio']}&idCargo={e['cargo']}&idDistrito={distrito}&idEleccion={e['eleccion']}&recuento=Provisorio"
    if seccion: q += f'&idSeccion={seccion}'
    for intento in range(4):
        try:
            with urllib.request.urlopen(API + q, timeout=120) as r:
                d = json.load(r)
            break
        except Exception:
            time.sleep(3 * (intento + 1))
    else:
        raise RuntimeError(q)
    ps = sorted(d.get('agrupaciones', []), key=lambda a: -a['votos'])
    return {'votantes': d.get('Votantes'), 'electores': d.get('Electores'), 'mesas': d.get('MesasEscrutadas'),
            'positivos': d.get('positivos'), 'blancos': d.get('blancos'), 'nulos': d.get('nulos'),
            'participacion': d.get('ParticipacionSobreEscrutado'),
            'partidos': [{'n': a['nombre'].strip(), 'v': a['votos'], 'p': float(a['porcentaje']), 'c': a.get('color') or ''} for a in ps[:8]]}

def main():
    menu = {}
    out = {'fuente': 'Dirección Nacional Electoral, resultados del escrutinio provisorio (resultados.mininterior.gob.ar)',
           'url': 'https://resultados.mininterior.gob.ar/', 'dine': {v: k for k, v in IGN.items()}, 'elecciones': []}
    with cf.ThreadPoolExecutor(8) as ex:
        for e in ELECCIONES:
            m = json.load(urllib.request.urlopen(API + f"menu?a%C3%B1o={e['anio']}&idEleccion={e['eleccion']}", timeout=120))[0]
            cargo = next(c for c in m['Cargos'] if str(c['IdCargo']) == str(e['cargo']))
            dists = {d['IdDistrito']: d for d in cargo['Distritos']}
            secs = [(s['IdSeccion'], s['Seccion']) for sp in dists[CORRIENTES]['SeccionesProvinciales'] for s in sp['Secciones']]
            fut_pais = ex.submit(pedir, e, 0) if 0 in dists else None
            futs = {IGN[k]: ex.submit(pedir, e, k) for k in dists if k in IGN}
            fsec = {str(i): ex.submit(pedir, e, CORRIENTES, i) for i, nom in secs}
            out.setdefault('departamentos', {str(i): nom for i, nom in secs})
            res = {'id': e['id'], 'corto': e['corto'], 'nombre': e['nombre'], 'fecha': e['fecha'], 'tipo': 'nacional', 'cargo': cargo['Cargo'].title(),
                   'recuento': m['Recuento'], 'ruta': f"{e['anio']}/{e['eleccion']}/{e['cargo']}", 'pais': fut_pais.result() if fut_pais else None,
                   'provincias': {k: f.result() for k, f in futs.items()},
                   'corrientes': {k: f.result() for k, f in fsec.items()}}
            out['elecciones'].append(res)
            print(e['id'], len(res['provincias']), len(res['corrientes']))
    json.dump(out, open('data/resultados.json', 'w'), ensure_ascii=False, separators=(',', ':'))

if __name__ == '__main__':
    main()
