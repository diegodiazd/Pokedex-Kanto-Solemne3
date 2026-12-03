"""Pokédex Analítica de Kanto - Taller de Programación II (USS)."""

from pathlib import Path
import base64
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from datos_pokemon import cargar_datos

CARPETA = Path(__file__).resolve().parent
LOGO = CARPETA / "imagenes" / "logo_pokedex_analitica_kanto.png"
ROJO = "#B82A34"
DORADO = "#C69C43"


@st.cache_data(show_spinner=False)
def obtener_datos(version_archivos):
    # La fecha de modificación permite actualizar el caché al reemplazar un CSV.
    return cargar_datos()


def aplicar_filtros(df, tipos, evolucion, metodo, rango):
    datos = df[df["Tipo_1"].isin(tipos)].copy()
    if evolucion != "Todas":
        datos = datos[datos["Categoria_Evolucion"] == evolucion]
    if metodo != "Todos":
        datos = datos[datos["Metodo_Obtencion"] == metodo]
    datos = datos[datos["Peso_kg"].between(rango[0], rango[1])]
    return datos


def mostrar_kpis(df):
    uno, dos, tres = st.columns(3)
    uno.metric("Pokémon filtrados", len(df))
    dos.metric("Peso promedio", f'{df["Peso_kg"].mean():.1f} kg')
    tres.metric("Altura promedio", f'{df["Altura_m"].mean():.2f} m')


def ruta_sprite(numero, icono=False):
    carpeta = "iconos" if icono else "pokemon"
    ruta = CARPETA / "imagenes" / carpeta / f"{numero}.png"
    if ruta.exists():
        return ruta
    if not icono:
        icono_wikidex = CARPETA / "imagenes" / "iconos" / f"{numero}.png"
        if icono_wikidex.exists():
            return icono_wikidex
    return None


def ruta_tipo(nombre):
    ruta = CARPETA / "imagenes" / "tipos" / f"{nombre}.png"
    return ruta if ruta.exists() else None


@st.cache_data(show_spinner=False)
def imagen_base64(ruta):
    if not ruta or not Path(ruta).exists():
        return ""
    contenido = Path(ruta).read_bytes()
    return "data:image/png;base64," + base64.b64encode(contenido).decode("ascii")


def mostrar_ficha(df):
    opciones = df["Nro_Pokedex"].tolist()
    nombres = dict(zip(df["Nro_Pokedex"], df["Pokemon"]))
    numero = st.selectbox("Selecciona un Pokémon", opciones,
                          format_func=lambda n: f"N.º {n:03d} - {nombres[n]}")
    fila = df.loc[df["Nro_Pokedex"] == numero].iloc[0]
    imagen, datos = st.columns([1, 3])
    with imagen:
        sprite = ruta_sprite(numero)
        url_respaldo = str(fila.get("Sprite_URL", ""))
        st.image(str(sprite) if sprite else (url_respaldo or str(CARPETA / "imagenes" / "sin_sprite.png")), width=160)
        if sprite is None:
            st.caption("Imagen por URL; ejecuta PREPARAR_IMAGENES.py para guardarla localmente.")
    with datos:
        st.subheader(f'{fila["Pokemon"]} - N.º {numero:03d}')
        tipo1, tipo2 = st.columns(2)
        with tipo1:
            st.write("Tipo principal")
            tipo = ruta_tipo(fila["Tipo_1"])
            if tipo:
                st.image(str(tipo), width=150)
            else:
                st.write(fila["Tipo_1"])
        with tipo2:
            if fila["Tipo_2"] != "Sin tipo secundario":
                st.write("Tipo secundario")
                tipo = ruta_tipo(fila["Tipo_2"])
                if tipo:
                    st.image(str(tipo), width=150)
                else:
                    st.write(fila["Tipo_2"])
        st.write(f'**Habilidades:** {fila["Habilidades_Principales"]}')
        st.write(f'**Evoluciones y método:** {fila["Evoluciones_y_Metodo"]}')
        st.write(f'**Ubicación principal:** {fila["Ubicacion_Principal"]}')
        st.write(f'**Método de obtención:** {fila["Metodo_Obtencion"]}')
        st.write(f'**Altura / peso:** {fila["Altura_y_Peso"]}')
    if fila["Fuente_WikiDex"]:
        st.link_button("Ver Pokémon en WikiDex", fila["Fuente_WikiDex"])


