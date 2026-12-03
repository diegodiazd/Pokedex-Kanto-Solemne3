POKÉDEX ANALÍTICA DE KANTO
Tercera Solemne — Taller de Programación II
Universidad San Sebastián | Profesora: Mónica Otero | Diciembre de 2026

INTEGRANTES
- Jhoksan Medina Valenzuela
- Victoria Torres
- Diego Díaz de la Maza

REPOSITORIO DEL PROYECTO
https://github.com/diegodiazd/Pokedex-Kanto-Solemne3

APLICACIÓN PUBLICADA EN STREAMLIT
[REEMPLAZAR CON EL ENLACE PÚBLICO DE STREAMLIT ANTES DE ENTREGAR]

1. PROPÓSITO Y PÚBLICO OBJETIVO
Aplicación interactiva desarrollada en Python y Streamlit para explorar las características de los 151 Pokémon originales de la región de Kanto, con énfasis en Pokémon Rojo Fuego. Está dirigida a estudiantes, jugadores y personas interesadas en analizar información de Pokémon.

Responde tres preguntas principales:
- ¿Qué tipos principales predominan entre los Pokémon seleccionados?
- ¿Qué relación se observa entre la altura y el peso?
- ¿Predominan los Pokémon de uno o de dos tipos elementales?

2. MODALIDAD Y FUENTES DE DATOS
Se utiliza la modalidad de CSV local, leída con pandas mediante pd.read_csv(). La aplicación puede ejecutarse sin consultar una API en tiempo real.

Fuentes de referencia:
- WikiDex, Pokédex de Kanto e imágenes:
  https://www.wikidex.net/wiki/Lista_de_Pok%C3%A9mon_seg%C3%BAn_la_Pok%C3%A9dex_de_Kanto
- WikiDex, localizaciones de Rojo Fuego y Verde Hoja:
  https://www.wikidex.net/wiki/Lista_de_localizaciones_de_Pok%C3%A9mon_de_Rojo_Fuego_y_Verde_Hoja/Primera_generaci%C3%B3n
- PokéAPI, referencia de características y habilidades:
  https://pokeapi.co/

Los archivos CSV utilizados por la aplicación son:
- pokemon_kanto_151_REVISADO.csv: datos principales de los 151 Pokémon.
- ubicaciones_rojo_fuego_151.csv: ubicación principal, método de obtención y estado de revisión.
- habilidades_rojo_fuego_151.csv: habilidades correspondientes a la tercera generación.

3. PREPARACIÓN Y CALIDAD DE DATOS
El archivo datos_pokemon.py carga y prepara los datos: comprueba los números de la Pokédex del 1 al 151, identifica duplicados, verifica valores faltantes y convierte altura y peso a datos numéricos. También separa los tipos principal y secundario, calcula la cantidad de tipos y cruza los archivos auxiliares mediante Nro_Pokedex.

La altura se expresa en metros (m) y el peso en kilogramos (kg). No se calcula ni se utiliza un IMC de Pokémon.

Se revisaron las referencias de ubicaciones y las habilidades históricas de la tercera generación para construir la base local. Como limitación, el origen de cada medida de altura y peso no se ha cotejado individualmente de manera completa con la fuente primaria. El script opcional validar_api.py permite comparar esos valores con PokéAPI sin modificar el CSV original; no constituye una validación ya realizada.

4. FUNCIONES DE LA APLICACIÓN
- Ficha individual con imagen, tipos, habilidades, evolución, ubicación y método de obtención.
- Cuatro filtros: tipo principal, categoría de evolución, método de obtención y rango de peso.
- Tres indicadores calculados: cantidad de Pokémon filtrados, peso promedio y altura promedio.
- Tres gráficos de tipos diferentes: barras, dispersión y circular.
- Tabla interactiva de datos con imágenes y opción de descargar los registros filtrados en CSV.
- Enlaces de consulta y créditos de las fuentes.

5. RESULTADOS DE LA BASE COMPLETA
La base contiene 151 Pokémon únicos: 87 de un solo tipo y 64 de dos tipos. Entre los tipos principales más frecuentes se encuentran Agua (28) y Normal (24). Los resultados visibles en gráficos, indicadores y tablas pueden cambiar al aplicar filtros.

Las ubicaciones representan lugares o formas principales de obtención; no todos los Pokémon se capturan directamente en estado salvaje. Algunos se obtienen por evolución, intercambio, regalo o eventos, y existen exclusividades de versión.

6. ESTRUCTURA Y RECURSOS
Archivos básicos necesarios:
- app.py: interfaz Streamlit y visualizaciones.
- datos_pokemon.py: lectura, unión y preparación de los datos.
- Los tres archivos CSV enumerados anteriormente.
- requirements.txt: bibliotecas necesarias.
- imagenes/iconos/: 151 imágenes numeradas del 1.png al 151.png.
- imagenes/tipos/: 17 imágenes de tipos elementales.
- imagenes/logo_pokedex_analitica_kanto.png: encabezado visual.
- imagenes/sin_sprite.png: imagen de respaldo.

Para que las imágenes funcionen en Streamlit Community Cloud, las carpetas y sus archivos deben estar en GitHub con las mismas rutas y nombres que utiliza el código. No es necesario descargar imágenes al abrir la aplicación publicada si esos archivos ya están incluidos.

7. INSTRUCCIONES DE EJECUCIÓN LOCAL
Requisitos: Python 3.13 y conexión a internet para instalar bibliotecas por primera vez.

1) Descargar o clonar el repositorio completo.
2) Abrir una terminal en la carpeta donde se encuentra app.py.
3) Instalar dependencias:
   py -3.13 -m pip install -r requirements.txt
4) Comprobar los datos (opcional):
   py -3.13 pruebas_proyecto.py
5) Ejecutar el dashboard:
   py -3.13 -m streamlit run app.py
6) Abrir http://localhost:8501 si el navegador no se inicia automáticamente.
7) Para detenerlo, presionar Ctrl+C en la terminal.

Si el comando py no está disponible, se puede usar python -m ... siempre que el comando python corresponda a una versión compatible, como Python 3.13.

8. PUBLICACIÓN Y ENTREGA
La aplicación se publica mediante Streamlit Community Cloud a partir del repositorio público de GitHub. El archivo principal es app.py y las dependencias se instalan desde requirements.txt.

La entrega final incluye la URL funcional de Streamlit, el código, los CSV, las imágenes, las dependencias, este README, el informe breve y la presentación. Todos los materiales deben corresponder a la misma versión del proyecto. El archivo ZIP de entrega debe incluir los nombres y apellidos de los tres integrantes.

