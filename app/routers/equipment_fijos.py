"""KrushRock — Catálogo de equipos FIJOS (estacionarios).

Se agregan al catálogo _FALLBACK de app/routers/equipment.py con el campo
`formato: "fijo"`. Los equipos existentes (sobre orugas) quedan como "movil".

Reglas de esta lista (CLAUDE.md regla 9):
  - Solo datos impresos en documentos oficiales del fabricante, alojados en su
    propio sitio. Cada equipo cita documento, código, año y página/tabla.
  - La tabla de capacidad se guarda TAL COMO ESTÁ IMPRESA en `capacity_table_printed`
    ([CSS mm, tph mín, tph máx]). La curva `curves` usa el punto medio de cada
    rango, igual que los equipos Terex Finlay del catálogo ("punto medio de rangos").
  - Si el documento no trae un dato, queda en None. No se estima nada.
  - Ninguno trae curva de producto propia: el motor usa la curva genérica del tipo.
  - El recomendador NO los propone todavía (ver _viable_* en recommender.py):
    quedan disponibles para armar circuitos a mano. Decisión pendiente de Marcelo.

Fichas descargadas: la red de este entorno no alcanza los sitios de los fabricantes,
así que los PDF no se pudieron guardar. Las direcciones exactas están en cada fuente
y en /mnt/project-files/krushrock/fichas/FUENTES.md.
"""
from typing import Any, Dict, List, Optional

# ── Fuentes ──────────────────────────────────────────────────────────────────
_METSO_HP_2017 = (
    "Metso, 'Metso crushing and screening solutions', folleto 2973-02-17-AGG (2017), "
    "p.41 tabla de capacidad serie HP (Mtph por CSS); "
    "https://www.metso.com/globalassets/saleshub/documents---episerver/metso-crusher-screen-en-2973.pdf"
)
_METSO_HP_2023 = (
    "Metso, 'Chancadoras de cono Nordberg HP Series', folleto 4236-05-23-ES-AGG (2023), "
    "p.13 especificaciones (potencia, apertura de alimentación, capacidad máxima)"
)
_METSO_C_2024 = (
    "Metso, 'Nordberg C Series jaw crushers', folleto 4226-04-24-EN-AGG (2024), "
    "p.11 especificaciones y p.12 capacidad con alimentación escalpada (densidad 2,7 t/m3); "
    "https://metso.com/globalassets/portfolio/nordberg-series/brochure-nordberg-c-series-4226-04-24-en-agg-no-ppp-pdf.pdf"
)
_METSO_NP_2025 = (
    "Metso, 'Nordberg NP Series HSI crushers', folleto 4865-01-25-EN-AGG (2025), "
    "tabla de tonelaje máximo estimado por abertura; "
    "https://www.metso.com/globalassets/pdfs-and-other-downloads/nordberg-np-series-hsi-crushers-4865-01-25-en-agg.pdf"
)
_SANDVIK_CH860 = (
    "Sandvik, 'Technical Specification CH860i & CH865i Cone Crusher', TS 5-003-02/ENG/METRIC (2018), "
    "tabla de capacidad nominal (densidad aparente 1600 kg/m3); "
    "https://www.rocktechnology.sandvik/globalassets/products/stationary-crushers-and-screens/pdf/ch890-ch895-specification-sheet-english.pdf "
    "(el archivo con ese nombre contiene la ficha CH860i/CH865i)"
)
_SANDVIK_CH890 = (
    "Sandvik, 'Technical Specification CH890i & CH895i Cone Crusher', TS 5-004:03/ENG/METRIC (2019), "
    "tabla de capacidad (densidad aparente 1600 kg/m3); "
    "https://www.rocktechnology.sandvik/globalassets/products/stationary-crushers-and-screens/pdf/ch890i-ch895i-specification-sheet-english.pdf"
)
_SANDVIK_CJ = (
    "Sandvik, 'Rock Processing Guide 2013, Chapter C: Jaw Crushers - Specifications' p.4; "
    "https://www.rocktechnology.sandvik/globalassets/products/stationary-crushers-and-screens/pdf/cj411-specification-sheet-english.pdf"
)
_FLS_RAPTOR = (
    "FLSmidth, 'Raptor Cone Crushers for Mining and Aggregate', M 11-23 2000-67-ENG V2 (2023), "
    "tabla de capacidad mtph por CSS y tabla de selección de cámara; "
    "https://prod.flsmidth.com/globalassets/frontify/2024/9/raptorconecrusher-miningaggregates_brochure_en.pdf"
)