def generar_graficos(df):
    st.subheader("1. ¿Qué tipos principales predominan?")
    resumen = df["Tipo_1"].value_counts()
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(resumen.index, resumen.values, color=ROJO, label="Cantidad por tipo")
    ax.set_title("Pokémon según tipo principal")
    ax.set_xlabel("Tipo elemental")
    ax.set_ylabel("Cantidad de Pokémon")
    ax.tick_params(axis="x", rotation=45)
    ax.legend()
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.write(f'Predomina {resumen.idxmax()}, con {resumen.max()} Pokémon en la selección.')

    st.subheader("2. ¿Qué relación existe entre altura y peso?")
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.scatter(df["Altura_m"], df["Peso_kg"], color=ROJO, alpha=0.75,
               label="Pokémon seleccionados")
    ax.set_title("Altura y peso de los Pokémon")
    ax.set_xlabel("Altura (m)")
    ax.set_ylabel("Peso (kg)")
    ax.legend()
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.write("Cada punto representa un Pokémon. Los más alejados destacan por sus dimensiones.")

    st.subheader("3. ¿Predominan los Pokémon de uno o de dos tipos?")
    conteo = df["Cantidad_Tipos"].value_counts().reindex([1, 2], fill_value=0)
    cantidades = [int(conteo[1]), int(conteo[2])]
    etiquetas = ["Un tipo", "Dos tipos"]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.pie(cantidades, labels=etiquetas, autopct="%1.1f%%",
           colors=[ROJO, DORADO], startangle=90)
    ax.set_title("Pokémon según cantidad de tipos elementales")
    ax.legend(etiquetas, title="Clasificación", loc="best")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.write(f"En la selección, {cantidades[0]} Pokémon tienen un tipo "
             f"y {cantidades[1]} tienen dos tipos.")


def mostrar_tabla(df):
    st.subheader("Tabla de los Pokémon filtrados")
    tabla = df[[
        "Nro_Pokedex", "Pokemon", "Tipo_1", "Tipo_2",
        "Habilidades_Principales", "Evoluciones_y_Metodo", "Categoria_Evolucion",
        "Ubicacion_Principal", "Metodo_Obtencion", "Estado_Ubicacion",
        "Altura_m", "Peso_kg", "Altura_y_Peso"
    ]].copy()
    tabla.insert(1, "Icono_Pokemon", [
        imagen_base64(str(ruta_sprite(n, True) or ruta_sprite(n)))
        if (ruta_sprite(n, True) or ruta_sprite(n)) else
        str(df.loc[df["Nro_Pokedex"] == n, "Icono_Pokemon_URL"].iloc[0])
        for n in tabla["Nro_Pokedex"]
    ])
    tabla.insert(4, "Icono_Tipo_1", [imagen_base64(str(ruta_tipo(t) or "")) for t in tabla["Tipo_1"]])
    tabla.insert(6, "Icono_Tipo_2", [imagen_base64(str(ruta_tipo(t) or "")) for t in tabla["Tipo_2"]])
    st.dataframe(tabla, hide_index=True, width="stretch", row_height=52,
                 column_config={
                   "Icono_Pokemon": st.column_config.ImageColumn("Sprite"),
                   "Icono_Tipo_1": st.column_config.ImageColumn("Tipo 1"),
                   "Icono_Tipo_2": st.column_config.ImageColumn("Tipo 2"),
                 })
    st.download_button("Descargar CSV filtrado", df.to_csv(index=False).encode("utf-8-sig"),
                       file_name="pokemon_kanto_filtrados.csv", mime="text/csv")
    with st.expander("Datos y preparación"):
        st.write("Un registro por Pokémon. Se revisan los duplicados, los 151 números "
                 "y las variables numéricas. La altura se expresa en metros y el peso "
                 "en kilogramos. Los filtros afectan también a esta tabla.")
        st.dataframe(df[["Nro_Pokedex", "Pokemon", "Tipo", "Altura_m", "Peso_kg", "Cantidad_Tipos"]])


