"""Consulta y preparación de datos de la Pokédex de Kanto (Generación III)."""

from pathlib import Path
import re
import time
import pandas as pd
import requests

CARPETA = Path(__file__).resolve().parent
CSV_FINAL = CARPETA / "pokemon_rojo_fuego_151.csv"
API = "https://pokeapi.co/api/v2"
SPRITES = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites"

TIPOS = {
    "normal": ("Normal", 1), "fighting": ("Lucha", 2),
    "flying": ("Volador", 3), "poison": ("Veneno", 4),
    "ground": ("Tierra", 5), "rock": ("Roca", 6),
    "bug": ("Bicho", 7), "ghost": ("Fantasma", 8),
    "steel": ("Acero", 9), "fire": ("Fuego", 10),
    "water": ("Agua", 11), "grass": ("Planta", 12),
    "electric": ("Eléctrico", 13), "psychic": ("Psíquico", 14),
    "ice": ("Hielo", 15), "dragon": ("Dragón", 16),
    "dark": ("Siniestro", 17), "fairy": ("Normal", 1)
}

NOMBRES = {
    "nidoran-f": "Nidoran♀", "nidoran-m": "Nidoran♂",
    "mr-mime": "Mr. Mime", "farfetchd": "Farfetch'd"
}

# Exclusivos de Verde Hoja dentro de los 151 originales.
EXCLUSIVOS_VERDE_HOJA = {
    27, 28, 37, 38, 69, 70, 71, 79, 80, 120, 121, 126, 127
}

# Casos de obtención especiales que el listado de encuentros salvajes no explica.
ESPECIALES = {
    1: ("Pueblo Paleta (Laboratorio del Prof. Oak)", "Inicial: elegir Bulbasaur"),
    4: ("Pueblo Paleta (Laboratorio del Prof. Oak)", "Inicial: elegir Charmander"),
    7: ("Pueblo Paleta (Laboratorio del Prof. Oak)", "Inicial: elegir Squirtle"),
    83: ("Ciudad Carmín", "Intercambio dentro del juego"),
    106: ("Ciudad Azafrán (Dojo de Karate)", "Regalo: elegir Hitmonlee"),
    107: ("Ciudad Azafrán (Dojo de Karate)", "Regalo: elegir Hitmonchan"),
    108: ("Ruta 18", "Intercambio dentro del juego"),
    122: ("Ruta 2", "Intercambio dentro del juego"),
    124: ("Ciudad Celeste", "Intercambio dentro del juego"),
    131: ("Ciudad Azafrán (Silph S.A.)", "Regalo: Lapras"),
    133: ("Ciudad Azulona (Mansión Azulona)", "Regalo: Eevee"),
    137: ("Ciudad Azulona (Casino)", "Premio por fichas"),
    138: ("Isla Canela (Laboratorio)", "Revivir Fósil Helix conseguido en Monte Moon"),
    140: ("Isla Canela (Laboratorio)", "Revivir Fósil Domo conseguido en Monte Moon"),
    142: ("Isla Canela (Laboratorio)", "Revivir Ámbar Viejo del Museo de Ciudad Plateada"),
    143: ("Rutas 12 y 16", "Encuentro especial: despertar con Pokéflauta"),
    144: ("Islas Espuma", "Encuentro legendario"),
    145: ("Central Energía", "Encuentro legendario"),
    146: ("Monte Ascuas (Isla Prima)", "Encuentro legendario"),
    150: ("Cueva Celeste", "Encuentro legendario tras completar requisitos"),
    151: ("No aparece salvaje en Rojo Fuego", "Distribución por evento histórico o intercambio"),
}

