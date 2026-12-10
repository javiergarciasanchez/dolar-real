"""Control diario del workflow: decide si hay que actualizar y avisa si los datos se atrasan.

    python -m dolar_real.control antes [--forzar]   # ¿corresponde actualizar hoy?
    python -m dolar_real.control despues            # ¿avanzó el mes base?

La fecha esperada sale del calendario de difusión del INDEC (IPC Cobertura nacional).
Si el mes base todavía no llega al último IPC publicado, se actualiza; si pasaron más de
DIAS_TOLERANCIA días desde la publicación y sigue sin avanzar (por el IPC, el CPI de EE.UU.
o el tipo de cambio), `despues` termina con código 1 y GitHub manda el mail de aviso.
Los lunes se actualiza igual, para tomar el ITCRM que el BCRA publica con atraso y las revisiones.
En GitHub Actions las decisiones se escriben en $GITHUB_OUTPUT (correr, calendario).
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from datetime import datetime, timedelta, timezone

import pandas as pd

from .calculo import ROOT

URL_CALENDARIO = "https://www.indec.gob.ar/Calendario/Fecha/0"
DIAS_TOLERANCIA = 5
DIA_FALLBACK = 15             # si no se puede leer el calendario
ARG = timezone(timedelta(hours=-3))   # Argentina no tiene horario de verano
SERIE = ROOT / "docs" / "dolar_real.csv"

MESES_EN = {m: i for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August",
     "September", "October", "November", "December"], start=1)}
_PUB = re.compile(
    r'"fechaPublicacion":"([0-9T:-]+)"[^{}]*?"titulo_ingles":"Consumer Price Index \((?:IPC|CPI)\)\. '
    r'National coverage\. ([A-Za-z]+) (\d{4})"')


def leer_calendario(html: str) -> dict[pd.Timestamp, datetime]:
    """{mes del IPC: fecha y hora de publicación} a partir de la página del calendario."""
    cal = {}
    for fecha, mes, anio in _PUB.findall(html):
        if mes in MESES_EN:
            cal[pd.Timestamp(int(anio), MESES_EN[mes], 1)] = datetime.fromisoformat(fecha).replace(tzinfo=ARG)
    return cal


def calendario() -> dict[pd.Timestamp, datetime]:
    from .fuentes import _get
    cal = leer_calendario(_get(URL_CALENDARIO).text)
    if not cal:
        raise RuntimeError("el calendario del INDEC no trae fechas del IPC (¿cambió la página?)")
    return cal


def esperado(cal: dict | None, ahora: datetime) -> tuple[pd.Timestamp, datetime]:
    """Último mes de IPC que ya debería estar publicado y su fecha de publicación."""
    if cal:
        pub = {m: f for m, f in cal.items() if f <= ahora}
        if pub:
            m = max(pub)
            return m, pub[m]
    # Sin calendario: el IPC del mes anterior sale el día DIA_FALLBACK a las 16 h
    f = datetime(ahora.year, ahora.month, DIA_FALLBACK, 16, tzinfo=ARG)
    if ahora < f:
        f = (pd.Timestamp(f) - pd.DateOffset(months=1)).to_pydatetime()
    return pd.Timestamp(f.year, f.month, 1) - pd.DateOffset(months=1), f


def mes_base_publicado() -> pd.Timestamp:
    return pd.read_csv(SERIE, usecols=["mes"], parse_dates=["mes"])["mes"].max()


def _salida(**kv):
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.writelines(f"{k}={v}\n" for k, v in kv.items())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("momento", choices=["antes", "despues"])
    ap.add_argument("--forzar", action="store_true")
    a = ap.parse_args(argv)

    ahora = datetime.now(ARG)
    try:
        cal, ok_cal = calendario(), True
    except Exception as e:  # noqa: BLE001
        print(f"::warning::No pude leer el calendario del INDEC: {e}. Uso el día {DIA_FALLBACK}.")
        cal, ok_cal = None, False
    mes, fecha = esperado(cal, ahora)
    base = mes_base_publicado()
    atraso = (ahora - fecha).days
    print(f"Mes base publicado: {base:%Y-%m}. Último IPC que ya debería estar: {mes:%Y-%m} "
          f"(publicado el {fecha:%d/%m/%Y %H:%M}, hace {atraso} días).")

    if a.momento == "antes":
        if a.forzar:
            motivo = "corrida manual"
        elif base < mes:
            motivo = f"falta el mes {mes:%Y-%m}"
        elif ahora.weekday() == 0:
            motivo = "actualización semanal (ITCRM y revisiones)"
        else:
            motivo = None
        print(f"Actualizar: {motivo}" if motivo else "Datos al día: no hace falta actualizar.")
        _salida(correr=int(motivo is not None), calendario=int(ok_cal))
        return 0

    if base < mes and atraso > DIAS_TOLERANCIA:
        print(f"::error::El mes base sigue en {base:%Y-%m} y el IPC de {mes:%Y-%m} se publicó hace "
              f"{atraso} días. Revisar en data/estado.json qué fuente no trae el dato "
              "(IPC del INDEC, CPI de EE.UU. o tipo de cambio).")
        return 1
    if base < mes:
        print(f"Todavía sin el mes {mes:%Y-%m}; se reintenta mañana "
              f"(aviso por mail si pasan más de {DIAS_TOLERANCIA} días).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
