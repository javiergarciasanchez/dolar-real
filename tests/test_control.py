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


def _simular(monkeypatch, ahora, base):
    import dolar_real.control as C

    class Reloj(datetime):
        @classmethod
        def now(cls, tz=None):
            return ahora
    monkeypatch.setattr(C, "datetime", Reloj)
    monkeypatch.setattr(C, "calendario", lambda: leer_calendario(HTML))
    monkeypatch.setattr(C, "mes_base_publicado", lambda: pd.Timestamp(base))
    return C.main


def test_antes_decide_actualizar(monkeypatch, tmp_path):
    salida = tmp_path / "out"
    monkeypatch.setenv("GITHUB_OUTPUT", str(salida))
    main = _simular(monkeypatch, datetime(2026, 12, 15, 20, tzinfo=ARG), "2026-10-01")   # martes
    assert main(["antes"]) == 0 and "correr=1" in salida.read_text()
    salida.write_text("")
    main = _simular(monkeypatch, datetime(2026, 12, 16, 20, tzinfo=ARG), "2026-11-01")   # al día
    assert main(["antes"]) == 0 and "correr=0" in salida.read_text()


def test_despues_avisa_si_se_atrasa_mas_de_5_dias(monkeypatch):
    assert _simular(monkeypatch, datetime(2026, 12, 20, 20, tzinfo=ARG), "2026-10-01")(["despues"]) == 0
    assert _simular(monkeypatch, datetime(2026, 12, 21, 20, tzinfo=ARG), "2026-10-01")(["despues"]) == 1
    assert _simular(monkeypatch, datetime(2026, 12, 21, 20, tzinfo=ARG), "2026-11-01")(["despues"]) == 0