LUGARES = {
    "viridian-forest": "Bosque Verde",
    "viridian-city": "Ciudad Verde",
    "viridian-gym": "Gimnasio de Ciudad Verde",
    "mt-moon": "Monte Moon",
    "cerulean-cave": "Cueva Celeste",
    "safari-zone": "Zona Safari",
    "pokemon-mansion": "Mansión Pokémon",
    "rock-tunnel": "Túnel Roca",
    "digletts-cave": "Cueva Diglett",
    "seafoam-islands": "Islas Espuma",
    "power-plant": "Central Energía",
    "victory-road": "Calle Victoria",
    "pokemon-tower": "Torre Pokémon",
    "pallet-town": "Pueblo Paleta",
    "fuchsia-city": "Ciudad Fucsia",
    "celadon-city": "Ciudad Azulona",
    "cerulean-city": "Ciudad Celeste",
    "vermilion-city": "Ciudad Carmín",
    "lavender-town": "Pueblo Lavanda",
    "cinnabar-island": "Isla Canela",
    "one-island": "Isla Prima",
    "two-island": "Isla Secunda",
    "three-island": "Isla Tera",
    "four-island": "Isla Quarta",
    "five-island": "Isla Inta",
    "six-island": "Isla Exta",
    "seven-island": "Isla Sétima",
    "mt-ember": "Monte Ascuas",
}

PIEDRAS = {
    "fire-stone": "Piedra Fuego", "water-stone": "Piedra Agua",
    "thunder-stone": "Piedra Trueno", "leaf-stone": "Piedra Hoja",
    "moon-stone": "Piedra Lunar", "sun-stone": "Piedra Solar",
}


def nombre_pokemon(nombre):
    return NOMBRES.get(nombre, nombre.capitalize())


def pedir_json(ruta):
    """Consulta REST con GET. Reintenta fallos transitorios sin inventar filas."""
    url = ruta if ruta.startswith("https://") else f"{API}/{ruta.lstrip('/')}"
    for intento in range(3):
        try:
            respuesta = requests.get(url, timeout=25, headers={"User-Agent": "PokedexKantoUSS/1.0"})
            respuesta.raise_for_status()
            return respuesta.json()
        except requests.RequestException:
            if intento == 2:
                raise
            time.sleep(intento + 1)


def numero_especie(recurso):
    return int(recurso["url"].strip("/").split("/")[-1])


def nombre_habilidad(identificador):
    return identificador.replace("-", " ").title()


def valor_historico(pokemon, actual, clave_historial, nombre_campo):
    """Toma la última clasificación histórica aplicable a la generación III."""
    versiones = pokemon.get(clave_historial) or []
    aplicables = []
    for version in versiones:
        nombre_generacion = version.get("generation", {}).get("name", "")
        numero = {"generation-i": 1, "generation-ii": 2, "generation-iii": 3,
                  "generation-iv": 4, "generation-v": 5, "generation-vi": 6,
                  "generation-vii": 7, "generation-viii": 8, "generation-ix": 9}
        limite = numero.get(nombre_generacion, 99)
        if limite >= 3:
            aplicables.append((limite, version.get(nombre_campo, actual)))
    return sorted(aplicables, key=lambda x: x[0])[0][1] if aplicables else actual


def extraer_tipos(pokemon):
    tipos = valor_historico(pokemon, pokemon.get("types", []), "past_types", "types")
    respuesta = []
    for tipo in sorted(tipos, key=lambda t: t["slot"]):
        nombre = tipo["type"]["name"]
        texto, identificador = TIPOS.get(nombre, (nombre.capitalize(), None))
        url_icono = f"{SPRITES}/types/generation-iii/firered-leafgreen/{identificador}.png" if identificador else ""
        if texto not in [x[0] for x in respuesta]:
            respuesta.append((texto, url_icono))
    return respuesta


def extraer_habilidades(pokemon):
    habilidades = valor_historico(pokemon, pokemon.get("abilities", []),
                                 "past_abilities", "abilities")
    visibles = [x for x in habilidades if x.get("ability") and not x.get("is_hidden", False)]
    return ", ".join(nombre_habilidad(x["ability"]["name"]) for x in visibles) or "No disponible"