def main():
    st.set_page_config(page_title="Pokédex Kanto - Rojo Fuego", page_icon="🔴", layout="wide")
    st.image(str(LOGO), width=650)
    st.caption("151 Pokémon originales · Taller de Programación II · USS")
    st.write("Explora las fichas, compara tipos, tamaños y métodos evolutivos.")
    st.link_button("Consultar la Pokédex de Kanto en WikiDex",
                   "https://www.wikidex.net/wiki/Lista_de_Pok%C3%A9mon_seg%C3%BAn_la_Pok%C3%A9dex_de_Kanto")
    # Si se cambia un CSV, invalidamos la copia anterior de st.cache_data.
    archivos = ["pokemon_rojo_fuego_151.csv", "pokemon_kanto_151_REVISADO.csv",
                "pokemon_kanto_151_DEMO.csv", "habilidades_rojo_fuego_151.csv",
                "ubicaciones_rojo_fuego_151.csv"]
    version = tuple((nombre, (CARPETA / nombre).stat().st_mtime_ns
                     if (CARPETA / nombre).exists() else 0) for nombre in archivos)
    try:
        df, fuente, es_demo = obtener_datos(version)
    except (ValueError, KeyError, OSError) as error:
        st.error(f"No se pudo leer el CSV: {error}")
        st.stop()
    if es_demo:
        st.caption(
            "Datos: Base local de 151 Pokémon de Kanto. "
            "Las ubicaciones y habilidades requirieron revisión manual adicional "
            "con fuentes de referencia. Las medidas de altura y peso "
            "están pendientes de validación completa."
        )
    else:
        st.success(f"{len(df)} Pokémon cargados correctamente.")
        pendientes = df["Estado_Ubicacion"].str.contains("Pendiente|verificar|Sin ubicación", case=False).sum()
        if pendientes:
            st.warning(f"Hay {pendientes} ubicaciones que requieren revisión adicional.")
    st.sidebar.header("Filtros de Kanto")
    tipos = sorted(df["Tipo_1"].unique().tolist())
    seleccion = st.sidebar.multiselect("Tipo principal", tipos, default=tipos)
    categoria = st.sidebar.selectbox("Categoría de evolución", ["Todas"] + sorted(df["Categoria_Evolucion"].unique()))
    metodo = st.sidebar.selectbox("Método de obtención", ["Todos"] + sorted(df["Metodo_Obtencion"].unique()))
    minimo, maximo = float(df["Peso_kg"].min()), float(df["Peso_kg"].max())
    rango = st.sidebar.slider("Rango de peso (kg)", minimo, maximo, (minimo, maximo), step=0.1)
    filtrados = aplicar_filtros(df, seleccion, categoria, metodo, rango)
    st.sidebar.caption("Estos filtros afectan a todos los resultados.")
    st.caption(f"Mostrando {len(filtrados)} Pokémon con los filtros actuales.")
    if filtrados.empty:
        st.warning("No hay resultados con estos filtros. Amplía la selección.")
        with st.expander("Fuentes de datos y créditos"):
            st.write("**Datos y características:** PokéAPI — https://pokeapi.co/")
            st.write("**Ubicaciones (versión Rojo Fuego):** "
                     "https://www.wikidex.net/wiki/Lista_de_localizaciones_de_Pok%C3%A9mon_de_Rojo_Fuego_y_Verde_Hoja/Primera_generaci%C3%B3n")
            st.write("**Pokédex e iconos:** WikiDex — "
                     "https://www.wikidex.net/wiki/Lista_de_Pok%C3%A9mon_seg%C3%BAn_la_Pok%C3%A9dex_de_Kanto")
        return
    mostrar_kpis(filtrados)
    ficha, graficos, tabla = st.tabs(["Ficha Pokédex", "Gráficos", "Tabla de datos"])
    with ficha:
        mostrar_ficha(filtrados)
    with graficos:
        generar_graficos(filtrados)
    with tabla:
        mostrar_tabla(filtrados)
    with st.expander("Fuentes de datos y créditos"):
        st.write("**Datos y características:** PokéAPI — https://pokeapi.co/")
        st.write("**Ubicaciones (versión Rojo Fuego):** "
                 "https://www.wikidex.net/wiki/Lista_de_localizaciones_de_Pok%C3%A9mon_de_Rojo_Fuego_y_Verde_Hoja/Primera_generaci%C3%B3n")
        st.write("**Pokédex e iconos:** WikiDex — "
                 "https://www.wikidex.net/wiki/Lista_de_Pok%C3%A9mon_seg%C3%BAn_la_Pok%C3%A9dex_de_Kanto")
        st.caption("Los iconos descargados se guardan en la carpeta imagenes/ del proyecto.")


if __name__ == "__main__":
    main()
