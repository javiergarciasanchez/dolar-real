"""Tests del control diario (no requieren red)."""
from datetime import datetime

import pandas as pd

from dolar_real.control import ARG, esperado, leer_calendario

HTML = (
    '[{"id":2502,"fechaPublicacion":"2026-11-12T16:00:00","hora":"1600","titulo_espaniol":"Índice de precios '
    'al consumidor (IPC). Cobertura nacional. Octubre de 2026","descripcion_espaniol":"-","titulo_ingles":'
    '"Consumer Price Index (CPI). National coverage. October 2026","descripcion_ingles":"-"},'
    '{"id":2533,"fechaPublicacion":"2026-12-15T16:00:00","hora":"1600","titulo_espaniol":"Índice de precios '
    'al consumidor (IPC). Cobertura nacional. Noviembre de 2026","descripcion_espaniol":"-","titulo_ingles":'
    '"Consumer Price Index (IPC). National coverage. November 2026","descripcion_ingles":"-"},'
    '{"id":9,"fechaPublicacion":"2026-12-17T16:00:00","titulo_ingles":"Producer Price Index. November 2026"}]'
)


def test_leer_calendario():
    cal = leer_calendario(HTML)
    assert cal == {pd.Timestamp("2026-10-01"): datetime(2026, 11, 12, 16, tzinfo=ARG),
                   pd.Timestamp("2026-11-01"): datetime(2026, 12, 15, 16, tzinfo=ARG)}


def test_esperado_con_calendario():
    cal = leer_calendario(HTML)
    assert esperado(cal, datetime(2026, 12, 15, 15, tzinfo=ARG))[0] == pd.Timestamp("2026-10-01")
    mes, fecha = esperado(cal, datetime(2026, 12, 15, 20, tzinfo=ARG))
    assert mes == pd.Timestamp("2026-11-01") and fecha.day == 15


def test_esperado_sin_calendario():
    assert esperado(None, datetime(2026, 12, 10, tzinfo=ARG))[0] == pd.Timestamp("2026-10-01")
    assert esperado(None, datetime(2026, 12, 20, tzinfo=ARG))[0] == pd.Timestamp("2026-11-01")
    assert esperado(None, datetime(2027, 1, 3, tzinfo=ARG))[0] == pd.Timestamp("2026-11-01")