def detallar_evolucion(detalle):
    if not detalle:
        return "Sin requisito especificado"
    modo = (detalle.get("trigger") or {}).get("name", "")
    if modo == "trade":
        objeto = detalle.get("held_item")
        return "Intercambio" + (f" con {nombre_habilidad(objeto['name'])}" if objeto else "")
    if modo == "use-item":
        item = (detalle.get("item") or {}).get("name", "")
        return PIEDRAS.get(item, nombre_habilidad(item) if item else "Piedra evolutiva")
    if modo == "level-up":
        nivel = detalle.get("min_level")
        if nivel:
            return f"Nivel {nivel}"
        if detalle.get("min_happiness"):
            return "Amistad"
        if detalle.get("known_move"):
            return "Nivel con movimiento especial"
        return "Subir de nivel"
    return nombre_habilidad(modo) if modo else "Sin requisito especificado"


def categoria_evolucion(metodo):
    if "Intercambio" in metodo:
        return "Intercambio"
    if "Piedra" in metodo:
        return "Piedra Evolutiva"
    if metodo.startswith("Nivel") or metodo == "Subir de nivel":
        return "Por Nivel"
    if metodo == "Amistad":
        return "Amistad"
    return "No evoluciona"


def describir_cadena(cadena, numero):
    """Resume ramas dentro de #001-151 y devuelve cómo se obtiene por evolución."""
    ramas = []
    entradas = {}
    salidas = {}

    def recorrer(nodo, camino, numeros):
        identificador = numero_especie(nodo["species"])
        if identificador > 151:
            for siguiente in nodo.get("evolves_to", []):
                recorrer(siguiente, [], [])
            return
        nombre = nombre_pokemon(nodo["species"]["name"])
        datos = nodo.get("evolution_details", [])
        metodo = detallar_evolucion(datos[0]) if datos else None
        if camino and metodo:
            entradas[identificador] = (numeros[-1], metodo)
        texto = nombre if not camino else f"{nombre} ({metodo or 'Sin requisito'})"
        nuevos = [*camino, texto]
        nuevos_numeros = [*numeros, identificador]
        siguientes = [h for h in nodo.get("evolves_to", []) if numero_especie(h["species"]) <= 151]
        if not siguientes:
            ramas.append((" → ".join(nuevos), nuevos_numeros))
        else:
            salidas[identificador] = detallar_evolucion((siguientes[0].get("evolution_details") or [{}])[0])
            for hijo in siguientes:
                recorrer(hijo, nuevos, nuevos_numeros)

    recorrer(cadena["chain"], [], [])
    relacionadas = [texto for texto, ids in ramas if numero in ids]
    linea = " / ".join(relacionadas) if relacionadas else "No evoluciona"
    if linea == nombre_pokemon(cadena["chain"]["species"]["name"]):
        linea = "No evoluciona"
    metodo = salidas.get(numero) or entradas.get(numero, (None, "No evoluciona"))[1]
    padre = entradas.get(numero)
    return linea, categoria_evolucion(metodo), padre


def nombre_lugar(cadena):
    nombre = cadena.lower()
    ruta = re.search(r"(?:kanto-)?route-(\d+)", nombre)
    if ruta:
        return f"Ruta {ruta.group(1)}"
    for clave, etiqueta in LUGARES.items():
        if clave in nombre:
            return etiqueta
    return "Zona PokéAPI: " + nombre.replace("-area", "").replace("-", " ")


