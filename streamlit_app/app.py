# ============================================================
# streamlit_app/app.py
# Dashboard interactivo de e-commerce Colombia (2022–2023)
# ============================================================
#
# ARQUITECTURA DEL PROYECTO
# -------------------------
#   bigdata/01_generar_dataset.py  →  ecommerce.csv (300K filas)
#   bigdata/02_limpieza.py           →  ecommerce_limpio.parquet
#   bigdata/03_agregaciones.py       →  5 archivos agg_*.csv
#   streamlit_app/app.py  (ESTE)     →  gráficos + chat
#
# ESTRUCTURA DE ESTE ARCHIVO
# --------------------------
#   1. Configuración e imports
#   2. Estilos CSS y utilidades de formato
#   3. Carga de datos (pandas + caché)
#   4. renderizar_dashboard()  →  KPIs, gráficos Plotly, tablas
#   5. renderizar_chat()       →  asistente gratis u OpenAI
#   6. main()                  →  sidebar + enrutamiento
#
# Ejecución (desde la raíz del proyecto):
#   streamlit run streamlit_app/app.py
# ============================================================

# --- Librerías estándar ---
import json   # Parsear argumentos JSON del agente OpenAI
import os     # Rutas de archivos y variables de entorno
import sys    # Agregar la raíz del proyecto al path de Python

# --- Análisis y visualización ---
import pandas as pd          # Leer los CSV agregados
import plotly.express as px  # Gráficos interactivos (barras, torta, líneas)
import plotly.io as pio      # Configuración global de plantillas Plotly

# --- Interfaz web ---
import streamlit as st       # Framework del dashboard

# --- OpenAI (solo se usa en modo de pago opcional) ---
from dotenv import load_dotenv  # Leer OPENAI_API_KEY desde .env
from openai import OpenAI

# __file__ apunta a streamlit_app/app.py → subimos un nivel para llegar a la raíz
RAIZ_PROYECTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ_PROYECTO)  # Permite: from agente.agente import ...

from agente.agente import HERRAMIENTAS, PROMPT, SCHEMA_HERRAMIENTAS  # noqa: E402
from agente.agente_gratis import consultar_gratis  # noqa: E402

# Carga variables del archivo .env (API Key de OpenAI, si existe)
load_dotenv(os.path.join(RAIZ_PROYECTO, ".env"))

# ------------------------------------------------------------
# CONSTANTES Y ESTILO VISUAL
# ------------------------------------------------------------

# Ruta base donde PySpark guardó las agregaciones
CARPETA_DATOS = os.path.join(RAIZ_PROYECTO, "data")

# Archivos CSV esperados (salida de 03_agregaciones.py)
ARCHIVOS = {
    "categorias": "agg_categorias.csv",
    "ciudades": "agg_ciudades.csv",
    "pagos": "agg_pagos.csv",
    "mensual": "agg_mensual.csv",
    "estados": "agg_estados.csv",
}

# Paleta coherente para todos los gráficos Plotly
COLORES = px.colors.qualitative.Set2
PLANTILLA_GRAFICO = "plotly_white"

NOMBRES_MESES = {
    1: "Ene", 2: "Feb", 3: "Mar", 4: "Abr", 5: "May", 6: "Jun",
    7: "Jul", 8: "Ago", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dic",
}


# ------------------------------------------------------------
# ESTILOS CSS PERSONALIZADOS
# ------------------------------------------------------------

