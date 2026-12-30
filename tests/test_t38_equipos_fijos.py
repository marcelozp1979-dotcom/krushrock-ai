"""
T-38 — Equipos fijos (estacionarios) en el catálogo.

Verifica que:
  1. Cada equipo fijo trae formato "fijo", fuente oficial y tabla impresa.
  2. La curva de capacidad es el punto medio de la tabla impresa (sin estimar nada).
  3. El recomendador no propone equipos fijos (decisión pendiente de Marcelo).
  4. Un circuito armado a mano con equipos fijos corre en el motor.
"""
import pytest

from app.routers.equipment import _FALLBACK, _to_frontend, es_fijo
from app.routers.equipment_fijos import FIJOS
from app.services.recommender import recommend, run_config


def _fijos():
    return [(t, e) for t, lst in FIJOS.items() for e in lst]


def test_hay_equipos_fijos_en_el_catalogo() -> None:
    en_catalogo = [e for lst in _FALLBACK.values() for e in lst if es_fijo(e)]
    assert len(en_catalogo) == len(_fijos()) >= 40


@pytest.mark.parametrize("tipo,eq", _fijos(), ids=lambda v: None)
def test_fijo_trazable(tipo: str, eq: dict) -> None:
    nombre = f"{eq['brand']} {eq['model']}"
    assert eq["formato"] == "fijo", nombre
    assert eq["type"] == tipo, nombre
    assert "http" in eq["capacity_source"], f"{nombre}: falta la dirección de la ficha"
    assert eq["capacity_table_printed"], f"{nombre}: falta la tabla impresa"


@pytest.mark.parametrize("tipo,eq", _fijos(), ids=lambda v: None)
def test_curva_es_punto_medio_de_lo_impreso(tipo: str, eq: dict) -> None:
    impresa = {
        float(r[0]): (float(r[1]) + float(r[2])) / 2.0
        for r in eq["capacity_table_printed"]
        if None not in r
    }
    for css, tph in zip(eq["curves"]["css"], eq["curves"]["tph"]):
        assert css in impresa, f"{eq['model']}: CSS {css} no está en la ficha"
        assert abs(tph - impresa[css]) < 0.06, f"{eq['model']}: CSS {css}"


def test_frontend_recibe_formato() -> None:
    hp300 = next(e for e in _FALLBACK["cone"] if e["model"] == "HP300")
    j1175 = next(e for e in _FALLBACK["jaw"] if e["model"] == "J-1175")
    assert _to_frontend(hp300)["formato"] == "fijo"
    assert _to_frontend(j1175)["formato"] == "movil"


def test_recomendador_no_propone_fijos() -> None:
    fijos = {(e["brand"], e["model"]) for _, e in _fijos()}
    results = recommend(
        rock_type="granito",
        f80_mm=400.0,
        products=[{"name": "grava", "min_mm": 0.0, "max_mm": 40.0, "volumen_ton": 200_000.0}],
        duracion_meses=3,
        inchancables=False,
        feed_curve_dict={100: 20, 200: 40, 400: 80, 600: 100},
    )
    assert results
    for rec in results:
        for eq in rec["equipos"]:
            assert (eq["marca"], eq["modelo"]) not in fijos, eq


def test_circuito_manual_con_equipos_fijos_corre() -> None:
    result = run_config(
        equipos=[
            {"etapa": "jaw", "marca": "Metso", "modelo": "C106"},
            {"etapa": "cone", "marca": "Metso", "modelo": "HP300"},
        ],
        f80_mm=300.0,
        products=[{"name": "grava", "min_mm": 0.0, "max_mm": 40.0, "volumen_ton": 100_000.0}],
        duracion_meses=3,
        rock_type="granito",
        n_units=1,
        circuit="open",
        feed_curve_dict={50: 20, 150: 50, 300: 80, 500: 100},
    )
    assert result["tph_util"] > 0
