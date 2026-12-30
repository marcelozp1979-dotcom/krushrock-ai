"""
El informe de validación (scripts/informe_validacion.py) debe resolver los
equipos igual que tests/test_casos_reales.py: sin sustituciones (CLAUDE.md
regla 9, DECISIONS.md D-17).

Antes el informe seguía reemplazando los equipos Minyu y MEKA del caso
"Mina El Pleito" por J-1175, C-1540, QH332 y MS 703i, y por eso marcaba el
caso como FAIL (≈82 tph contra 161). El caso no debe ejecutarse: debe
aparecer como SKIPPED hasta que existan las specs reales de esos equipos.
"""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent
_spec = importlib.util.spec_from_file_location(
    "informe_validacion", ROOT / "scripts" / "informe_validacion.py"
)
informe = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(informe)

from tests.test_casos_reales import _resolve_equipo as _resolve_test


def _casos():
    return json.loads(
        (ROOT / "tests" / "casos_validacion_reales.json").read_text(encoding="utf-8")
    )["casos"]


def test_informe_no_tiene_tablas_de_sustitucion():
    assert not hasattr(informe, "_FULL_NAME_ALIASES")
    assert not hasattr(informe, "_MODEL_ALIASES")
    for nombre, (etapa, marca, modelo) in informe._PARSING_ONLY.items():
        assert nombre == f"{marca} {modelo}", f"Sustitución detectada: {nombre}"


def test_informe_resuelve_igual_que_el_test_de_casos():
    for caso in _casos():
        for nombre in caso["equipos"]:
            assert informe._resolve_equipo(nombre) == _resolve_test(nombre), nombre


def test_equipos_minyu_y_meka_no_se_resuelven():
    for nombre in ["Minyu MS 4230", "Minyu MSP 300 F", "Minyu MOP2460D", "MEKA 90/2000 ROS"]:
        assert informe._resolve_equipo(nombre) is None


def test_mina_el_pleito_sale_skipped_no_fail():
    caso = next(c for c in _casos() if "Pleito" in c["nombre"])
    filas = informe._run_caso(caso)
    assert filas, "el caso debe aparecer en el informe"
    assert all(f["estado"] == "SKIPPED" for f in filas), filas
    assert "Minyu MSP 300 F" in filas[0]["obt"]