def aplicar_estilos() -> None:
    """Inyecta CSS para dar aspecto más profesional al dashboard."""
    st.markdown(
        """
        <style>
            /* Título principal del dashboard */
            .titulo-app {
                font-size: 2rem;
                font-weight: 700;
                color: #1e3a5f;
                margin-bottom: 0.2rem;
            }
            /* Subtítulo descriptivo */
            .subtitulo-app {
                font-size: 1rem;
                color: #64748b;
                margin-bottom: 1.5rem;
            }
            /* Tarjetas de sección con borde suave */
            .bloque-seccion {
                background: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 10px;
                padding: 1rem 1.25rem;
                margin-bottom: 1rem;
            }
            /* Reducir padding superior de Streamlit */
            .block-container {
                padding-top: 1.5rem;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------
# UTILIDADES DE FORMATO
# ------------------------------------------------------------

def formato_moneda(valor: float) -> str:
    """Convierte un número a texto tipo '$1.234.567'."""
    return f"${valor:,.0f}"


def formato_numero(valor: float) -> str:
    """Formatea enteros grandes con separador de miles."""
    return f"{int(valor):,}"


def estilo_plotly(fig):
    """Aplica diseño uniforme a cualquier figura Plotly."""
    fig.update_layout(
        template=PLANTILLA_GRAFICO,
        font=dict(family="Inter, sans-serif", size=13, color="#334155"),
        margin=dict(l=40, r=40, t=60, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hovermode="x unified",
    )
    return fig


# ------------------------------------------------------------
# CARGA DE DATOS (con caché para no releer en cada interacción)
# ------------------------------------------------------------

@st.cache_data(show_spinner="Cargando datos agregados...")
def cargar_datos() -> dict[str, pd.DataFrame]:
    """
    Lee los 5 CSV generados por 03_agregaciones.py.

    @st.cache_data guarda el resultado en memoria: Streamlit re-ejecuta
    el script en cada clic, pero NO vuelve a leer los CSV si ya los cargó.
    Eso hace la app mucho más rápida.

    Returns:
        dict con DataFrames: categorias, ciudades, pagos, mensual, estados.
        Clave especial '_faltantes': lista de archivos no encontrados.
    """
    datos = {}
    faltantes = []

    for clave, nombre_archivo in ARCHIVOS.items():
        ruta = os.path.join(CARPETA_DATOS, nombre_archivo)
        if os.path.exists(ruta):
            datos[clave] = pd.read_csv(ruta)
        else:
            # DataFrame vacío para no romper la app si falta un archivo
            datos[clave] = pd.DataFrame()
            faltantes.append(nombre_archivo)

    datos["_faltantes"] = faltantes
    return datos


def calcular_kpis(df_cat: pd.DataFrame) -> dict:
    """
    Calcula las 4 métricas globales del dashboard.

    Fuente: agg_categorias.csv (sumando todas las categorías).

    Nota sobre calificación:
        No usamos un promedio simple de calificacion_promedio porque
        cada categoría tiene distinto volumen. Usamos PROMEDIO PONDERADO:
        sum(calificacion × órdenes) / total_órdenes
    """
    total_ordenes = int(df_cat["total_ordenes"].sum())
    ingreso_total = float(df_cat["ingreso_total"].sum())
    ticket_promedio = ingreso_total / total_ordenes if total_ordenes else 0

    calificacion_promedio = (
        (df_cat["calificacion_promedio"] * df_cat["total_ordenes"]).sum()
        / total_ordenes
        if total_ordenes
        else 0
    )

    return {
        "total_ordenes": total_ordenes,
        "ingreso_total": ingreso_total,
        "ticket_promedio": ticket_promedio,
        "calificacion_promedio": calificacion_promedio,
    }


# ------------------------------------------------------------
# SECCIÓN 1: DASHBOARD
# ------------------------------------------------------------

def renderizar_dashboard(datos: dict) -> None:
    """
    SECCIÓN 1 — Dashboard principal.

    Recibe el diccionario de DataFrames y dibuja:
      a) 4 KPIs con st.metric
      b) Barras horizontales por categoría
      c) Torta (donut) de métodos de pago
      d) Línea de órdenes mensuales
      e) Barras de ingresos + estados de envío
      f) Tabla interactiva de ciudades
    """

    # Extraemos cada tabla a una variable para código más legible
    df_cat = datos["categorias"]
    df_ciudades = datos["ciudades"]
    df_pagos = datos["pagos"]
    df_mensual = datos["mensual"]
    df_estados = datos["estados"]

    # --- Encabezado ---
    st.markdown('<p class="titulo-app">📊 Dashboard E-commerce Colombia</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="subtitulo-app">'
        "Análisis de ~300.000 órdenes (2022–2023) · Datos procesados con PySpark"
        "</p>",
        unsafe_allow_html=True,
    )

    # Panel colapsable: explica el origen de los datos para quien revisa el proyecto
    with st.expander("ℹ️ ¿De dónde vienen estos datos?", expanded=False):
        st.markdown(
            """
            **Pipeline de datos:**
            1. `01_generar_dataset.py` → genera `ecommerce.csv`
            2. `02_limpieza.py` → limpia nulos, calcula `total_venta`, guarda Parquet
            3. `03_agregaciones.py` → resume en 5 CSV (`agg_*.csv`)
            4. **Este dashboard** → visualiza esos resúmenes

            Los gráficos no procesan 300K filas en tiempo real; usan tablas
            pre-agregadas para ser rápidos y ligeros.
            """
        )

    if df_cat.empty:
        # Si no hay datos, mostramos instrucciones y salimos de la función
        st.error(
            "No se encontraron los archivos de agregación. "
            "Ejecuta primero el pipeline de Big Data:\n\n"
            "```\npython bigdata/01_generar_dataset.py\n"
            "python bigdata/02_limpieza.py\n"
            "python bigdata/03_agregaciones.py\n```"
        )
        return

    kpis = calcular_kpis(df_cat)

    # ── a) KPIs: 4 columnas iguales con st.columns(4) ──
    st.markdown("### Indicadores clave")
    st.caption("Resumen ejecutivo calculado a partir de todas las categorías de producto.")

    col1, col2, col3, col4 = st.columns(4)  # Divide el ancho en 4 partes
    with col1:
        st.metric("Total de órdenes", formato_numero(kpis["total_ordenes"]))
    with col2:
        st.metric("Ingreso total", formato_moneda(kpis["ingreso_total"]))
    with col3:
        st.metric("Ticket promedio", formato_moneda(kpis["ticket_promedio"]))
    with col4:
        st.metric(
            "Calificación promedio",
            f"{kpis['calificacion_promedio']:.2f} / 5",
        )

    st.divider()  # Línea separadora visual

    # ── b) + c) Dos gráficos lado a lado ──
    col_izq, col_der = st.columns(2)

    with col_izq:
        st.markdown("### Ingresos por categoría")
        st.caption("Suma de `total_venta` agrupada por tipo de producto.")

        # ascending=True → la categoría con MENOR ingreso queda abajo
        # y la mayor arriba (más natural en barras horizontales)
        df_cat_orden = df_cat.sort_values("ingreso_total", ascending=True)

        fig_cat = px.bar(
            df_cat_orden,
            x="ingreso_total",
            y="categoria",
            orientation="h",  # 'h' = horizontal
            color="categoria",
            color_discrete_sequence=COLORES,
            labels={
                "ingreso_total": "Ingreso total (COP)",
                "categoria": "Categoría",
            },
            # Etiqueta de texto sobre cada barra con formato moneda
            text=df_cat_orden["ingreso_total"].apply(formato_moneda),
        )
        fig_cat.update_traces(textposition="outside")
        fig_cat = estilo_plotly(fig_cat)
        fig_cat.update_layout(showlegend=False, height=420)
        st.plotly_chart(fig_cat, use_container_width=True)  # Ancho completo de la columna

    with col_der:
        st.markdown("### Métodos de pago")
        st.caption("Distribución porcentual del volumen de órdenes.")

        fig_pagos = px.pie(
            df_pagos,
            names="metodo_pago",   # Etiquetas de cada porción
            values="total_ordenes",  # Tamaño según número de órdenes
            color="metodo_pago",
            color_discrete_sequence=COLORES,
            hole=0.45,  # Agujero central → gráfico tipo 'donut'
            labels={"total_ordenes": "Órdenes", "metodo_pago": "Método"},
        )
        fig_pagos.update_traces(textposition="inside", textinfo="percent+label")
        fig_pagos = estilo_plotly(fig_pagos)
        fig_pagos.update_layout(height=420)
        st.plotly_chart(fig_pagos, use_container_width=True)

    # ── d) Línea temporal de órdenes por mes ──
    st.markdown("### Evolución mensual de órdenes")
    st.caption("Tendencia temporal: cada punto es un mes del periodo 2022–2023.")

    # Creamos columna 'periodo' legible: "2022-Ene", "2022-Feb", etc.
    df_mensual_plot = df_mensual.copy()
    df_mensual_plot["periodo"] = df_mensual_plot.apply(
        lambda r: f"{int(r['anio'])}-{NOMBRES_MESES[int(r['mes'])]}", axis=1
    )

    fig_mensual = px.line(
        df_mensual_plot,
        x="periodo",
        y="total_ordenes",
        markers=True,  # Puntos visibles en cada mes
        color_discrete_sequence=[COLORES[0]],
        labels={"periodo": "Mes", "total_ordenes": "Número de órdenes"},
    )
    fig_mensual = estilo_plotly(fig_mensual)
    fig_mensual.update_layout(height=400, xaxis_tickangle=-45)  # Rota etiquetas del eje X
    st.plotly_chart(fig_mensual, use_container_width=True)

    # ── e) Segunda fila: ingresos mensuales + estados de envío ──
    col_linea, col_estados = st.columns([3, 2])  # Proporción 60/40 del ancho

    with col_linea:
        st.markdown("### Ingresos mensuales")
        st.caption("Ingreso total facturado en cada mes del periodo.")

        fig_ingresos = px.bar(
            df_mensual_plot,
            x="periodo",
            y="ingreso_total",
            color_discrete_sequence=[COLORES[1]],
            labels={"periodo": "Mes", "ingreso_total": "Ingreso (COP)"},
        )
        fig_ingresos = estilo_plotly(fig_ingresos)
        fig_ingresos.update_layout(height=380, xaxis_tickangle=-45)
        st.plotly_chart(fig_ingresos, use_container_width=True)

    with col_estados:
        st.markdown("### Estados de envío")
        st.caption("Volumen de órdenes según el estado logístico.")

        fig_estados = px.bar(
            df_estados.sort_values("total_ordenes", ascending=True),
            x="total_ordenes",
            y="estado_envio",
            orientation="h",
            color="estado_envio",
            color_discrete_sequence=COLORES,
            labels={"total_ordenes": "Órdenes", "estado_envio": "Estado"},
        )
        fig_estados = estilo_plotly(fig_estados)
        fig_estados.update_layout(showlegend=False, height=380)
        st.plotly_chart(fig_estados, use_container_width=True)

    # ── f) Tabla interactiva: top ciudades ──
    st.markdown("### Top ciudades por ingreso")
    st.caption("Ciudades con más de 500 órdenes (filtro aplicado en PySpark).")

    # Copia para no modificar el DataFrame original
    df_ciudades_vista = df_ciudades.copy()
    # Columnas formateadas solo para mostrar (más legibles que números crudos)
    df_ciudades_vista["ingreso_total_fmt"] = df_ciudades_vista["ingreso_total"].apply(formato_moneda)
    df_ciudades_vista["ticket_promedio_fmt"] = df_ciudades_vista["ticket_promedio"].apply(formato_moneda)
    df_ciudades_vista["calificacion_promedio"] = df_ciudades_vista["calificacion_promedio"].round(2)

    st.dataframe(
        df_ciudades_vista[
            [
                "ciudad",
                "departamento",
                "total_ordenes",
                "ingreso_total_fmt",
                "ticket_promedio_fmt",
                "calificacion_promedio",
            ]
        ].rename(
            columns={
                "ciudad": "Ciudad",
                "departamento": "Departamento",
                "total_ordenes": "Órdenes",
                "ingreso_total_fmt": "Ingreso total",
                "ticket_promedio_fmt": "Ticket promedio",
                "calificacion_promedio": "Calificación",
            }
        ),
        use_container_width=True,
        hide_index=True,  # Oculta la columna de índice 0,1,2...
    )


# ------------------------------------------------------------
# SECCIÓN 2: CHAT CON AGENTE DE IA
# ------------------------------------------------------------

def consultar_agente(pregunta: str, historial: list, api_key: str) -> tuple[str, list]:
    """
    MODO OPENAI (de pago) — envía la pregunta a GPT-4o-mini.

    Flujo del agente con herramientas (function calling):
      1. Usuario pregunta → se agrega al historial
      2. OpenAI decide si responder directo o llamar una herramienta
      3. Si llama herramienta → ejecutamos HERRAMIENTAS[nombre](args)
      4. Resultado vuelve a OpenAI → genera respuesta final en lenguaje natural

    El bucle for (máx. 10) permite encadenar varias consultas internas.
    """
    client = OpenAI(api_key=api_key)
    historial.append({"role": "user", "content": pregunta})

    for _ in range(10):
        respuesta = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": PROMPT}] + historial,
            tools=SCHEMA_HERRAMIENTAS,  # Define qué funciones puede llamar el modelo
            tool_choice="auto",         # El modelo decide cuándo usar herramientas
            temperature=0,              # 0 = respuestas más deterministas y precisas
        )
        msg = respuesta.choices[0].message
        historial.append(msg)

        # Si no hay tool_calls, el modelo ya tiene la respuesta final
        if not msg.tool_calls:
            return msg.content or "No pude generar una respuesta.", historial

        # Ejecutar cada herramienta que pidió el modelo
        for llamada in msg.tool_calls:
            nombre = llamada.function.name
            args = json.loads(llamada.function.arguments)  # JSON → dict de Python
            try:
                resultado = str(HERRAMIENTAS[nombre](**args))
            except Exception as error:
                resultado = f"Error al consultar datos: {error}"
            # Devolvemos el resultado al historial para que OpenAI lo interprete
            historial.append({
                "role": "tool",
                "tool_call_id": llamada.id,
                "content": resultado,
            })

    return "Se alcanzó el límite de consultas internas. Intenta reformular la pregunta.", historial


def obtener_api_key() -> str:
    """
    Obtiene la API Key de OpenAI para el modo de pago.

    Orden de búsqueda:
      1. Variable de entorno OPENAI_API_KEY (desde .env)
      2. Campo de texto manual en la interfaz

    Valida que la key empiece con 'sk-' (formato real de OpenAI).
    """
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()

    if not api_key:
        api_key = st.text_input(
            "OpenAI API Key",
            type="password",
            placeholder="sk-proj-...",
            help="Crea el archivo .env en la raíz del proyecto o pega aquí tu key real.",
        )
        api_key = (api_key or "").strip()

    if api_key and not api_key.startswith("sk-"):
        st.error(
            "La API Key no es válida. Debe empezar por `sk-` "
            "(no escribas el nombre de la variable `OPENAI_API_KEY`)."
        )
        return ""

    return api_key


def renderizar_chat() -> None:
    """
    SECCIÓN 2 — Chat con asistente de datos.

    Dos modos disponibles:
      • Gratis: agente_gratis.py (palabras clave + CSV locales)
      • OpenAI: GPT-4o-mini con herramientas (requiere crédito)

    session_state:
      Streamlit re-ejecuta todo el script en cada interacción.
      session_state persiste datos entre ejecuciones (historial del chat).
    """

    st.markdown('<p class="titulo-app">🤖 Asistente de Análisis</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="subtitulo-app">'
        "Consulta tus datos de ventas en lenguaje natural — sin costo."
        "</p>",
        unsafe_allow_html=True,
    )

    # Selector de modo: gratis por defecto para no depender de OpenAI
    modo = st.radio(
        "Modo del asistente",
        options=["Gratis (recomendado)", "OpenAI (requiere crédito)"],
        horizontal=True,
        help="El modo gratis usa tus CSV locales. OpenAI requiere saldo en platform.openai.com.",
    )

    st.success(
        "**Modo gratis activo:** responde con los datos reales de tus CSV "
        "(`agg_*.csv`). No necesitas API Key ni pagar."
        if modo.startswith("Gratis")
        else "Modo OpenAI: necesitas API Key y crédito en tu cuenta."
    )

    st.info(
        "**Ejemplos:** "
        "«Resumen general» · «Top 5 ciudades» · «Métodos de pago» · "
        "«Electrónica» · «Evolución 2023» · «Estados de envío»"
    )

    api_key = ""
    if modo.startswith("OpenAI"):
        api_key = obtener_api_key()
        if os.environ.get("OPENAI_API_KEY", "").strip().startswith("sk-"):
            st.caption("✓ API Key cargada desde `.env`")

    # Inicializar historial solo la primera vez (evita borrarlo en cada rerun)
    if "mensajes_chat" not in st.session_state:
        st.session_state.mensajes_chat = []  # Lo que ve el usuario en pantalla

    if "historial_openai" not in st.session_state:
        st.session_state.historial_openai = []  # Formato interno para la API de OpenAI

    if st.button("🗑️ Limpiar conversación", type="secondary"):
        st.session_state.mensajes_chat = []
        st.session_state.historial_openai = []
        st.rerun()  # Fuerza recarga limpia de la interfaz

    # Dibujar todos los mensajes acumulados
    for mensaje in st.session_state.mensajes_chat:
        with st.chat_message(mensaje["role"]):  # role = "user" o "assistant"
            st.markdown(mensaje["content"])

    pregunta = st.chat_input("Escribe tu pregunta sobre las ventas...")

    if pregunta:
        if modo.startswith("OpenAI") and not api_key:
            st.warning("Ingresa tu API Key de OpenAI o cambia a modo Gratis.")
            return

        st.session_state.mensajes_chat.append({"role": "user", "content": pregunta})

        with st.spinner("Consultando datos..."):
            if modo.startswith("Gratis"):
                # Sin internet: analiza palabras clave y consulta CSV
                respuesta = consultar_gratis(pregunta)
            else:
                try:
                    respuesta, historial = consultar_agente(
                        pregunta,
                        st.session_state.historial_openai,
                        api_key,
                    )
                    st.session_state.historial_openai = historial
                except Exception as error:
                    respuesta = (
                        f"Error con OpenAI: {error}\n\n"
                        "💡 Cambia a **Modo Gratis** en la parte superior — funciona sin pagar."
                    )

        st.session_state.mensajes_chat.append({"role": "assistant", "content": respuesta})
        st.rerun()  # Redibuja la pantalla con la nueva respuesta


# ------------------------------------------------------------
# PUNTO DE ENTRADA PRINCIPAL
# ------------------------------------------------------------

def main() -> None:
    """
    Punto de entrada: configura la app y decide qué sección mostrar.

    Streamlit ejecuta main() cada vez que el usuario interactúa.
    La sidebar vive dentro de main() para que se redibuje junto al contenido.
    """

    # Debe ser la PRIMERA llamada a Streamlit del script
    st.set_page_config(
        page_title="E-commerce Colombia | Dashboard",
        page_icon="📊",
        layout="wide",              # Usa todo el ancho de pantalla
        initial_sidebar_state="expanded",
    )

    aplicar_estilos()                   # CSS personalizado
    pio.templates.default = PLANTILLA_GRAFICO  # Tema por defecto de Plotly

    # ── Barra lateral: navegación entre secciones ──
    with st.sidebar:
        st.image("https://img.icons8.com/fluency/96/online-store.png", width=72)
        st.title("E-commerce CO")
        st.caption("Visualización de Grandes Volúmenes de Datos")

        # radio = selector tipo botones; controla qué función renderizar abajo
        seccion = st.radio(
            "Navegación",
            options=["Dashboard", "Chat con IA"],
            index=0,
            label_visibility="collapsed",
        )

        st.divider()
        st.markdown("**Stack tecnológico**")
        st.markdown(
            "- PySpark (Big Data)\n"
            "- Pandas (CSV)\n"
            "- Plotly (gráficos)\n"
            "- Streamlit (UI)\n"
            "- OpenAI (agente opcional)"
        )

        st.divider()
        # Cargamos datos aquí para mostrar estado en la sidebar
        datos = cargar_datos()
        if datos["_faltantes"]:
            st.warning(f"Faltan {len(datos['_faltantes'])} archivos CSV.")
        else:
            st.success("Datos cargados correctamente")

    # ── Área principal: según lo elegido en la sidebar ──
    if seccion == "Dashboard":
        renderizar_dashboard(datos)
    else:
        renderizar_chat()


# Solo ejecuta main() si corres: python streamlit_app/app.py
# Con streamlit run, Streamlit importa el módulo y ejecuta todo el script
if __name__ == "__main__":
    main()
