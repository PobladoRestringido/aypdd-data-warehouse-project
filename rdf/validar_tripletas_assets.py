"""
Valida el .ttl generado por tripletas_assets.py.
Standalone: no toca validar_tripletas_macro.py.
"""

import json
import sys
import pandas as pd
from rdflib import Graph

COLUMNAS = ["close_price", "trading_volume"]

PREFIJOS = """
PREFIX schema: <https://schema.org/>
PREFIX ex: <https://github.com/PobladoRestringido/aypdd-data-warehouse-project/kg/>
"""


def consulta(g: Graph, sparql: str):
    return list(g.query(PREFIJOS + sparql))


def main(csv: str, ttl: str) -> None:
    # 0: parse
    g = Graph()
    try:
        g.parse(ttl, format="turtle")
        print("El fichero ttl se lee sin errores\n")
    except Exception as e:
        print(f"[ERROR]. El fichero ttl no se pudo leer -> {e}")
        return

    # 1: recuento
    df = pd.read_csv(
        csv, dtype={"asset_id": "string", "geo_code": "string", "date": "string"}
    )
    df = df.dropna(
        subset=["date", "asset_id", "geo_code", "close_price", "trading_volume"]
    )
    largo = df.melt(
        id_vars=["date", "asset_id", "geo_code"],
        value_vars=COLUMNAS,
        var_name="columna",
        value_name="valor",
    )

    n_obs = consulta(g, "SELECT (COUNT(?o) AS ?n) WHERE { ?o a schema:Observation }")[
        0
    ][0].toPython()
    print(
        f"Nº observaciones == celdas con valor {n_obs == len(largo)} ({n_obs} vs {len(largo)})"
    )

    n_geo = consulta(g, "SELECT (COUNT(?g) AS ?n) WHERE { ?g a schema:Place }")[0][
        0
    ].toPython()
    print(f"geografias == 5 {n_geo == 5} ({n_geo})")

    n_act = consulta(
        g, "SELECT (COUNT(?a) AS ?n) WHERE { ?a a schema:FinancialProduct }"
    )[0][0].toPython()
    print(f"activos == 13 {n_act == 13} ({n_act})")

    n_var = consulta(
        g, "SELECT (COUNT(?v) AS ?n) WHERE { ?v a schema:StatisticalVariable }"
    )[0][0].toPython()
    print(f"variables == 2 {n_var == 2} ({n_var})")

    # 2: propiedades obligatorias
    for prop in [
        "observationAbout",
        "locationCreated",
        "variableMeasured",
        "observationDate",
        "observationPeriod",
        "value",
        "unitText",
    ]:
        faltan = consulta(
            g,
            f"""SELECT (COUNT(?o) AS ?n) WHERE {{
            ?o a schema:Observation .
            FILTER NOT EXISTS {{ ?o schema:{prop} ?x }} }}""",
        )[0][0].toPython()
        print(f"Todas las observaciones tienen {prop} {faltan == 0}. Faltan {faltan}")

    # 3: ninguna observación con dos valores
    dobles = consulta(
        g,
        """SELECT (COUNT(?o) AS ?n) WHERE {
        { SELECT ?o WHERE { ?o a schema:Observation ; schema:value ?v }
          GROUP BY ?o HAVING (COUNT(?v) > 1) } }""",
    )[0][0].toPython()
    print(
        f"Ninguna observación contiene dos valores {dobles == 0}. Hay {dobles} dobles"
    )

    # 4: comprobación exhaustiva por (asset, variable)
    filas = consulta(
        g,
        """SELECT ?asset ?var (COUNT(?v) AS ?n) (SUM(?v) AS ?suma)
                           (MIN(?v) AS ?min) (MAX(?v) AS ?max)
        WHERE {
            ?o a schema:Observation ;
               schema:observationAbout ?g ;
               schema:variableMeasured ?vv ;
               schema:value ?v .
            ?g schema:identifier ?asset .
            BIND(STRAFTER(STR(?vv), "/var/") AS ?var)
        }
        GROUP BY ?asset ?var""",
    )
    grafo = {
        (str(f.asset), str(f.var)): (
            int(f.n),
            float(f.suma),
            float(f.min),
            float(f.max),
        )
        for f in filas
    }
    esperado = largo.groupby(["asset_id", "columna"])["valor"].agg(
        ["count", "sum", "min", "max"]
    )

    diferencias = 0
    for (asset, var), fila in esperado.iterrows():
        n, suma, mn, mx = grafo.get((asset, var), (0, 0.0, 0.0, 0.0))
        iguales = (
            n == fila["count"]
            and abs(suma - fila["sum"]) < 1e-6
            and abs(mn - fila["min"]) < 1e-9
            and abs(mx - fila["max"]) < 1e-9
        )
        if not iguales:
            diferencias += 1
            print(f" {asset} / {var}: grafo {n, suma, mn, mx} / CSV {tuple(fila)}")
    print(
        f"Conteo, suma, min y max coinciden por (asset, variable) "
        f"{diferencias == 0 and len(grafo) == len(esperado)}"
    )
    print(f"Combinaciones comparadas {len(esperado)} con {diferencias} diferencias")

    # 5: comprobación a ojo de un valor concreto (BTC-USD, 2026-10-17)
    fila = consulta(
        g,
        """SELECT ?v WHERE {
        <https://github.com/PobladoRestringido/aypdd-data-warehouse-project/kg/obs/BTC-USD/close_price/2026-10-17>
        schema:value ?v }""",
    )
    valor = float(fila[0][0]) if fila else None
    print(
        f"BTC-USD close 2026-10-17 = 81382.1484375 {valor == 81382.1484375}, valor = {valor}"
    )

    # 6: muestra JSON-LD para validator.schema.org
    base = "https://github.com/PobladoRestringido/aypdd-data-warehouse-project/kg/"
    muestra = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Dataset",
                "@id": base + "dataset/assets",
                "name": "Precios y volúmenes de activos",
                "temporalCoverage": "1990-01-02/2026-10-17",
                "spatialCoverage": {"@id": base + "geo/USA"},
                "variableMeasured": {"@id": base + "var/close_price"},
            },
            {
                "@type": "Country",
                "@id": base + "geo/USA",
                "name": "United States",
                "identifier": "USA",
                "sameAs": "http://www.wikidata.org/entity/Q30",
            },
            {
                "@type": "FinancialProduct",
                "@id": base + "asset/SPY",
                "name": "SPDR S&P 500 ETF Trust",
                "identifier": "SPY",
                "tickerSymbol": "SPY",
                "category": "ETF",
                "sameAs": "http://www.wikidata.org/entity/Q17082716",
            },
            {
                "@type": "StatisticalVariable",
                "@id": base + "var/close_price",
                "name": "Precio de cierre",
                "description": "Precio de cierre del activo en la fecha de observación",
            },
            {
                "@type": "Observation",
                "@id": base + "obs/SPY/close_price/2026-10-07",
                "observationAbout": {"@id": base + "asset/SPY"},
                "locationCreated": {"@id": base + "geo/USA"},
                "variableMeasured": {"@id": base + "var/close_price"},
                "observationDate": "2026-10-07",
                "observationPeriod": "P1D",
                "value": 777.219970703125,
                "unitText": "USD",
            },
        ],
    }
    with open("muestra_schema_assets.jsonld", "w", encoding="utf-8") as f:
        json.dump(muestra, f, ensure_ascii=False, indent=2)
    print("Generado muestra_schema_assets.jsonld")
    print("Comprobar en https://validator.schema.org")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Uso: python validar_tripletas_assets.py <csv_entrada> <ttl_entrada>")
    main(sys.argv[1], sys.argv[2])
