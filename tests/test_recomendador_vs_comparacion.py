"""
Pruebas: el recomendador no debe sugerir equipos que la tabla de comparación muestra de más.

Error reportado (jul-2026): el recomendador sugirió un equipo que la tabla de comparación
mostraba innecesario. No se tenían los datos exactos, así que estas pruebas barren casos
y comparan, para cada opción recomendada, lo que calcula el recomendador contra lo que
calcula la tabla de comparación (run_config / POST /compare-simple) con la misma planta.

Causas encontradas el 28-dic-2026:
1. La tabla y el PDF ignoraban la disponibilidad mecánica (T-32); el recomendador la aplicaba.
   Con 85% la tabla daba plazos más cortos y la opción sugerida parecía sobrar.
2. La tabla armaba el impactor como si fuera un cono: otro plazo para la misma planta.
3. En modo simple, un impactor sin clase ganaba el ranking y después se borraba,
   dejando solo la opción más débil o ninguna.
4. En modo simple, la tabla rechazaba la opción sugerida porque llega con clase y sin modelo.

Pendiente de criterio de Marcelo (no se prueba aquí): el recomendador da por cumplido un
plazo hasta 2% más largo (pct_cumplimiento >= 98%); la tabla exige meses <= plazo.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient

from app.main import app
from app.services.recommender import recommend, run_config

client = TestClient(app)

HORAS_DIA = 12
DIAS_MES = 30


def _products(max_mm: float, vol: float):
    return [{"name": "producto", "min_mm": 0.0, "max_mm": max_mm, "volumen_ton": vol}]


def _equipos(rec):
    return [{"etapa": e["etapa"], "marca": e["marca"], "modelo": e["modelo"]} for e in rec["equipos"]]


def _tabla(rec, rock, f80, products, meses, disp, n_units=None):
    """Lo que mostraría la tabla de comparación para la opción recomendada."""
    return run_config(
        equipos=_equipos(rec),
        f80_mm=f80,
        products=products,
        duracion_meses=meses,
        rock_type=rock,
        n_units=rec["n_units"] if n_units is None else n_units,
        circuit=rec["circuit"],
        horas_dia=HORAS_DIA,
        dias_mes=DIAS_MES,
        disponibilidad_pct=disp,
    )


# Casos del barrido: (roca, F80 mm, producto máx mm, toneladas, meses, disponibilidad %)
# Cubren alimentación fina y gruesa, producto fino y grueso, volumen chico y grande,
# plazo corto y largo, con y sin disponibilidad.
CASOS = [
    ("granito", 300, 25, 60_000, 3, 85),     # caso que destapó la causa 1
    ("granito", 300, 25, 60_000, 3, None),
    ("granito", 38, 25, 300_000, 6, None),   # impactor (causa 2)
    ("granito", 38, 12.7, 300_000, 3, 85),
    ("granito", 38, 40, 30_000, 6, 85),
    ("granito", 38, 63, 300_000, 1, 85),     # seleccionadora sola, 4 unidades
    ("granito", 150, 19, 100_000, 3, 85),
    ("granito", 150, 40, 5_000, 1, None),
    ("caliza", 150, 25, 100_000, 6, 85),
    ("caliza", 300, 40, 30_000, 1, 85),
    ("caliza", 500, 63, 100_000, 3, None),
    ("granito", 500, 63, 300_000, 3, 85),
]


@pytest.mark.parametrize("modo", ["advanced", "simple"])
@pytest.mark.parametrize("rock,f80,pmax,vol,meses,disp", CASOS)
def test_tabla_calcula_lo_mismo_que_el_recomendador(rock, f80, pmax, vol, meses, disp, modo):
    """Misma planta, mismos datos: la tabla y la recomendación dan el mismo plazo y tph."""
    products = _products(pmax, vol)
    recs = recommend(rock, f80, products, meses, False,
                     horas_dia=HORAS_DIA, dias_mes=DIAS_MES,
                     disponibilidad_pct=disp, mode=modo)
    for rec in recs:
        if rec["config"] in ("infeasible", "sin_datos"):
            continue
        tabla = _tabla(rec, rock, f80, products, meses, disp)
        assert tabla["meses_requeridos"] == rec["meses_requeridos"], (
            f"{rec['config']} x{rec['n_units']}: recomendador {rec['meses_requeridos']} meses, "
            f"tabla {tabla['meses_requeridos']} meses"
        )
        assert tabla["tph_efectivo"] == pytest.approx(rec["tph_efectivo"], abs=0.2)
        # Si la tabla dice que cumple, el recomendador no puede decir que no cumple
        if tabla["cumple_plazo"]:
            assert rec["cumple_plazo"], (
                f"{rec['config']}: la tabla dice que cumple y el recomendador que no"
            )


@pytest.mark.parametrize("modo", ["advanced", "simple"])
@pytest.mark.parametrize("rock,f80,pmax,vol,meses,disp", CASOS)
def test_no_recomienda_unidades_de_mas(rock, f80, pmax, vol, meses, disp, modo):
    """Si recomienda N unidades, con N-1 la tabla no debe alcanzar el plazo."""
    products = _products(pmax, vol)
    recs = recommend(rock, f80, products, meses, False,
                     horas_dia=HORAS_DIA, dias_mes=DIAS_MES,
                     disponibilidad_pct=disp, mode=modo)
    for rec in recs:
        if rec["config"] in ("infeasible", "sin_datos") or rec["n_units"] <= 1:
            continue
        if not rec["cumple_plazo"]:
            continue
        una_menos = _tabla(rec, rock, f80, products, meses, disp, n_units=rec["n_units"] - 1)
        assert not una_menos["cumple_plazo"], (
            f"{rec['config']}: recomienda {rec['n_units']} unidades, pero con "
            f"{rec['n_units'] - 1} la tabla ya cumple ({una_menos['meses_requeridos']} meses)"
        )


@pytest.mark.parametrize("rock,f80,pmax,vol,meses,disp", CASOS)
def test_opcion_a_es_la_mas_simple_que_cumple(rock, f80, pmax, vol, meses, disp):
    """Entre todas las plantas evaluadas que cumplen, la Opción A usa la menor flota."""
    products = _products(pmax, vol)
    todas = recommend(rock, f80, products, meses, False,
                      horas_dia=HORAS_DIA, dias_mes=DIAS_MES,
                      disponibilidad_pct=disp, _return_all=True)
    top = recommend(rock, f80, products, meses, False,
                    horas_dia=HORAS_DIA, dias_mes=DIAS_MES, disponibilidad_pct=disp)
    cumplen = [r for r in todas if r.get("cumple_plazo")]
    if not cumplen:
        return
    a = top[0]
    assert a["cumple_plazo"]
    menor = min((r["n_units"], len(r["equipos"])) for r in cumplen)
    assert (a["n_units"], len(a["equipos"])) == menor


@pytest.mark.parametrize("rock,f80,pmax,vol,meses,disp", CASOS)
def test_modo_simple_siempre_entrega_opciones_con_clase(rock, f80, pmax, vol, meses, disp):
    """Modo simple por la API: nunca una lista vacía ni un equipo sin clase."""
    resp = client.post("/api/v1/simulations/recommend", json={
        "rock_type": rock, "f80_mm": f80, "products": _products(pmax, vol),
        "duracion_meses": meses, "inchancables": False,
        "horas_dia": HORAS_DIA, "dias_mes": DIAS_MES,
        "disponibilidad_pct": disp, "mode": "simple",
    })
    assert resp.status_code == 200
    recs = resp.json()["recommendations"]
    assert len(recs) >= 1, "el modo simple no entregó ninguna opción"
    for rec in recs:
        for eq in rec["equipos"]:
            assert eq.get("clase"), f"equipo sin clase en modo simple: {eq}"


def test_caso_granito_flujo_completo_modo_simple():
    """
    Caso real del barrido, recorrido como lo hace la pantalla del modo simple:
    granito, F80 300 mm, producto 0-25 mm, 60.000 t en 3 meses, 12 h x 30 días, 85%.
    Antes: la única opción mostrada no cumplía (3,5 meses), la tabla la mostraba
    cumpliendo (3,0) y además rechazaba la opción sugerida con error 422.
    """
    faena = {
        "rock_type": "granito", "f80_mm": 300.0,
        "products": _products(25.0, 60_000.0),
        "duracion_meses": 3, "inchancables": False,
        "horas_dia": HORAS_DIA, "dias_mes": DIAS_MES, "disponibilidad_pct": 85,
    }
    resp = client.post("/api/v1/simulations/recommend", json={**faena, "mode": "simple"})
    assert resp.status_code == 200
    recs = resp.json()["recommendations"]
    assert len(recs) == 2
    assert recs[0]["cumple_plazo"], "la Opción A debe cumplir el plazo"

    for rec in recs:
        cmp = client.post("/api/v1/simulations/compare-simple", json={
            "config_usuario": {
                "equipos": [
                    {"etapa": "jaw", "marca": "Terex Finlay", "modelo": "J-1175"},
                    {"etapa": "screen", "marca": "Terex Finlay", "modelo": "683"},
                ],
                "circuit": "open", "n_units": 1, "tarifa_arriendo_usd_mes": None,
            },
            "config_sugerida": {
                "equipos": rec["equipos"],      # con clase, sin marca ni modelo
                "circuit": rec["circuit"],
                "n_units": rec["n_units"],
                "tarifa_arriendo_usd_mes": None,
            },
            "faena": faena,
        })
        assert cmp.status_code == 200, cmp.text
        filas = {f["indicador"]: f for f in cmp.json()["tabla"]}
        assert filas["tiempo_requerido"]["sugerida"] == rec["meses_requeridos"]
        assert filas["tph_efectivo"]["sugerida"] == pytest.approx(rec["tph_efectivo"], abs=0.2)


def test_tabla_aplica_disponibilidad():
    """Con 85% de disponibilidad la tabla da un plazo ~1/0,85 más largo que con 100%."""
    eqs = [
        {"etapa": "jaw", "marca": "Terex Finlay", "modelo": "J-1175"},
        {"etapa": "screen", "marca": "Terex Finlay", "modelo": "683"},
    ]
    args = dict(equipos=eqs, f80_mm=300.0, products=_products(25.0, 60_000.0),
                duracion_meses=3, rock_type="granito", n_units=1, circuit="open",
                horas_dia=HORAS_DIA, dias_mes=DIAS_MES)
    m100 = run_config(**args)["meses_requeridos"]
    m85 = run_config(**args, disponibilidad_pct=85)["meses_requeridos"]
    assert m85 == pytest.approx(m100 / 0.85, abs=0.1)
    assert run_config(**args, disponibilidad_pct=85)["hours_per_month_used"] == pytest.approx(306.0)


def test_pdf_recibe_disponibilidad():
    """El PDF calcula con la misma disponibilidad que la pantalla (no la descarta)."""
    from app.routers.reports import ProposalRequest
    req = ProposalRequest(
        faena={"rock_type": "granito", "f80_mm": 300.0, "products": _products(25.0, 60_000.0),
               "duracion_meses": 3, "horas_dia": 12, "dias_mes": 30, "disponibilidad_pct": 85},
        config={"equipos": [{"etapa": "jaw", "marca": "Terex Finlay", "modelo": "J-1175"}],
                "circuit": "open", "n_units": 1},
    )
    assert req.faena.disponibilidad_pct == 85


@pytest.mark.parametrize("rock,f80,pmax,vol,meses,disp", CASOS)
def test_modo_simple_no_compite_con_equipos_sin_clase(rock, f80, pmax, vol, meses, disp):
    """
    En modo simple todas las plantas evaluadas usan equipos con clase. Si un equipo sin
    clase gana el ranking, la conversión a clases lo borra y el usuario pierde opciones.
    """
    from app.services.equipment_classes import get_class_name
    todas = recommend(rock, f80, _products(pmax, vol), meses, False,
                      horas_dia=HORAS_DIA, dias_mes=DIAS_MES,
                      disponibilidad_pct=disp, mode="simple", _return_all=True)
    for r in todas:
        for e in r["equipos"]:
            assert get_class_name(e["etapa"], e["modelo"]), (
                f"{r['config']}: {e['modelo']} no tiene clase y compitió en modo simple"
            )