def obtener_ubicacion(numero, encuentros, padre):
    """Separa lugar y forma de obtención; nunca usa encuentros de Verde Hoja."""
    if numero in EXCLUSIVOS_VERDE_HOJA:
        return "No disponible para captura en Rojo Fuego", "Intercambio desde Verde Hoja", "Exclusividad: verificar en guía de Rojo Fuego"
    if numero in ESPECIALES:
        lugar, metodo = ESPECIALES[numero]
        return lugar, metodo, "Obtención especial: verificar en guía de Rojo Fuego"

    zonas = []
    for zona in encuentros:
        registros = [v for v in zona.get("version_details", [])
                     if v.get("version", {}).get("name") == "firered"]
        if registros:
            probabilidad = max(v.get("max_chance", 0) for v in registros)
            zonas.append((probabilidad, zona["location_area"]["name"]))
    if zonas:
        mejor = sorted(zonas, key=lambda x: (-x[0], x[1]))[0][1]
        return nombre_lugar(mejor), "Captura salvaje", "Encuentro confirmado en PokéAPI (firered)"
    if padre:
        previo, metodo = padre
        return f"Evolución de {nombre_pokemon_por_numero(previo)}", f"Evolución: {metodo}", "Derivado de cadena evolutiva"
    return "Sin ubicación confirmada en Rojo Fuego", "Intercambio o evento por verificar", "Pendiente de validación"


# Nombres por número para que el método no dependa de consultas adicionales.
NOMBRES_NUMERO = {}


def nombre_pokemon_por_numero(numero):
    return NOMBRES_NUMERO.get(numero, f"Pokémon #{numero:03d}")


def descargar_desde_api(progreso=None):
    """Construye la base completa; solo guarda CSV si terminaron las 151 especies."""
    registros = []
    cache_cadenas = {}
    # Primero cargamos los nombres usados al describir la evolución.
    for numero in range(1, 152):
        dato = pedir_json(f"pokemon/{numero}")
        especie = pedir_json(f"pokemon-species/{numero}")
        NOMBRES_NUMERO[numero] = nombre_pokemon(dato["name"])
        cadena_url = especie["evolution_chain"]["url"]
        if cadena_url not in cache_cadenas:
            cache_cadenas[cadena_url] = pedir_json(cadena_url)
        encuentros = pedir_json(f"pokemon/{numero}/encounters")
        linea, categoria, padre = describir_cadena(cache_cadenas[cadena_url], numero)
        tipos = extraer_tipos(dato)
        tipo_1, icono_1 = tipos[0]
        tipo_2, icono_2 = tipos[1] if len(tipos) > 1 else ("Sin tipo secundario", "")
        lugar, metodo, estado = obtener_ubicacion(numero, encuentros, padre)
        registros.append({
            "Nro_Pokedex": numero,
            "Pokemon": NOMBRES_NUMERO[numero],
            "Tipo": " / ".join(x[0] for x in tipos),
            "Tipo_1": tipo_1, "Tipo_2": tipo_2,
            "Habilidades_Principales": extraer_habilidades(dato),
            "Evoluciones_y_Metodo": linea,
            "Categoria_Evolucion": categoria,
            "Ubicacion_Principal": lugar,
            "Metodo_Obtencion": metodo,
            "Estado_Ubicacion": estado,
            "Altura_m": dato["height"] / 10,
            "Peso_kg": dato["weight"] / 10,
            "Sprite_URL": f"{SPRITES}/pokemon/versions/generation-iii/firered-leafgreen/{numero}.png",
            "Icono_Pokemon_URL": f"{SPRITES}/pokemon/versions/generation-iii/icons/{numero}.png",
            "Tipo_1_Icono_URL": icono_1,
            "Tipo_2_Icono_URL": icono_2,
            "Fuente_API": f"{API}/pokemon/{numero}/",
            "Fuente_WikiDex": f"https://www.wikidex.net/wiki/{NOMBRES_NUMERO[numero].replace(' ', '_')}",
        })
        if progreso:
            progreso(numero)
    tabla = preparar_datos(pd.DataFrame(registros))
    temporal = CSV_FINAL.with_suffix(".tmp")
    tabla.to_csv(temporal, index=False, encoding="utf-8-sig")
    temporal.replace(CSV_FINAL)
    return tabla


