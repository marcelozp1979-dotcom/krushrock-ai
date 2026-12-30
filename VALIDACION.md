# KrushRock — Informe de Validacion

Commit: `6cbe8fa` · Fecha: 2026-12-30

| Caso | Cert. | Campo | Esperado | Obtenido | Delta abs | Delta % | Estado |
|------|-------|-------|----------|----------|-----------|---------|--------|
| ROM Botadero Argentina - AggFlow real | aggflow_verificado | tph_util | 226.00 | 250.00 | 24.00 | 10.6% | ✅ PASS |
| ROM Botadero Argentina - AggFlow real | aggflow_verificado | meses_requeridos | 2.70 | 2.40 | 0.30 | 11.1% | ✅ PASS |
| ROM Botadero Argentina - AggFlow real | aggflow_verificado | product_fit_pct | 90.40 | 92.70 | 2.30 | 2.5% | ✅ PASS |
| ROM Botadero Argentina - AggFlow real | aggflow_verificado | cumple_plazo | True | True | - | - | ✅ PASS |
| Mina El Pleito Fase 3 - Hierro (circuito cerrado) | aggflow_verificado | tph_util | 161.00 | faltan en catálogo: MEKA 90/2000 ROS, Minyu MOP2460D, Minyu MS 4230, Minyu MSP 300 F | - | - | ⏭️ SKIPPED |
| Mina El Pleito Fase 3 - Hierro (circuito cerrado) | aggflow_verificado | meses_requeridos | 3.90 | faltan en catálogo: MEKA 90/2000 ROS, Minyu MOP2460D, Minyu MS 4230, Minyu MSP 300 F | - | - | ⏭️ SKIPPED |
| Mina El Pleito Fase 3 - Hierro (circuito cerrado) | aggflow_verificado | cumple_plazo | True | faltan en catálogo: MEKA 90/2000 ROS, Minyu MOP2460D, Minyu MS 4230, Minyu MSP 300 F | - | - | ⏭️ SKIPPED |
| KR-AF-003 Lincom C&D - Powerscreen R400 + XH320SR | aggflow_verificado | tph_util | 120.00 | 120.00 | 0.00 | 0.0% | ✅ PASS |
| KR-AF-003 Lincom C&D - Powerscreen R400 + XH320SR | aggflow_verificado | meses_requeridos | 2.10 | 2.10 | 0.00 | 0.0% | ✅ PASS |
| KR-AF-003 Lincom C&D - Powerscreen R400 + XH320SR | aggflow_verificado | product_fit_pct | 100.00 | 99.90 | 0.10 | 0.1% | ✅ PASS |
| KR-AF-003 Lincom C&D - Powerscreen R400 + XH320SR | aggflow_verificado | cumple_plazo | True | True | - | - | ✅ PASS |

**Resumen:** 8 PASS · 0 FAIL · 0 ERROR · 3 SKIPPED de 11 verificaciones

SKIPPED = el caso nombra equipos que no están en el catálogo con sus especificaciones reales; no se ejecuta ni se sustituyen (regla 9, D-17).

---
_Generado por `scripts/informe_validacion.py`_
