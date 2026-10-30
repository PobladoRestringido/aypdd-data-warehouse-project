# University project about designing and constructing a data warehouse.

Always use English unless explicitly instructed to use a different language.

Don't touch anything unless explicitly instructed for and only after prompting the user
and receiving permission to do so.

- `data/` contains the various .csv files and other data sources that will eventually be
  integrated, cleaned, transformed and loaded onto the DW.
- `models/` contains the conceptual, logical and physical data models of the DW.
- `download_yfinance_data.py` simply script that can be used to download additional
  financial time series data from yfinance by minimally modifying the involved ticker.

# Conceptual star diagram architecture in plain text

## DIM_ASSET

+Asset ID
+Ticker
+Asset Class
+Sub-asset class (sector, sovereign vs corporate debt, etc.)
+Currency_listed
+Fecha Creación
+Tipo vehículo (fondo tradicional vs ETF vs ETC, etc.)
+Método replicación (físico, sintético, sampling)
+Política distribución

+Bolsa_domicile
+Country_domicile
+Region_domicile
+Continent_domicile
+Developed/Emerging_domicile

+Spain_exposure
+China_exposure
+US_exposure
+Japan_exposure
+Canada_exposure

+America_exposure (derived)
+Asia_exposure (derived)
+Europe_exposure

+Developed_exposure (derived)
+Emerging_exposure (derived)

+is_global
+is_commodity

## DIM_DATE

+Day
+Week_day
+Month
+Quarter
+Year

## DIM_GEOGRAPHY_OF_ANALYSIS

+Country
+Region
+Continent
+Developed/Emerging

## FACT_ASSET_PERFORMANCE

+date_key
+asset_key
+geography_key
+close_price
+trading_volume

Grain: one row per asset per date per geography of analysis

## FACT_MACRO_OBSERVATIONS

+date_key
+geography_key

+VIX_level
+CPI_level
+policy_rate
+unemployment_level
+GDP
+CAPE

Grain: one row per date per geography.

## Professor specification 4:

Apartado 4: Limpiar, transformar y normalizar los datos
Evaluación del apartado: 20%

Descripción

Extraer y preparar los datos para su reutilización. Para ello, se revisará la información disponible, integrar diferentes conjuntos de datos y enriquecerlos cuando sea necesario, con repositorios externos (e.g., incluir información adicional como latitud y longitud). Para este apartado se deben utilizar herramientas de limpieza de datos.

Tareas

Utilizando la herramienta Pentaho Data Integration diseñar las transformaciones necesarias para la extracción, limpieza, transformación y carga de los datos.

Conectar con diferentes fuentes de datos: BD, ficheros, servicios web, etc.
Realizar fusión de varias fuentes de datos.
Seleccionar campos, filtrar filas, ordenar.

Utilizando la herramienta Pentaho Data Integration se realizarán las transformaciones necesarias para llevar a cabo las siguientes tareas obligatorias:

Corregir errores.
Gestionar los valores que faltan.
Eliminar o minimizar la redundancia de datos.
Crear nuevas características. Ingeniería de características (Feature Engineering), transformación y creación de nuevas características. Es obligatorio utilizar alguna de estas técnicas para la creación de nuevas características:
Crear nuevas características: combinar, transformar, extraer o derivar nuevas, por ejemplo Splitting
Codificar variables categóricas, por ejemplo One-Hot Encoding
Discretizar, transformar variables numéricas continuas en categorías, Binning
Enriquecer datos
Detectar y tratar los valores atípicos (Outliers)
Validar datos
Diseñar un flujo de trabajo que gestione las distintas transformaciones realizadas y la carga de los datos resultantes en el almacén de datos diseñado anteriormente.

\*Si se considera necesario, se puede generar código adicional en Python para llevar a cabo algunas de las tareas, explicando el porqué de la decisión.