def preparar_datos(df):
    """Comprueba que la tabla es reproducible y prepara sus variables."""
    datos = df.copy()
    obligatorias = ["Nro_Pokedex", "Pokemon", "Tipo", "Habilidades_Principales",
                   "Evoluciones_y_Metodo", "Ubicacion_Principal", "Metodo_Obtencion",
                   "Altura_m", "Peso_kg"]
    faltantes = [c for c in obligatorias if c not in datos.columns]
    if faltantes:
        raise ValueError("Faltan columnas del CSV: " + ", ".join(faltantes))

    # Identificador único y rango limitado a los 151 originales.
    datos["Nro_Pokedex"] = pd.to_numeric(datos["Nro_Pokedex"], errors="coerce")
    datos = datos.dropna(subset=["Nro_Pokedex"])
    datos = datos[datos["Nro_Pokedex"].between(1, 151)].copy()
    if datos["Nro_Pokedex"].duplicated().any():
        raise ValueError("Se encontraron Pokémon duplicados por número.")
    datos["Nro_Pokedex"] = datos["Nro_Pokedex"].astype(int)
    if len(datos) != 151 or set(datos["Nro_Pokedex"]) != set(range(1, 152)):
        raise ValueError(f"La Pokédex debe tener los 151 números; se encontraron {len(datos)}.")

    # La API entrega altura en decímetros y peso en hectogramos.
    # Las conversiones /10 se hacen al obtener los datos. Aquí comprobamos tipos.
    for columna in ["Altura_m", "Peso_kg"]:
        datos[columna] = pd.to_numeric(datos[columna], errors="coerce")
    if datos[["Altura_m", "Peso_kg"]].isna().any().any():
        raise ValueError("Hay pesos o alturas sin valor numérico.")
    if (datos["Altura_m"] <= 0).any() or (datos["Peso_kg"] < 0).any():
        raise ValueError("Hay unidades o medidas inválidas.")

    for columna in ["Pokemon", "Tipo", "Habilidades_Principales",
                    "Evoluciones_y_Metodo", "Ubicacion_Principal", "Metodo_Obtencion"]:
        datos[columna] = datos[columna].fillna("Sin dato verificado").astype(str)
    # Mostramos un texto sencillo cuando todavía no existe un lugar validado.
    datos["Ubicacion_Principal"] = datos["Ubicacion_Principal"].replace({
        "Pendiente de verificación con encuentros de PokéAPI": "Ubicación no especificada",
        "Sin ubicación confirmada en Rojo Fuego": "Ubicación no especificada",
        "Sin dato verificado": "Ubicación no especificada",
        "": "Ubicación no especificada",
    })
    datos["Metodo_Obtencion"] = datos["Metodo_Obtencion"].replace({
        "Por determinar (consultar PokéAPI)": "Método no especificado",
        "Sin dato verificado": "Método no especificado",
        "": "Método no especificado",
    })
    # Las habilidades del videojuego de generación III se separan de las
    # habilidades modernas. El archivo conserva las 151 correspondencias.
    habilidades = CARPETA / "habilidades_rojo_fuego_151.csv"
    if habilidades.exists():
        listado = pd.read_csv(habilidades, encoding="utf-8-sig")
        if len(listado) != 151 or listado["Nro_Pokedex"].duplicated().any() or set(listado["Nro_Pokedex"]) != set(range(1, 152)):
            raise ValueError("La tabla histórica de habilidades debe tener los 151 números únicos.")
        datos = datos.drop(columns=["Habilidades_Principales", "Estado_Habilidades"], errors="ignore")
        datos = datos.merge(
            listado[["Nro_Pokedex", "Habilidades_Principales", "Estado_Habilidades"]],
            on="Nro_Pokedex", how="left", validate="one_to_one"
        )
        if datos["Habilidades_Principales"].isna().any():
            raise ValueError("Quedaron Pokémon sin habilidades históricas.")

    descompuestos = datos["Tipo"].str.split(" / ", n=1, expand=True)
    datos["Tipo_1"] = descompuestos[0].fillna("Sin dato")
    datos["Tipo_2"] = descompuestos[1].fillna("Sin tipo secundario") if 1 in descompuestos else "Sin tipo secundario"
    datos["Cantidad_Tipos"] = 1 + (datos["Tipo_2"] != "Sin tipo secundario").astype(int)
    datos["Altura_y_Peso"] = datos.apply(
        lambda r: f'{r["Altura_m"]:.1f} m / {r["Peso_kg"]:.1f} kg', axis=1
    )
    for columna in ["Categoria_Evolucion", "Estado_Ubicacion", "Sprite_URL",
                    "Icono_Pokemon_URL", "Tipo_1_Icono_URL", "Tipo_2_Icono_URL",
                    "Fuente_API", "Fuente_WikiDex"]:
        if columna not in datos.columns:
            datos[columna] = "" if "URL" in columna else "Sin dato verificado"
        datos[columna] = datos[columna].fillna("").astype(str)
    if "IMC_Pokemon" in datos.columns:
        datos = datos.drop(columns=["IMC_Pokemon"])
    return datos.sort_values("Nro_Pokedex").reset_index(drop=True)


