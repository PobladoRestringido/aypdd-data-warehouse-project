"""
Transforma fact_asset_performance.csv a tripletas RDF (schema.org).
Standalone: no importa nada del código de tripletas_macro.py.
Mismo namespace y convenciones para que ambos .ttl se puedan fusionar.
"""

import sys
import pandas as pd
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import RDF, XSD

# --- Prefijos (idénticos a tripletas_macro.py para merge limpio) ---
SCHEMA = Namespace("https://schema.org/")
WD = Namespace("http://www.wikidata.org/entity/")
EX = Namespace("https://github.com/PobladoRestringido/aypdd-data-warehouse-project/kg/")

# --- Geografías: Place es superclase de Country/Continent ---
# (nombre, clase_schema, qid_wikidata_o_None)
GEOGRAFIAS = {
    "USA": ("United States", SCHEMA.Country, "Q30"),
    "JPN": ("Japan", SCHEMA.Country, "Q17"),
    "EUROPE": ("Europe", SCHEMA.Continent, "Q46"),
    "GLOBAL": ("Global", SCHEMA.Place, None),
    "EMERGING_GLOBAL": ("Emerging Markets", SCHEMA.Place, None),
}

# --- Activos: (nombre, ticker, categoría, qid_wikidata_o_None, unidad_close_price) ---
# QIDs checked against Wikidata entity JSON on 2026-12-04: SPY and BTC. El resto -> None a propósito.
ACTIVOS = {
    "AGG": ("iShares Core U.S. Aggregate Bond ETF", "AGG", "ETF", None, "USD"),
    "BTC-USD": ("Bitcoin", "BTC-USD", "Crypto", "Q131723", "USD"),
    "DBC": ("Invesco DB Commodity Index Tracking Fund", "DBC", "ETF", None, "USD"),
    "EEM": ("iShares MSCI Emerging Markets ETF", "EEM", "ETF", None, "USD"),
    "EWJ": ("iShares MSCI Japan ETF", "EWJ", "ETF", None, "USD"),
    "GLD": ("SPDR Gold Shares", "GLD", "ETF", None, "USD"),
    "SHY": ("iShares 1-3 Year Treasury Bond ETF", "SHY", "ETF", None, "USD"),
    "SPY": ("SPDR S&P 500 ETF Trust", "SPY", "ETF", "Q17082716", "USD"),
    "TLT": ("iShares 20+ Year Treasury Bond ETF", "TLT", "ETF", None, "USD"),
    "VGK": ("Vanguard FTSE Europe ETF", "VGK", "ETF", None, "USD"),
    "VIX": ("CBOE Volatility Index", "VIX", "Index", None, "puntos"),
    "VNQ": ("Vanguard Real Estate ETF", "VNQ", "ETF", None, "USD"),
    "VT": ("Vanguard Total World Stock ETF", "VT", "ETF", None, "USD"),
}

# --- Medidas (nombre_nuevo, nombre_legible, descripción, unidad_a_nivel_de_variable) ---
# close_price tiene unidad_a_nivel_de_variable = None porque depende del activo.
MEDIDAS = {
    "close_price": (
        "close_price",
        "Precio de cierre",
        "Precio de cierre del activo en la fecha de observación",
        None,
    ),
    "trading_volume": (
        "trading_volume",
        "Volumen de negociación",
        "Número de títulos negociados en la fecha",
        "acciones",
    ),
}

# Frecuencia de observación por medida (ambas diarias en esta tabla)
FRECUENCIA = {"close_price": "P1D", "trading_volume": "P1D"}

# Rango temporal real (derivado de la tabla truncada original; ajusta si cambia)
TEMPORAL_COVERAGE = "1990-01-02/2026-10-17"


