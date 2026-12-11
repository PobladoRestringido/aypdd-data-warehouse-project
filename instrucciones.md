# Cómo ejecutar el proyecto

Los datos originales y los catálogos ya están incluidos. No hace falta volver
a descargarlos. Ejecuta los comandos de Python desde la raíz del repositorio,
salvo donde se indique `cd rdf`.

Los archivos intermedios y los registros de las ejecuciones locales no se suben
al repositorio porque son temporales. No hace falta disponer de ellos: al ejecutar
`jobs/job_etl.kjb` se vuelven a crear y se generan todos los resultados del ETL
(dimensiones, facts, informes y boxplots). Con `LOAD_TO_DB=Y` también se crea y
carga MySQL. Las tripletas y las visualizaciones analíticas se ejecutan después,
como se explica en los apartados 3 y 4.

## 1. Preparar el equipo

- Git LFS para obtener los datos del repositorio. Después de clonarlo, ejecuta
  `git lfs install` y `git lfs pull`: los CSV deben contener datos, no tres líneas
  que empiecen por `version https://git-lfs.github.com/spec/v1`.
- Pentaho Data Integration 10.2, con Java 17 y la distribución de Spoon de tu
  sistema. Windows: `Spoon.bat`; Linux/macOS: `spoon.sh`.
- Python 3.11 o posterior con `python -m pip install -r requirements.txt`.
  En Linux/macOS utiliza `python3` si ese es el nombre de tu intérprete.
- MySQL 8 en ejecución. Instala el JAR de [MySQL Connector/J](https://dev.mysql.com/downloads/connector/j/) en `lib/` de Pentaho
  y reinicia Spoon. Workbench es opcional; lo necesario es el servidor MySQL.
- Para los notebooks, usa Jupyter o una extensión de notebooks de VS Code,
  seleccionando el mismo Python donde has instalado los requisitos.

Comprueba qué intérprete utilizar con:

```text
python -c "import sys; print(sys.executable)"
```

## 2. Ejecutar el ETL completo y cargar MySQL

Abre `jobs/job_etl.kjb` en Spoon, pulsa Ejecutar y elige `Pentaho local`.
En **Parameters**, introduce estos valores sin comillas:

| Parámetro | Valor |
| --- | --- |
| `DATA_DIR` | Ruta absoluta a la carpeta `data` de este repositorio |
| `PYTHON_EXECUTABLE` | Ruta completa devuelta por el comando anterior |
| `LOAD_TO_DB` | `Y` para preparar los archivos y cargar MySQL |
| `MODE` | `dimensions`, su valor por defecto |
| `DB_HOST` | `localhost`, si MySQL está en tu equipo |
| `DB_PORT` | `3306`, salvo que tu servidor use otro puerto |
| `DB_NAME` | `financial_dw_prueba` para probar en una base nueva |
| `DB_USER` | Tu usuario de MySQL, con permiso para crear esa base y sus tablas |
| `DB_PASSWORD` | La contraseña de ese usuario; no la guardes en Git |

Deja los demás parámetros por defecto. No necesitas abrir ni ejecutar antes
`asset_database_estructura.sql` ni `load_dimensions.sql`: el job los ejecuta.
Usa una base nueva si ya tienes otra con una estructura antigua incompatible.

El proceso prepara los CSV, las dimensiones, los informes y 38 boxplots, y
carga las cinco tablas. Con los datos incluidos, el resultado esperado es:

| Tabla | Filas |
| --- | ---: |
| `dim_asset` | 13 |
| `dim_geography_of_analysis` | 9 |
| `dim_date` | 13.439 |
| `fact_asset_performace` | 80.078 |
| `fact_macro_observations` | 15.637 |

Comprueba que Spoon termine correctamente, sin pasos con errores, y revisa
`data/transformed_data/dw/conteos_carga.csv`. El nombre SQL `performace` tiene
esa errata conservada. Para probar únicamente la recarga, ejecuta
`jobs/job_cargar_dw.kjb` con el mismo `DATA_DIR` y conexión: los recuentos deben
mantenerse. Los atípicos se conservan en las facts y también se copian a informes.

Si solo quieres los archivos, usa `LOAD_TO_DB=N`: esa ejecución **no carga**
MySQL. Para otra carpeta de prueba, copia allí `original_data/` desde `data/`
y utiliza su ruta como `DATA_DIR`; los catálogos siguen leyéndose de `config/`.
No borres resultados de la carpeta principal para hacer esta prueba.

## 3. Generar y comprobar las tripletas

Después del ETL, ejecuta estos comandos, en este orden:

```text
cd rdf
python tripletas_macro.py ../data/transformed_data/macro/fact_macro_observations.csv macro_observations.ttl wiki_coordenadas.csv
python tripletas_assets.py ../data/transformed_data/assets/fact_asset_performance.csv assets.ttl
python validar_tripletas_macro.py ../data/transformed_data/macro/fact_macro_observations.csv macro_observations.ttl
python validar_tripletas_assets.py ../data/transformed_data/assets/fact_asset_performance.csv assets.ttl
cd ..
```

Los validadores imprimen comprobaciones: revisa sus valores `True`/`False`;
terminar sin excepción no equivale por sí solo a superar todas las comprobaciones.
Abre los JSON-LD `rdf/muestra_schema*.jsonld` en
[validator.schema.org](https://validator.schema.org/) para comprobar el vocabulario.
La generación utiliza los CSV y las coordenadas guardadas; no requiere red.

## 4. Gráficos del informe

Abre los notebooks de `visualization/` en Jupyter o VS Code, usando esa carpeta
como directorio de trabajo y el Python donde instalaste los requisitos:

- `crisis_and_inflation.ipynb`: ejecuta únicamente la última celda de código,
  que contiene la versión final completa.
- `crisis_and_asset_performance.ipynb`: ejecuta la primera celda de código,
  que contiene el análisis completo.

Ambos leen las facts de `data/` y guardan sus PNG en `visualization/`. No alteran
los datos. Consulta sus cálculos en [visualization/README.md](visualization/README.md).

Los catálogos Wikidata guardados permiten ejecutar el ETL sin Internet.
Solo para actualizar ese enriquecimiento, ejecuta `jobs/job_dimensiones.kjb`
con `MODE=refresh-wikidata`, tu `DATA_DIR` y `PYTHON_EXECUTABLE`.