def _entry(
    *,
    brand: str,
    model: str,
    type_: str,
    table: List[List[Optional[float]]],
    capacity_source: str,
    feed_max_mm: Optional[float],
    notes: str,
    extra_specs: Optional[Dict[str, Any]] = None,
    specs_source: Optional[str] = None,
    css_min_mm: Optional[float] = None,
    css_max_mm: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Arma un equipo desde su tabla impresa. Las filas con algún valor None se
    ignoran para la curva (no se interpola ni se estima lo que no está impreso).
    El rango de CSS, si no se entrega, es el de las filas con datos.
    """
    rows = [r for r in table if all(v is not None for v in r)]
    rows.sort(key=lambda r: r[0])
    css = [float(r[0]) for r in rows]
    tph = [round((float(r[1]) + float(r[2])) / 2.0, 1) for r in rows]
    # Algunas fichas (Sandvik CH) imprimen menos capacidad en el CSS más abierto.
    # El motor exige que a mayor CSS haya más tph, así que la curva se corta en el
    # último punto creciente. La tabla impresa completa queda en capacity_table_printed.
    recorte: Optional[float] = None
    for i in range(1, len(tph)):
        if tph[i] <= tph[i - 1]:
            recorte = css[i]
            css, tph, rows = css[:i], tph[:i], rows[:i]
            break
    if recorte is not None:
        css_max_mm = css[-1]
    entry = {
        "brand": brand,
        "model": model,
        "type": type_,
        "formato": "fijo",
        "css_min_mm": css_min_mm if css_min_mm is not None else css[0],
        "css_max_mm": css_max_mm if css_max_mm is not None else css[-1],
        "cap_min_tph": float(min(r[1] for r in rows)),
        "cap_max_tph": float(max(r[2] for r in rows)),
        "feed_max_mm": feed_max_mm,
        "decks": None,
        "extra_specs": extra_specs or {},
        "notes": notes,
        "curves": {"css": css, "tph": tph},
        "capacity_table_printed": table,
        "capacity_source": capacity_source + " — curva: punto medio de rangos",
        "specs_source": specs_source or capacity_source,
    }
    if recorte is not None:
        entry["curva_recortada_desde_css_mm"] = recorte
    return entry


# ── Conos Metso Nordberg HP ──────────────────────────────────────────────────
# Capacidad por modelo (no por cavidad): el folleto 2017 no la separa por cavidad.
# Asignación de columnas confirmada: cada modelo termina donde su "capacidad de
# hasta" del folleto 2023 coincide con el máximo impreso (HP100 155, HP300 440,
# HP400 630, HP500 790, HP3 388, HP4 555, HP5 600, HP6 790).
# feed_max_mm = "apertura de alimentación" del modelo (folleto 2023; HP200: 2017).
_HP = [
    ("HP100", 90, 150, [[6, 45, 55], [8, 50, 60], [10, 55, 70], [13, 60, 80], [16, 70, 90],
                        [19, 75, 95], [22, 80, 100], [25, 85, 110], [32, 110, 155]]),
    ("HP200", 132, 185, [[10, 90, 120], [13, 120, 150], [16, 140, 180], [19, 150, 190],
                         [22, 160, 200], [25, 170, 220], [32, 190, 235], [38, 210, 250]]),
    ("HP300", 220, 241, [[10, 115, 140], [13, 150, 185], [16, 180, 220], [19, 200, 240],
                         [22, 220, 260], [25, 230, 280], [32, 250, 320], [38, 300, 380],
                         [45, 350, 440]]),
    ("HP400", 315, 304, [[10, 140, 175], [13, 185, 230], [16, 225, 280], [19, 255, 320],
                         [22, 275, 345], [25, 295, 370], [32, 325, 430], [38, 360, 490],
                         [45, 410, 560], [51, 465, 630]]),
    ("HP500", 355, 351, [[10, 175, 220], [13, 230, 290], [16, 280, 350], [19, 320, 400],
                         [22, 345, 430], [25, 365, 455], [32, 405, 535], [38, 445, 605],
                         [45, 510, 700], [51, 580, 790]]),
    ("HP3", 250, 220, [[8, 94, 122], [10, 108, 147], [13, 136, 185], [16, 164, 220],
                       [19, 182, 241], [22, 199, 262], [25, 210, 279], [32, 217, 307],
                       [38, 251, 349], [45, 279, 388]]),
    ("HP4", 315, 252, [[8, 135, 175], [10, 155, 210], [13, 195, 265], [16, 235, 315],
                       [19, 260, 345], [22, 285, 375], [25, 300, 400], [32, 310, 440],
                       [38, 360, 500], [45, 400, 555]]),
    ("HP5", 370, 317, [[8, 158, 205], [10, 181, 246], [13, 229, 311], [16, 275, 369],
                       [19, 304, 403], [22, 335, 439], [25, 352, 460], [32, 380, 500],
                       [38, 422, 550], [45, 468, 600]]),
    ("HP6", 500, 331, [[10, 220, 300], [13, 280, 380], [16, 335, 450], [19, 370, 490],
                       [22, 410, 535], [25, 430, 570], [32, 440, 630], [38, 515, 715],
                       [45, 570, 790]]),
]

# ── Conos FLSmidth Raptor ────────────────────────────────────────────────────
# Capacidad por modelo (el folleto no la separa por cámara). CSS: 10,13,16,19,22,25,32,38,45.
# feed_max_mm = mayor tamaño máximo de alimentación de la tabla de cámaras del modelo.
_RAPTOR_CSS = [10, 13, 16, 19, 22, 25, 32, 38, 45]
_RAPTOR = [
    ("Raptor 250", 190, 235, ["120-150", "140-180", "170-210", "180-225", "190-240", "210-260", "220-280", "240-290", "260-310"]),
    ("Raptor 350", 260, 240, ["140-190", "170-230", "200-260", "220-300", "260-320", "280-350", "320-400", "360-450", "410-520"]),
    # R450 a 16 mm impreso "350-320" (mín > máx): error de imprenta, se omite ese punto.
    ("Raptor 450", 340, 335, ["160-210", "200-260", None, "290-370", "320-400", "340-440", "380-510", "430-570", "500-640"]),
    ("Raptor 500", 370, 330, ["195-260", "255-320", "310-380", "355-435", "375-455", "410-495", "455-555", "510-640", "581-730"]),
    ("Raptor 650", 450, 380, ["220-300", "290-345", "350-420", "400-480", "450-510", "480-540", "510-600", "560-700", "650-800"]),
    ("Raptor 900", 670, 345, ["272-349", "325-450", "400-550", "440-599", "499-676", "522-771", "599-898", "649-1043", "780-1243"]),
    ("Raptor 1100", 820, 415, [None, "549-798", "617-871", "699-948", "789-1197", "894-1293", "1148-1424", "1270-1696", "1572-1971"]),
    ("Raptor 1300", 970, 415, [None, "685-1000", "775-1085", "875-1190", "985-1500", "1120-1620", "1440-1750", "1547-1946", "1796-1955"]),
    ("Raptor 2500", 1860, 450, [None, "1030-1751", "1166-1902", "1315-2087", "1479-2626", "1678-2835", "2159-3066", "2200-3171", "2440-3502"]),
]


def _raptor_table(cells: List[Optional[str]]) -> List[List[Optional[float]]]:
    out: List[List[Optional[float]]] = []
    for css, cell in zip(_RAPTOR_CSS, cells):
        if cell is None:
            out.append([css, None, None])
        else:
            lo, hi = cell.split("-")
            out.append([css, float(lo), float(hi)])
    return out


# ── Conos Sandvik CH (una entrada por cámara, como C-1540 / C-1540 AS) ───────
# feed_max_mm = F100 impreso para esa cámara.
_SANDVIK_CH = [
    ("CH860i", "EC", 500, 315, _SANDVIK_CH860,
     [[16, 259, 281], [19, 278, 371], [22, 297, 495], [25, 316, 579], [29, 341, 625], [32, 360, 660],
      [35, 379, 695], [38, 398, 730], [41, 417, 764], [44, 436, 799], [48, 461, 807], [51, 480, 760]]),
    ("CH860i", "C", 500, 263, _SANDVIK_CH860,
     [[16, 292, 341], [19, 313, 496], [22, 335, 614], [25, 356, 653], [29, 385, 705], [32, 406, 744],
      [35, 427, 784], [38, 449, 823], [41, 470, 862], [44, 492, 901], [48, 520, 910], [51, 541, 857]]),
    ("CH860i", "M", 500, 152, _SANDVIK_CH860,
     [[13, 250, 292], [16, 270, 495], [19, 290, 531], [22, 310, 567], [25, 329, 604], [29, 356, 652],
      [32, 375, 688], [35, 395, 724], [38, 415, 761], [41, 435, 797], [44, 454, 833], [48, 481, 841],
      [51, 501, 792]]),
    ("CH890i", "EC", 750, 428, _SANDVIK_CH890,
     [[25, 488, 566], [29, 527, 781], [32, 556, 1003], [38, 614, 1182], [44, 673, 1295], [51, 741, 1426],
      [57, 800, 1539], [64, 868, 1670], [70, 926, 1783]]),
    ("CH890i", "C", 750, 382, _SANDVIK_CH890,
     [[22, 504, 545], [25, 536, 709], [29, 579, 998], [32, 611, 1177], [38, 676, 1301], [44, 740, 1424],
      [51, 815, 1569], [57, 880, 1693], [64, 955, 1837], [70, 1019, 1674]]),
    ("CH890i", "M", 750, 219, _SANDVIK_CH890,
     [[19, 334, 501], [22, 356, 951], [25, 379, 1106], [29, 410, 1194], [32, 432, 1261], [38, 478, 1394],
      [44, 523, 1526], [51, 576, 1681], [57, 622, 1814], [64, 675, 1800], [70, 720, 1561]]),
]

# ── Mandíbulas Metso Nordberg C (alimentación escalpada) ─────────────────────
# (modelo, kW, rpm, boca "ancho x fondo", feed_max_mm, css_min, css_max, tabla)
_METSO_C = [
    ("C80", 75, 350, (800, 510), 410, 40, 175,
     [[40, 55, 75], [50, 65, 95], [60, 80, 110], [70, 95, 135], [80, 110, 150], [90, 125, 175],
      [100, 140, 190], [125, 175, 245], [150, 210, 290], [175, 245, 335]]),
    ("C96", 90, 330, (930, 580), 460, 60, 175,
     [[60, 105, 135], [70, 125, 155], [80, 140, 180], [90, 160, 200], [100, 175, 225],
      [125, 220, 280], [150, 265, 335], [175, 310, 390]]),
    ("C106", 110, 280, (1060, 700), 560, 70, 200,
     [[70, 150, 185], [80, 165, 215], [90, 190, 235], [100, 205, 265], [125, 255, 325],
      [150, 305, 385], [175, 355, 450], [200, 395, 500]]),
    ("C116", 132, 260, (1150, 760), 610, 70, 200,
     [[70, 165, 205], [80, 180, 235], [90, 205, 255], [100, 225, 285], [125, 270, 345],
      [150, 320, 405], [175, 370, 465], [200, 410, 520]]),
    ("C120", 160, 230, (1200, 870), 700, 70, 175,
     [[70, 175, 240], [80, 195, 270], [90, 210, 305], [100, 235, 325], [125, 285, 395],
      [150, 340, 475], [175, 385, 540]]),
    ("C130", 185, 220, (1300, 1000), 800, 100, 250,
     [[100, 270, 369], [125, 325, 446], [150, 380, 523], [175, 435, 600], [200, 490, 677],
      [225, 545, 754], [250, 600, 831]]),
    ("C150", 200, 220, (1400, 1200), 960, 125, 250,
     [[125, 340, 470], [150, 400, 555], [175, 460, 635], [200, 520, 720], [225, 580, 800],
      [250, 640, 880]]),
    ("C160", 250, 220, (1600, 1200), 960, 150, 300,
     [[150, 430, 610], [175, 495, 695], [200, 560, 790], [225, 625, 880], [250, 685, 965],
      [275, 745, 1055], [300, 815, 1145]]),
    ("C200", 400, 200, (2000, 1500), 1200, 175, 300,
     [[175, 630, 890], [200, 710, 1000], [225, 785, 1105], [250, 865, 1215], [275, 940, 1320],
      [300, 1015, 1435]]),
    ("C3054", 160, 260, (1380, 760), 610, 70, 200,
     [[70, 210, 270], [80, 240, 300], [90, 260, 330], [100, 285, 365], [125, 345, 435],
      [150, 405, 515], [175, 465, 595], [200, 530, 670]]),
]

# ── Mandíbulas Sandvik CJ ────────────────────────────────────────────────────
# La ficha no imprime tamaño máximo de alimentación ni rpm: feed_max_mm = None.
_SANDVIK_CJ_LIST = [
    ("CJ211", 90, (1100, 700), 60, 200,
     [[60, 110, 160], [70, 120, 180], [80, 135, 205], [90, 150, 230], [100, 160, 250],
      [125, 195, 310], [150, 230, 370], [170, 265, 430], [200, 300, 490]]),
    # A CSS 50 y 250 la ficha no imprime capacidad: la curva cubre 75–225.
    ("CJ411", 110, (1045, 840), 50, 250,
     [[50, None, None], [75, 150, 200], [100, 200, 265], [125, 245, 325], [150, 295, 390],
      [175, 340, 445], [200, 385, 505], [225, 430, 565], [250, None, None]]),
]

# ── Impactores Metso Nordberg NP ─────────────────────────────────────────────
# El folleto imprime un solo valor por abertura ("tonelaje máximo estimado"),
# no un rango: se guarda como [abertura, valor, valor].
# (modelo, kW, boca, feed_max_mm, rotor mm, aberturas, tph)
_NP_PS = [125, 100, 80, 60, 50, 40, 30, 25, 20]
_NP_P = [200, 150, 125, 100, 80, 60]
_NP_ST = [100, 80, 60, 50, 40, 30, 25, 20, 15]
_METSO_NP = [
    ("NP1110e", "110-250", (710, 1020), 600, 1100, _NP_PS, [405, 350, 310, 255, 230, 200, 170, 150, 135], "primario/secundario"),
    ("NP1213e", "200-315", (750, 1320), 600, 1205, _NP_PS, [540, 470, 415, 345, 305, 275, 235, 205, 180], "primario/secundario"),
    ("NP1315e", "250-355", (805, 1540), 600, 1307, _NP_PS, [600, 525, 465, 385, 340, 305, 255, 225, 200], "primario/secundario"),
    ("NP1520e", "355-630", (850, 2040), 700, 1516, _NP_PS, [1185, 1050, 910, 760, 685, 610, 515, 455, 395], "primario/secundario"),
    ("NP1415", "200-355", (1140, 1540), 1000, 1370, _NP_P, [725, 605, 540, 470, 405, 330], "primario"),
    ("NP1620", "355-630", (1430, 2040), 1300, 1610, _NP_P, [1185, 995, 885, 775, 685, 545], "primario"),
    ("NP13", "200-315", (560, 1320), 350, 1205, _NP_ST, [630, 565, 470, 425, 360, 330, 280, 250, 200], "secundario/terciario"),
    ("NP15", "250-355", (595, 1540), 400, 1307, _NP_ST, [710, 635, 535, 480, 410, 365, 320, 275, 235], "secundario/terciario"),
    ("NP20", "355-630", (700, 2040), 500, 1516, _NP_ST, [1260, 1130, 945, 850, 720, 645, 580, 500, 425], "secundario/terciario"),
]


def _build() -> Dict[str, List[Dict[str, Any]]]:
    jaw: List[Dict[str, Any]] = []
    cone: List[Dict[str, Any]] = []
    hsi: List[Dict[str, Any]] = []

    for model, kw, boca, table in _HP:
        cone.append(_entry(
            brand="Metso", model=model, type_="cone", table=table,
            capacity_source=_METSO_HP_2017, feed_max_mm=boca,
            specs_source=_METSO_HP_2023 if model != "HP200" else _METSO_HP_2017,
            extra_specs={"potencia_kw": kw},
            notes="Fijo — cono Nordberg HP; capacidad del modelo, no separada por cavidad",
        ))

    for model, kw, feed, cells in _RAPTOR:
        cone.append(_entry(
            brand="FLSmidth", model=model, type_="cone", table=_raptor_table(cells),
            capacity_source=_FLS_RAPTOR, feed_max_mm=feed,
            extra_specs={"potencia_kw": kw},
            notes="Fijo — cono Raptor; capacidad del modelo, no separada por cámara",
        ))

    for model, camara, kw, f100, src, table in _SANDVIK_CH:
        e = _entry(
            brand="Sandvik", model=f"{model} {camara}", type_="cone", table=table,
            capacity_source=src, feed_max_mm=f100,
            extra_specs={"potencia_kw": kw},
            notes=f"Fijo — cono {model}, cámara {camara}; feed_max = F100 de la cámara",
        )
        e["camara"] = camara
        cone.append(e)

    for model, kw, rpm, (w, d), feed, cmin, cmax, table in _METSO_C:
        jaw.append(_entry(
            brand="Metso", model=model, type_="jaw", table=table,
            capacity_source=_METSO_C_2024, feed_max_mm=feed,
            css_min_mm=cmin, css_max_mm=cmax,
            extra_specs={"potencia_kw": kw, "rpm": rpm, "jaw_opening_mm": {"width": w, "height": d}},
            notes="Fijo — mandíbula Nordberg C; capacidad con alimentación escalpada",
        ))

    for model, kw, (w, d), cmin, cmax, table in _SANDVIK_CJ_LIST:
        jaw.append(_entry(
            brand="Sandvik", model=model, type_="jaw", table=table,
            capacity_source=_SANDVIK_CJ, feed_max_mm=None,
            css_min_mm=cmin, css_max_mm=cmax,
            extra_specs={"potencia_kw": kw, "jaw_opening_mm": {"width": w, "height": d}},
            notes="Fijo — mandíbula CJ; la ficha no imprime tamaño máximo de alimentación",
        ))

    for model, kw, (w, d), feed, rotor, aberturas, tph, uso in _METSO_NP:
        table = [[a, t, t] for a, t in zip(aberturas, tph)]
        hsi.append(_entry(
            brand="Metso", model=model, type_="hsi", table=table,
            capacity_source=_METSO_NP_2025, feed_max_mm=feed,
            extra_specs={"potencia_kw": kw, "feed_opening_mm": {"width": w, "height": d},
                         "rotor_diameter_mm": rotor},
            notes=f"Fijo — impactor Nordberg NP, {uso}; CSS = abertura de la tabla de tonelaje máximo",
        ))

    return {"jaw": jaw, "cone": cone, "hsi": hsi}


FIJOS: Dict[str, List[Dict[str, Any]]] = _build()
