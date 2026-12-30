"""
La pantalla de equipos debe usar el mismo catálogo que los cálculos (_FALLBACK),
aunque Supabase esté activa y su tabla `equipment` tenga datos (carga antigua).
"""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _supabase_con_lista_vieja() -> MagicMock:
    """Cliente Supabase falso que devuelve una fila como la carga de junio-2026."""
    fila_vieja = {
        "brand": "Sandvik", "model": "QA335", "type": "screen", "decks": 3,
        "css_min_mm": None, "css_max_mm": None, "cap_min_tph": None, "cap_max_tph": None,
        "feed_max_mm": None, "extra_specs": {}, "notes": "", "is_active": True,
    }
    sb = MagicMock()
    q = sb.table.return_value.select.return_value
    q.eq.return_value = q
    q.order.return_value = q
    q.execute.return_value = MagicMock(data=[fila_vieja])
    return sb


def test_pantalla_no_lee_tabla_supabase_aunque_tenga_datos():
    with patch("app.core.supabase.get_supabase", return_value=_supabase_con_lista_vieja()):
        resp = client.get("/api/v1/equipment?type=screen")
    assert resp.status_code == 200
    data = resp.json()
    assert data["source"] == "fallback"
    qa335 = [e for e in data["equipment"] if e["model"] == "QA335"]
    assert len(qa335) == 1
    assert qa335[0]["decks"] == 2
    assert abs(qa335[0]["area_m2"] - 12.038) < 1e-6


def test_catalogo_completo_igual_al_del_codigo():
    from app.routers.equipment import _FALLBACK
    with patch("app.core.supabase.get_supabase", return_value=_supabase_con_lista_vieja()):
        resp = client.get("/api/v1/equipment")
    eq = resp.json()["equipment"]
    for tipo, items in _FALLBACK.items():
        assert [e["model"] for e in eq[tipo]] == [i["model"] for i in items]
