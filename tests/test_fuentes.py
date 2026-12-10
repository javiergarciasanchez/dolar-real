"""Tests de los parsers auxiliares (no requieren red)."""
import pandas as pd

from dolar_real.fuentes import _fecha_es, _num_ar, agregar_ipc, leer_balanza


def test_num_ar():
    assert _num_ar("1.550,25") == 1550.25
    assert _num_ar("1.550") == 1550.0
    assert _num_ar("346,5") == 346.5
    assert _num_ar("346.5") == 346.5
    assert _num_ar(12) == 12.0


def test_fecha_es():
    assert _fecha_es("ene-17") == pd.Timestamp("2017-01-01")
    assert _fecha_es("Septiembre 2026") == pd.Timestamp("2026-09-01")
    assert _fecha_es(pd.Timestamp("2024-03-01")) == pd.Timestamp("2024-03-01")
    assert _fecha_es(pd.Timestamp("2026-03-26")) == pd.Timestamp("2026-03-01")


def test_agregar_ipc():
    d = pd.DataFrame({"mes": pd.to_datetime(["2017-01-01", "2016-11-01", "2016-12-01"]),
                      "inflacion": [0.10, 0.05, 0.25]})
    ipc = agregar_ipc(d).set_index("mes")["ipc"]
    assert ipc["2016-12-01"] == 100
    assert abs(ipc["2017-01-01"] - 110) < 1e-9
    assert abs(ipc["2016-11-01"] - 80) < 1e-9


def test_leer_balanza():
    """Formato del cuadro del INDEC: año sólo en enero, meses con '*' si son provisorios."""
    n = None
    hoja = pd.DataFrame([
        ["Balanza comercial argentina", n, n, n, n, n, n, n, n, n, n, n],
        ["Período", n, "Exportaciones", n, n, n, n, "Importaciones", n, n, n, "Saldo"],
        [n, n, "Total mensual", "Total acumulado", n, n, n, "Total mensual", "Total acumulado", n, n, n],
        [2025, "Diciembre", 7000.5, 80000, n, n, n, 6000.25, 70000, n, n, 1000.25],
        ["2026 *", "Enero*", 6500, 6500, n, n, n, 6100, 6100, n, n, 400],
        [n, "Febrero*", 6800, 13300, n, n, n, 7000, 13100, n, n, -200],
        ["Nota: datos provisorios", n, n, n, n, n, n, n, n, n, n, n],
    ])
    d = leer_balanza(hoja)
    assert list(d["mes"]) == list(pd.to_datetime(["2025-12-01", "2026-01-01", "2026-02-01"]))
    assert list(d["expo"]) == [7000.5, 6500, 6800]
    assert list(d["impo"]) == [6000.25, 6100, 7000]
    assert list(d["saldo"]) == [1000.25, 400, -200]
