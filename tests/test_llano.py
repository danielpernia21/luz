import datetime as dt

from luzbot.selector import candidate_windows, preferir_llano

LUNES = dt.date(2026, 11, 23)
SABADO = dt.date(2026, 11, 21)


def _precios(h13: float, h16: float) -> dict[int, float]:
    """Dia plano y caro salvo 13-16: solo compiten 13-16 y 14-17."""
    p = {h: 0.30 for h in range(24)}
    p.update({13: h13, 14: 0.10, 15: 0.10, 16: h16})
    return p


def _mejor(precios, day, margen=0.10):
    ventanas = candidate_windows(precios, 3, 9, 22, 10)
    return preferir_llano(ventanas, day, margen)[0]


def test_sin_preferencia_gana_13_16():
    assert candidate_windows(_precios(0.09, 0.11), 3, 9, 22, 10)[0].start == 13


def test_entre_semana_elige_llano_si_la_diferencia_es_pequena():
    # 13-16 = 0.0967, 14-17 = 0.1033 (+6,9 %)
    assert _mejor(_precios(0.09, 0.11), LUNES).start == 14


def test_entre_semana_mantiene_punta_si_es_mucho_mas_barata():
    # 13-16 = 0.0833, 14-17 = 0.1067 (+28 %)
    assert _mejor(_precios(0.05, 0.12), LUNES).start == 13


def test_fin_de_semana_no_cambia_nada():
    assert _mejor(_precios(0.09, 0.11), SABADO).start == 13


def test_margen_cero_desactiva_la_preferencia():
    assert _mejor(_precios(0.09, 0.11), LUNES, margen=0).start == 13


def test_la_franja_mas_barata_pasa_a_alternativa():
    ventanas = preferir_llano(candidate_windows(_precios(0.09, 0.11), 3, 9, 22, 10), LUNES, 0.10)
    assert [w.start for w in ventanas[:2]] == [14, 13]
    assert len(ventanas) == 10
