"""
Guarda en un archivo Turtle la tabla de hechos macro. Es un poco lioso el código, es normal
que os cueste mucho
"""

import sys
import pandas as pd
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import RDF, XSD

# Prefijos
SCHEMA = Namespace("https://schema.org/")
WD = Namespace("http://www.wikidata.org/entity/")
EX = Namespace("https://github.com/PobladoRestringido/aypdd-data-warehouse-project/kg/")

# Datos fijos (geografía y variables)
GEOGRAFIAS = {
    "USA": ("United States", SCHEMA.Country, "Q30"),
    "ESP": ("Spain", SCHEMA.Country, "Q29"),
    "JPN": ("Japan", SCHEMA.Country, "Q17"),
    "CAN": ("Canada", SCHEMA.Country, "Q16"),
    "CHN": ("China", SCHEMA.Country, "Q148"),
    "EA": ("Euro area", SCHEMA.AdministrativeArea, "Q8268"),
}

# Cada columna del csv (nombre nuevo, nombre legible, descripción, unidad)
VARIABLES = {
    "VIX_level": ("vix_level", "VIX", "Índice de volatilidad implícita del S&P 500 (CBOE)", "puntos"),
    "CPI_level": ("inflation_yoy_pct", "Inflación interanual", "Variación % del IPC nacional respecto al mismo mes del año anterior", "%"),
    "policy_rate": ("policy_rate", "Tipo de interés oficial", "Tipo de interés de referencia del banco central", "%"),
    "unemployment_level": ("unemployment_rate_pct", "Tasa de paro", "Porcentaje de población activa desempleada", "%"),
    "GDP": ("gdp_growth_pct", "Crecimiento del PIB real", "Variación % anual del PIB a precios constantes", "%"),
}

# Frecuencia temporal de cada variable adaptado para el madafakin Schema
FRECUENCIA = {
    "VIX_level": "P1D",
    "CPI_level": "P1M",
    "policy_rate": "P1M",
    "unemployment_level": "P1Y",
    "GDP": "P1Y",
}
FRECUENCIA_USA = {"policy_rate": "P1D", "unemployment_level": "P1M"}

frecuencia = lambda columna, geo: FRECUENCIA_USA[columna] if geo == "USA" and columna in FRECUENCIA_USA else FRECUENCIA[columna]

def añadir_coordenadas(g, fichero):
    q_id_a_geo = {q_id: code for code, (_,_,q_id) in GEOGRAFIAS.items()}
    wiki = pd.read_csv(fichero)

    for fila in wiki.itertuples(index=False):
        q_id = fila.item.rsplit("/", 1)[-1]

        code = q_id_a_geo.get(q_id)
        if code is None or pd.isna(fila.coord):
            print(f"Sin coordenadas {fila.itemLabel}")
            continue

        longitud, altitud = fila.coord.removeprefix("Point(").removesuffix(")").split()
        coords = EX[f"geo/{code}/coordenadas"]
        g.add((EX[f"geo/{code}"], SCHEMA.geo, coords))
        g.add((coords, RDF.type, SCHEMA.GeoCoordinates))
        g.add((coords, SCHEMA.latitude, Literal(altitud, datatype=XSD.decimal)))
        g.add((coords, SCHEMA.longitude, Literal(longitud, datatype=XSD.decimal)))

def main(entrada, salida, coordenadas):
    g = Graph()
    g.bind("schema", SCHEMA)
    g.bind("wd", WD)
    g.bind("ex", EX)

    # Escritura de paises / zonas geográficas
    for code, (nombre, clase, qid) in GEOGRAFIAS.items():
        geo = EX[f"geo/{code}"]

        g.add((geo, RDF.type, clase))
        g.add((geo, SCHEMA.name, Literal(nombre, lang="en")))
        g.add((geo, SCHEMA.identifier, Literal(code)))
        g.add((geo, SCHEMA.sameAs, WD[qid]))  # enlace con Wikidata

    # Escritura variables
    for _, (nuevo, nombre, desc, unidad) in VARIABLES.items():
        var = EX[f"var/{nuevo}"]

        g.add((var, RDF.type, SCHEMA.StatisticalVariable))
        g.add((var, SCHEMA.name, Literal(nombre, lang="es")))
        g.add((var, SCHEMA.description, Literal(desc, lang="es")))
        g.add((var, SCHEMA.unitText, Literal(unidad)))

    # Escritura del dataset
    dataset = EX["dataset/macro"]
    g.add((dataset, RDF.type, SCHEMA.Dataset))
    g.add((dataset, SCHEMA.name, Literal("Indicadores macroeconómicos 1990-2026", lang="es")))
    g.add((dataset, SCHEMA.temporalCoverage, Literal("1990-01-01/2026-10-16")))

    for code in GEOGRAFIAS:
        g.add((dataset, SCHEMA.spatialCoverage, EX[f"geo/{code}"]))
    
    for _, (nuevo, *loqsea) in VARIABLES.items():
        g.add((dataset, SCHEMA.variableMeasured, EX[f"var/{nuevo}"]))
    
    for fuente in ["FRED (Federal Reserve Bank of St. Louis)", "World Bank", "OECD", "Bank for International Settlements", "Yahoo Finance"]:
        g.add((dataset, SCHEMA.isBasedOn, Literal(fuente)))

    # Se lee el CSV y se pasa de largo a ancho (lo que antes teníamos como fechas en columnas, basicamente)
    df = pd.read_csv(entrada)
    largo = df.melt(
        id_vars=["date", "geo_code"],
        value_vars=list(VARIABLES),
        var_name="columna", 
        value_name="valor"
    )
    largo = largo.dropna(subset=["valor"])  # las celdas vacías no generan nada asi que FUERAAAAAAAAAAAAAAAAAAAAAAAAAAA

    # Cada observación. Son 7 por valor -> 200.000 aprox. Parece mucho, pero no es nada para mi PC
    for fila in largo.itertuples(index=False):
        nuevo_nombre, _, _, unidad = VARIABLES[fila.columna]
        obs = EX[f"obs/{fila.geo_code}/{nuevo_nombre}/{fila.date}"]
        
        g.add((obs, RDF.type, SCHEMA.Observation))
        g.add((obs, SCHEMA.observationAbout, EX[f"geo/{fila.geo_code}"]))
        g.add((obs, SCHEMA.variableMeasured, EX[f"var/{nuevo_nombre}"]))
        g.add((obs, SCHEMA.observationDate, Literal(fila.date, datatype=XSD.date)))
        g.add((obs, SCHEMA.observationPeriod, Literal(frecuencia(fila.columna, fila.geo_code))))
        g.add((obs, SCHEMA.value, Literal(repr(float(fila.valor)), datatype=XSD.decimal)))
        g.add((obs, SCHEMA.unitText, Literal(unidad)))

    # Enriquecimiento con coordenadas
    if coordenadas:
        añadir_coordenadas(g, coordenadas)

    g.serialize(destination=salida, format="turtle")
    print(f"Valores en observaciones: {len(largo)} \nTotal tripletas {len(g)}")



if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("Te falta por poner algún argumento. Son, en orden -> ruta_para_tablita_de_hechos ruta_para_resultado ruta_csv_coordenadas_wiki")
    main(sys.argv[1], sys.argv[2], sys.argv[3])