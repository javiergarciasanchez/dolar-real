# Excel de clase

El libro "Dólar Real Mensual.xlsx" (OneDrive, Finanzas Internacionales) lee la serie ya calculada, `dolar_real.csv`, publicada en GitHub Pages. El cálculo sigue a la vista en el libro para los alumnos: los insumos vienen del CSV y el factor de inflaciones, los valores reales y los promedios se calculan con fórmulas en la hoja "Dólar Real Form". La versión anterior, que descargaba cada fuente por su cuenta, quedó guardada como "Dólar Real Mensual - pre-github.xlsx".

## Cómo está conectado (oct-2026)

El libro tiene cinco consultas y todas leen de GitHub; "Actualizar todo" no consulta a BCRA, INDEC, BLS ni FRED.

| Consulta | Lee | Tabla (hoja) | Texto |
|---|---|---|---|
| `Dolar_Real` | `docs/dolar_real.csv` (GitHub Pages) | `Dolar_Real` (Datos) | `consulta_powerquery.m` |
| `Inflación` | `data/raw/inflacion_argentina_mensual.csv` | `Inflación` (Inflac Arg) | `consulta_inflacion.m` |
| `USA CPI` | `data/raw/cpi_usa_mensual.csv` | `USA_CPI` (USA CPI) | `consulta_usa_cpi.m` |
| `Real TWDI` | `data/raw/twdi_fred_mensual.csv` | `Real_TWDI` (TWDI) | `consulta_real_twdi.m` |
| `Bandas Cambiarias` | `data/raw/bandas_cambiarias_mensual.csv` | `Bandas_Cambiarias` (Bandas Cambiarias) | `consulta_bandas.m` |

Los archivos de `data/raw/` se leen desde `raw.githubusercontent.com/javiergarciasanchez/dolar-real/main/`. Cada consulta devuelve las mismas columnas que la original; las columnas que las tablas agregan con fórmulas (IPC y Año en `Inflación`; Temp, CPI corregido, InflacUSA y Año en `USA_CPI`) no vienen de la consulta.

- En "Dólar Real Form", la columna de meses es `=SORT(Dolar_Real[mes],,-1)` y crece sola: ya no hay que insertar filas. Los insumos (TC oficial y blue nominales, bandas, inflaciones, ITCRM, bilateral EE.UU., brecha TWDI) son `XLOOKUP` sobre `Dolar_Real`; el resto de las columnas no cambió. El cuadro de bandas de los meses próximos sigue usando `Bandas_Cambiarias`.
- Los tres gráficos apuntan a nombres definidos de la hoja (`GrafCorto_*` desde jun-2019, `GrafEventos_*` desde ene-2000, `GrafCompleto_*` desde ene-1970, `GrafEtiq_*` para las etiquetas de eventos) que se estiran con los meses. Las series ocultas por el filtro de cada gráfico conservan su rango fijo.
- Se borraron las consultas que descargaban cada fuente (27 en total, entre ellas las de FRED con clave) y las hojas que sólo guardaban sus resultados: "Dolar Mensual", "Dolar Blue", "Dolar Blue - Fuent Ambito", "Dolar Alberto - Fuente BCRA" y "TCRM". Después se borraron también las hojas que ya no usaba nada: "Proy Prom old", "Bal Com", "Dolar 1970-01 - 2019-10" y "Monedas". El tipo de cambio diario 1970–2019 y sus correcciones siguen en `data/raw/tc_oficial_diario_1970_2019.csv` y en la copia "- pre-github".

## Uso mensual

Después de que el INDEC publica el IPC (entre el 10 y el 15 de cada mes; la actualización en GitHub corre esa misma noche): **Datos > Actualizar todo**.

## Conectar otro libro

1. En Excel: **Datos > Obtener datos > Desde otras fuentes > Consulta en blanco**.
2. **Editor avanzado**, pegar el contenido de `consulta_powerquery.m`.
3. Nombrar la consulta `Dolar_Real` y **Cerrar y cargar en** una tabla de una hoja nueva ("Datos").
4. Apuntar fórmulas y gráficos a las columnas de esa tabla.

## Columnas del CSV

| Columna | Significado |
|---|---|
| `mes` | Primer día del mes |
| `tc_oficial_nominal`, `tc_blue_nominal` | TC nominal promedio del mes (el blue repite el oficial donde no hubo cepo) |
| `banda_inferior_nominal`, `banda_superior_nominal` | Bandas cambiarias nominales |
| `inflacion_arg`, `inflacion_usa` | Inflación mensual |
| `ipc_arg`, `cpi_usa` | Niveles de precios: IPC de Argentina encadenado (dic-2016 = 100, igual al INDEC desde 2017) y CPI-U de EE.UU. (oct-2025 interpolado). Sus variaciones son las inflaciones de las columnas anteriores |
| `balanza_expo`, `balanza_impo`, `balanza_saldo` | Balanza comercial del INDEC: exportaciones, importaciones y saldo del mes, en millones de US$ corrientes. Vacías antes de 1990 |
| `balanza_expo_12m`, `balanza_impo_12m`, `balanza_saldo_12m` | Suma de los últimos 12 meses en miles de millones de US$ del mes base (ajustada por el CPI de EE.UU.); es lo que muestra el gráfico de la página. Desde dic-1990 |
| `factor_inflaciones` | Π de (1+π_ARG)/(1+π_USA) de los meses posteriores hasta el mes base |
| `oficial`, `blue`, `banda_inferior`, `banda_superior` | Valores reales, en pesos del mes base |
| `multilateral`, `bilateral_usa` | ITCRM y bilateral EE.UU. del BCRA en pesos del mes base: en su último mes publicado valen el oficial real de ese mes. Vacíos en los meses que el BCRA todavía no publicó |
| `prom_oficial`, `prom_blue`, `prom_multilateral` | Promedios históricos reales |
| `brecha_twdi` | Desvío del índice real del dólar (Fed) respecto de su promedio |
| `prom_oficial_aj_twdi`, `prom_blue_aj_twdi` | Promedios ajustados por la fortaleza global del dólar |
| `prom_oficial_corriente`, `prom_blue_corriente` | Promedio histórico expresado en pesos de cada mes |
