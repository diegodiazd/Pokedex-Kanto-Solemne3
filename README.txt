POKÉDEX ANALÍTICA DE KANTO - TERCERA SOLEMNE, TALLER DE PROGRAMACIÓN II
Universidad San Sebastián | Profesora Mónica Otero | Diciembre de 2026

INTEGRANTES DEL EQUIPO
JHOKSAN MEDINA VALENZUELA
VICTORIA TORRES
DIEGO DIAZ DE LA MAZA

URL PÚBLICA DE LA APLICACIÓN
[PEGAR URL DE STREAMLIT CLOUD DESPUÉS DE PUBLICAR]

OBJETIVO Y PÚBLICO
Explorar las características de los 151 Pokémon de Kanto en el contexto de Pokémon Rojo Fuego para estudiantes, jugadores y público interesado. Permite consultar fichas y responder tres preguntas: ¿qué tipos principales predominan?, ¿qué relación existe entre altura y peso? y ¿predominan los Pokémon de uno o dos tipos?

MODALIDAD Y FUENTES
Modalidad principal: CSV local con pandas (pd.read_csv). La rúbrica permite CSV o API con igual puntaje máximo.
PokéAPI (atributos y habilidades históricas): https://pokeapi.co/
WikiDex (números, imágenes y lista): https://www.wikidex.net/wiki/Lista_de_Pok%C3%A9mon_seg%C3%BAn_la_Pok%C3%A9dex_de_Kanto
WikiDex (ubicaciones específicas de Rojo Fuego): https://www.wikidex.net/wiki/Lista_de_localizaciones_de_Pok%C3%A9mon_de_Rojo_Fuego_y_Verde_Hoja/Primera_generaci%C3%B3n
API REST opcional: generar_csv.py consulta https://pokeapi.co/api/v2/ con requests.get(). No se necesita para ejecutar la app desde los CSV locales.

DATOS Y PREPARACIÓN
pokemon_kanto_151_REVISADO.csv contiene los 151 registros utilizados; habilidades_rojo_fuego_151.csv complementa las habilidades históricas de tercera generación y ubicaciones_rojo_fuego_151.csv distingue localización y método de obtención. El cruce se hace por Nro_Pokedex. Se comprueba identificación completa sin duplicados, se convierten altura (m) y peso (kg) a valores numéricos, se separan Tipo_1 y Tipo_2 y se construyen Cantidad_Tipos y Altura_y_Peso. No se utiliza IMC.
Nota: la base de trabajo no es una extracción completa en vivo; las alturas y pesos se pueden cotejar sin modificar el CSV mediante validar_api.py.

EJECUCIÓN (WINDOWS)
1. Instalar Python si no existe en el computador.
2. Descomprimir todo el ZIP en una carpeta.
3. Hacer doble clic en ABRIR_POKEDEX.bat. Instala bibliotecas, verifica los datos, descarga imágenes automáticamente y abre Streamlit.
4. Si se prefiere VS Code, ejecutar uno por uno: py -m pip install -r requirements.txt; py pruebas_proyecto.py; py PREPARAR_IMAGENES.py; py -m streamlit run app.py.
5. Si el navegador no se abre, ir a http://localhost:8501.
6. Para detener Streamlit, Ctrl+C.

RECURSOS DE IMAGEN - NO SE NECESITA EL COMPUTADOR ANTERIOR
Esta carpeta incluye el logo y 17 etiquetas de tipos provisionales. Los 151 iconos auténticos de WikiDex aún no están dentro del ZIP, porque no fue posible descargarlos desde el entorno donde se preparó el paquete.
Desde un computador con conexión autorizada, ejecuta ABRIR_POKEDEX.bat. El preparador PREPARAR_IMAGENES.py descarga por lotes primero los iconos de WikiDex y, si algún recurso falla, usa sprites de tercera generación de PokéAPI. No hay que bajar archivos uno por uno. Después comprueba con py CONTAR_IMAGENES.py que existan 151 PNG en imagenes/iconos y 17 etiquetas en imagenes/tipos. Si se obtuvieron desde fuentes de respaldo, revisa FUENTES_IMAGENES.csv.
IMPORTANTE: para funcionar sin internet y publicar las imágenes correctamente es necesario subir los PNG que descargue el script a GitHub. El ZIP de partida no contiene los 151 originales.

RESULTADOS BASE Y LIMITACIONES
151 especies únicas; 87 con un tipo, 64 con dos; Agua (28) y Normal (24) predominan como tipos principales. La correlación observada entre altura y peso es aproximadamente 0,57 (descriptiva, no causal). La localización registrada es principal/procedencia; algunas especies requieren evolución, regalo, intercambio o son exclusivas de versión. La base de revisión requiere cotejo completo de alturas y pesos con fuente primaria si se quiere certificar individualmente cada medida.

ENTREGA
Incluir app.py, datos_pokemon.py, los tres CSV, requirements.txt, README.txt, imagenes/, informe breve (máximo 3 páginas), presentación grupal y demás recursos para reproducir. El ZIP definitivo se nombra incluyendo nombres y apellidos de TODO el equipo: Solemne3_NombreApellido_NombreApellido.zip. Adjuntarlo en Blackboard con la URL de Streamlit y verificar que la versión publicada corresponde a la entregada.

FECHA LÍMITE: 3 DE DICIEMBRE DE 2026, 12:00 HORAS (rúbrica oficial).
