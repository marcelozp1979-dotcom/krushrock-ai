"""
Guardia: la tarifa de arriendo no debe aparecer en las pantallas de KrushRock.

Decisión de Marcelo (jul-2026, reafirmada 28-dic-2026): "saquemos la tarifa de
arriendo de todo". KrushRock no cotiza (REQUISITOS.md 3.2). La tabla comparativa
del modo simple ya mostraba solo magnitudes físicas; la pestaña Comercial de
resultados todavía tenía la tarjeta ARRIENDO con su tarifa. Este test revisa el
texto de los componentes de la interfaz para que no vuelva a aparecer.
"""
import re
from pathlib import Path

COMPONENTES = Path(__file__).resolve().parent.parent / "krushrock-app" / "src" / "components"


def _fuentes():
    return {p.name: p.read_text(encoding="utf-8") for p in COMPONENTES.glob("*.jsx")}


def test_ninguna_pantalla_muestra_arriendo():
    for nombre, texto in _fuentes().items():
        # Solo texto visible o variables del módulo de arriendo; el campo
        # tarifa_arriendo_usd_mes que se envía como null a la API no se muestra.
        visibles = re.findall(r">[^<>{}]*arriendo[^<>{}]*<", texto, flags=re.IGNORECASE)
        assert not visibles, f"{nombre} todavía muestra arriendo: {visibles}"
        assert "ARRIENDO" not in texto, f"{nombre} todavía tiene la tarjeta ARRIENDO"
        assert not re.search(r"\barr(Tarifa|Total|Base|Open|Unit|Cantidad|Min|Incl)\b", texto), (
            f"{nombre} conserva variables del módulo de arriendo"
        )


def test_tabla_comparativa_modo_simple_sin_costo():
    texto = _fuentes()["ModoSimple.jsx"]
    meta = texto[texto.index("const CMP_META"):texto.index("];", texto.index("const CMP_META"))]
    assert "arriendo" not in meta.lower()
    assert "costo" not in meta.lower()