def construir_grafo(df: pd.DataFrame) -> Graph:
    g = Graph()
    g.bind("schema", SCHEMA)
    g.bind("wd", WD)
    g.bind("ex", EX)

    # --- Geografías ---
    for code, (nombre, clase, qid) in GEOGRAFIAS.items():
        geo = EX[f"geo/{code}"]
        g.add((geo, RDF.type, clase))
        g.add((geo, SCHEMA.name, Literal(nombre, lang="en")))
        g.add((geo, SCHEMA.identifier, Literal(code)))
        if qid:
            g.add((geo, SCHEMA.sameAs, WD[qid]))

    # --- Activos ---
    for asset_id, (nombre, ticker, categoria, qid, _unidad) in ACTIVOS.items():
        activo = EX[f"asset/{asset_id}"]
        g.add((activo, RDF.type, SCHEMA.FinancialProduct))
        g.add((activo, SCHEMA.name, Literal(nombre, lang="en")))
        g.add((activo, SCHEMA.identifier, Literal(asset_id)))
        g.add((activo, SCHEMA.tickerSymbol, Literal(ticker)))
        g.add((activo, SCHEMA.category, Literal(categoria)))
        if qid:
            g.add((activo, SCHEMA.sameAs, WD[qid]))

    # --- Variables ---
    for _, (nuevo, nombre, desc, unidad) in MEDIDAS.items():
        var = EX[f"var/{nuevo}"]
        g.add((var, RDF.type, SCHEMA.StatisticalVariable))
        g.add((var, SCHEMA.name, Literal(nombre, lang="es")))
        g.add((var, SCHEMA.description, Literal(desc, lang="es")))
        if unidad:
            g.add((var, SCHEMA.unitText, Literal(unidad)))

    # --- Dataset ---
    dataset = EX["dataset/assets"]
    g.add((dataset, RDF.type, SCHEMA.Dataset))
    g.add((dataset, SCHEMA.name, Literal("Precios y volúmenes de activos", lang="es")))
    g.add(
        (
            dataset,
            SCHEMA.description,
            Literal(
                "Cotizaciones diarias de 13 activos (ETFs, índice VIX y Bitcoin) "
                "en cinco designaciones geográficas.",
                lang="es",
            ),
        )
    )
    g.add((dataset, SCHEMA.temporalCoverage, Literal(TEMPORAL_COVERAGE)))
    for code in GEOGRAFIAS:
        g.add((dataset, SCHEMA.spatialCoverage, EX[f"geo/{code}"]))
    for _, (nuevo, *_) in MEDIDAS.items():
        g.add((dataset, SCHEMA.variableMeasured, EX[f"var/{nuevo}"]))
    g.add((dataset, SCHEMA.isBasedOn, Literal("Yahoo Finance")))

    # --- Melt: una fila del CSV -> dos observaciones ---
    largo = df.melt(
        id_vars=["date", "asset_id", "geo_code"],
        value_vars=list(MEDIDAS),
        var_name="columna",
        value_name="valor",
    )

    for fila in largo.itertuples(index=False):
        nuevo, *_ = MEDIDAS[fila.columna]
        obs = EX[f"obs/{fila.asset_id}/{nuevo}/{fila.date}"]

        # Unidad por observación: close_price varía por activo, volume siempre "acciones"
        if fila.columna == "close_price":
            unidad = ACTIVOS[fila.asset_id][4]
        else:
            unidad = "acciones"

        g.add((obs, RDF.type, SCHEMA.Observation))
        g.add((obs, SCHEMA.observationAbout, EX[f"asset/{fila.asset_id}"]))
        g.add((obs, SCHEMA.locationCreated, EX[f"geo/{fila.geo_code}"]))
        g.add((obs, SCHEMA.variableMeasured, EX[f"var/{nuevo}"]))
        g.add((obs, SCHEMA.observationDate, Literal(fila.date, datatype=XSD.date)))
        g.add((obs, SCHEMA.observationPeriod, Literal(FRECUENCIA[fila.columna])))
        g.add(
            (obs, SCHEMA.value, Literal(repr(float(fila.valor)), datatype=XSD.decimal))
        )
        g.add((obs, SCHEMA.unitText, Literal(unidad)))

    return g


def main(entrada: str, salida: str) -> None:
    df = pd.read_csv(
        entrada, dtype={"asset_id": "string", "geo_code": "string", "date": "string"}
    )
    df = df.dropna(
        subset=["date", "asset_id", "geo_code", "close_price", "trading_volume"]
    )

    g = construir_grafo(df)
    g.serialize(destination=salida, format="turtle")

    # SPARQL count — g.subjects() devuelve un generador, no una lista
    # SPARQL count — g.query() devuelve SPARQLResult, que soporta indexado pero no next()
    # g.subjects() es un generador; sum() lo consume sin necesitar len() ni SPARQL
    n_obs = sum(1 for _ in g.subjects(RDF.type, SCHEMA.Observation))

    print(f"Filas CSV tras limpieza: {len(df)}")
    print(f"Observaciones esperadas (x2 medidas): {len(df) * 2}")
    print(f"Observaciones en grafo: {n_obs}")
    print(f"Total tripletas: {len(g)}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Uso: python tripletas_assets.py <csv_entrada> <ttl_salida>")
    main(sys.argv[1], sys.argv[2])