CSV_UBICACIONES = CARPETA / "ubicaciones_rojo_fuego_151.csv"


def aplicar_ubicaciones_wikidex(datos):
    """Cruza los 151 Pokémon por número con el archivo local de ubicaciones."""
    if not CSV_UBICACIONES.exists():
        raise FileNotFoundError(
            "Falta ubicaciones_rojo_fuego_151.csv junto a app.py; "
            "copia ese archivo desde la actualización."
        )
    ubicaciones = pd.read_csv(CSV_UBICACIONES, encoding="utf-8-sig")
    if len(ubicaciones) != 151 or ubicaciones["Nro_Pokedex"].duplicated().any():
        raise ValueError("La tabla de ubicaciones debe tener 151 números únicos.")
    if set(ubicaciones["Nro_Pokedex"]) != set(range(1, 152)):
        raise ValueError("Faltan números del 1 al 151 en las ubicaciones.")
    tabla = datos.drop(columns=["Ubicacion_Principal", "Metodo_Obtencion",
                                "Estado_Ubicacion", "Fuente_Ubicacion"], errors="ignore")
    tabla = tabla.merge(ubicaciones, on="Nro_Pokedex", how="left", validate="one_to_one")
    if tabla["Ubicacion_Principal"].isna().any():
        raise ValueError("Hay Pokémon sin información de obtención.")
    return tabla.sort_values("Nro_Pokedex").reset_index(drop=True)


CSV_REVISION = CARPETA / "pokemon_kanto_151_REVISADO.csv"
CSV_DEMO = CARPETA / "pokemon_kanto_151_DEMO.csv"


def cargar_datos():
    """Prioriza la base real; si falta, usa la DEMO marcada como provisional.

    Nunca llama a la API en el inicio: así funciona en redes universitarias cerradas.
    Para generar datos con PokéAPI se utiliza generar_csv.py por separado.
    """
    if CSV_FINAL.exists():
        datos = preparar_datos(pd.read_csv(CSV_FINAL, encoding="utf-8-sig"))
        datos = aplicar_ubicaciones_wikidex(datos)
        return datos, "CSV de PokéAPI + ubicaciones de WikiDex", False
    if CSV_REVISION.exists():
        datos = preparar_datos(pd.read_csv(CSV_REVISION, encoding="utf-8-sig"))
        datos = aplicar_ubicaciones_wikidex(datos)
        return datos, "CSV local revisado con fuentes históricas", True
    if CSV_DEMO.exists():
        datos = preparar_datos(pd.read_csv(CSV_DEMO, encoding="utf-8-sig"))
        datos = aplicar_ubicaciones_wikidex(datos)
        return datos, "CSV DEMO + ubicaciones de WikiDex", True
    raise FileNotFoundError("Falta pokemon_kanto_151_REVISADO.csv o pokemon_rojo_fuego_151.csv junto a app.py")
