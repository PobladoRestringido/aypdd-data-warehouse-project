"""
Comprueba que el archivo turtle se ha creado correctamente. Es codigo puede ser confuso,
pero es principalmente por como funicona la librería y todo lo que hay detrás. Creo que 
se puede reciclar este código para comrpobar la otra tabla de hechos
"""


import json
import sys
import pandas as pd
from rdflib import Graph

COLUMNAS = {
    "VIX_level": "vix_level",
    "CPI_level": "inflation_yoy_pct",
    "policy_rate": "policy_rate",
    "unemployment_level": "unemployment_rate_pct",
    "GDP": "gdp_growth_pct",
}

PREFIJOS = """
PREFIX schema: <https://schema.org/>
PREFIX ex: <https://github.com/PobladoRestringido/aypdd-data-warehouse-project/kg/>
"""

resultados = []

def consulta(g: Graph, sparql: str):
    return list(g.query(PREFIJOS + sparql))


def main(csv: str, ttl: str) -> None:
    # Se comprueba la lectura del archivo Turtle
    g = Graph()
    try:
        g.parse(ttl, format="turtle")
        print("El fichero ttl se lee sin errores\n")
    except Exception as e:
        print(f"[ERROR]. El fichero ttl no se pudo leer -> {e}")
        return

    # Comprobación del contenido
    df = pd.read_csv(csv)
    largo = df.melt(id_vars=["date", "geo_code"], value_vars=list(COLUMNAS), var_name="columna", value_name="valor").dropna(subset=["valor"])
    largo["variable"] = largo["columna"].map(COLUMNAS)

    # Cuántas cosas de cada tipo hay
    n_obs = consulta(g, "SELECT (COUNT(?o) AS ?n) WHERE { ?o a schema:Observation }")[0][0].toPython()
    print(f"Nº observaciones == nº celdas con valor {n_obs == len(largo)}")

    n_geo = consulta(g, 
        """SELECT (COUNT(?g) AS ?n) WHERE {
        { ?g a schema:Country } UNION { ?g a schema:AdministrativeArea } 
        }""")[0][0].toPython()
    print(f"geografias == 6 {n_geo == 6}")

    n_var = consulta(g, "SELECT (COUNT(?v) AS ?n) WHERE { ?v a schema:StatisticalVariable }")[0][0].toPython()
    print(f"variables == 5 {n_var == 5}")

    # Que ninguna observación esté incompleta
    for prop in ["observationAbout", "variableMeasured", "observationDate", "observationPeriod", "value", "unitText"]:
        faltan = consulta(g, 
            f"""SELECT (COUNT(?o) AS ?n) WHERE {{
            ?o a schema:Observation .
            FILTER NOT EXISTS {{ ?o schema:{prop} ?x }} }}
        """)[0][0].toPython()
        print(f"Todas las observaciones tienen {prop} {faltan == 0}. Faltan {faltan}")

    # 3.3 Que ninguna observación tenga dos valores (señal de nombres repetidos)
    dobles = consulta(g, 
        """SELECT (COUNT(?o) AS ?n) WHERE {
        { SELECT ?o WHERE { ?o a schema:Observation ; schema:value ?v }
        GROUP BY ?o HAVING (COUNT(?v) > 1) } }
    """)[0][0].toPython()
    print(f"Ninguna observacion contiene dos valores {dobles == 0}. Hay {dobles} dobles")

    # Comprobación exahustiva de los datos
    filas = consulta(g, 
        """ SELECT ?geo ?var (COUNT(?v) AS ?n) (SUM(?v) AS ?suma) (MIN(?v) AS ?min) (MAX(?v) AS ?max)
        WHERE {
            ?o a schema:Observation ;
               schema:observationAbout ?g ;
               schema:variableMeasured ?vv ;
               schema:value ?v .
            ?g schema:identifier ?geo .
            BIND(STRAFTER(STR(?vv), "/var/") AS ?var)
        }
        GROUP BY ?geo ?var
        """)
    grafo = {
        (str(f.geo), str(f.var)): (int(f.n), float(f.suma), float(f.min), float(f.max)) 
        for f in filas
        }
    esperado = largo.groupby(["geo_code", "variable"])["valor"].agg(["count", "sum", "min", "max"])

    diferencias = 0
    for (geo, var), fila in esperado.iterrows():
        n, suma, mn, mx = grafo.get((geo, var), (0, 0.0, 0.0, 0.0))
        iguales = (n == fila["count"] and abs(suma - fila["sum"]) < 1e-6 and abs(mn - fila["min"]) < 1e-9 and abs(mx - fila["max"]) < 1e-9)
        if not iguales:
            diferencias += 1
            print(f" {geo} / {var}: grafo {n, suma, mn, mx} / CSV {tuple(fila)}")
    
    print(f"Conteo, suma, minimo y maximo coinciden en cada permutacion geo-variable {diferencias == 0 and len(grafo) == len(esperado)}")
    print(f"Combinaciones comparadas {len(esperado)} con {diferencias} diferencias")

    # Comprobar a ojo un valor en concreto
    fila = consulta(g, 
        """SELECT ?v WHERE {
        <https://github.com/PobladoRestringido/aypdd-data-warehouse-project/kg/obs/ESP/inflation_yoy_pct/2022-07-01>
        schema:value ?v }
        """)
    valor = float(fila[0][0]) if fila else None
    print(f"Inflación de España en 2022-07 = 10.77025 {valor == 10.77025}, valor = {valor}")

    # Comprobación coordenadas
    con_coord = consulta(g, "SELECT (COUNT(?g) AS ?n) WHERE { ?g schema:geo ?c }")[0][0].toPython()
    print(f"5 geografias con coordenadas excepto la zona euro {con_coord in (0, 5)}")
    print(f"Europa sin coordenadas {con_coord == 0}")


    # Comprobación vocabulario
    base = "https://github.com/PobladoRestringido/aypdd-data-warehouse-project/kg/"
    muestra = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Dataset",
                "@id": base + "dataset/macro",
                "name": "Indicadores macroeconómicos 1990-2026",
                "description": "Inflación, tipos de interés, paro, PIB y VIX de seis geografías.",
                "temporalCoverage": "1990-01-01/2026-10-16",
                "spatialCoverage": {"@id": base + "geo/ESP"},
                "variableMeasured": {"@id": base + "var/inflation_yoy_pct"},
            },
            {
                "@type": "Country",
                "@id": base + "geo/ESP",
                "name": "Spain",
                "identifier": "ESP",
                "sameAs": "http://www.wikidata.org/entity/Q29",
                "geo": {"@type": "GeoCoordinates", "latitude": 40.2, "longitude": -3.5},
            },
            {
                "@type": "StatisticalVariable",
                "@id": base + "var/inflation_yoy_pct",
                "name": "Inflación interanual",
                "description": "Variación % del IPC nacional respecto al mismo mes del año anterior",
            },
            {
                "@type": "Observation",
                "@id": base + "obs/ESP/inflation_yoy_pct/2022-07-01",
                "observationAbout": {"@id": base + "geo/ESP"},
                "variableMeasured": {"@id": base + "var/inflation_yoy_pct"},
                "observationDate": "2022-07-01",
                "observationPeriod": "P1M",
                "value": 10.77025,
                "unitText": "%",
            },
        ],
    }
    with open("muestra_schema.jsonld", "w", encoding="utf-8") as f:
        json.dump(muestra, f, ensure_ascii=False, indent=2)
    print("Generado el archivo .jsonld")
    print("Comprobar archivo en https://validator.schema.org")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Te falta por poner algún argumento. Son, en orden -> ruta_para_tablita_de_hechos ruta_para_archivo_turtle")
    main(sys.argv[1], sys.argv[2])