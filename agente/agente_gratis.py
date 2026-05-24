# ============================================================
# agente/agente_gratis.py
# Asistente GRATUITO — consulta datos sin OpenAI ni internet
# ============================================================
#
# ¿QUÉ HACE ESTE ARCHIVO?
# -----------------------
# Cuando el usuario escribe una pregunta en el chat de Streamlit,
# este módulo la analiza buscando PALABRAS CLAVE en español y
# llama a las mismas funciones de consulta que usa agente.py.
#
# FLUJO:
#   Pregunta del usuario
#        ↓
#   _normalizar()  →  quita tildes, pasa a minúsculas
#        ↓
#   Detectar tema  →  resumen / ciudades / pagos / etc.
#        ↓
#   HERRAMIENTAS[...]()  →  lee agg_*.csv y devuelve texto
#
# VENTAJA: $0 de costo, no requiere API Key.
# LIMITACIÓN: no entiende preguntas muy complejas o ambiguas
#             (para eso existiría el modo OpenAI de pago).
# ============================================================

import re
import unicodedata

# Reutilizamos las funciones de consulta ya definidas en agente.py
from agente.agente import HERRAMIENTAS

# Nombres de categoría en minúsculas (para buscar en el texto del usuario)
CATEGORIAS = [
    "electronica", "ropa", "hogar", "deportes", "libros", "belleza", "juguetes",
]

# Mapeo: texto normalizado → nombre exacto en el CSV (agg_categorias.csv)
CATEGORIAS_DISPLAY = {
    "electronica": "Electronica",
    "ropa": "Ropa",
    "hogar": "Hogar",
    "deportes": "Deportes",
    "libros": "Libros",
    "belleza": "Belleza",
    "juguetes": "Juguetes",
}


def _normalizar(texto: str) -> str:
    """
    Prepara el texto para compararlo con palabras clave.

    Ejemplo: 'Electrónica' → 'electronica'
    Así el usuario puede escribir con o sin tilde y funciona igual.
    """
    texto = texto.lower().strip()
    # NFD separa letras de tildes; filtramos categoría 'Mn' (marca non-spacing)
    return "".join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )


def _extraer_numero(texto: str, default: int = 5) -> int:
    """
    Busca un número en la pregunta para consultas tipo 'Top 5 ciudades'.

    Si no hay número, usa el valor por defecto (5).
    """
    match = re.search(r"\b(\d{1,2})\b", texto)
    return int(match.group(1)) if match else default


def _detectar_categoria(texto: str) -> str | None:
    """Devuelve el nombre de categoría si aparece en la pregunta."""
    for cat in CATEGORIAS:
        if cat in texto:
            return CATEGORIAS_DISPLAY[cat]
    return None


def _detectar_metrica(texto: str) -> str:
    """
    Decide por qué columna ordenar al comparar categorías.

    Devuelve el nombre de columna que espera comparar_categorias().
    """
    if any(p in texto for p in ("calificacion", "satisfaccion", "estrellas")):
        return "calificacion_promedio"
    if any(p in texto for p in ("ticket", "promedio", "compra")):
        return "ticket_promedio"
    if any(p in texto for p in ("orden", "pedido", "volumen", "cantidad")):
        return "total_ordenes"
    # Por defecto: ranking por ingresos
    return "ingreso_total"


def consultar_gratis(pregunta: str) -> str:
    """
    Punto de entrada del asistente gratuito.

    Recorre reglas en orden de prioridad: la primera coincidencia gana.
    Cada regla llama a una función de HERRAMIENTAS que lee un CSV.
    """
    t = _normalizar(pregunta)

    if not t:
        return "Escribe una pregunta sobre ventas, categorías, ciudades o pagos."

    # ── Resumen ejecutivo de todo el negocio ──
    if any(p in t for p in ("resumen", "general", "panorama", "overview", "global")):
        return HERRAMIENTAS["resumen_general"]()

    # ── Distribución de métodos de pago ──
    if any(p in t for p in ("pago", "pagos", "tarjeta", "pse", "nequi", "efectivo", "contraentrega")):
        return HERRAMIENTAS["metodos_de_pago"]()

    # ── Estados logísticos (entregado, cancelado, etc.) ──
    if any(p in t for p in ("envio", "entregado", "cancelado", "pendiente", "camino", "logistica")):
        return HERRAMIENTAS["estados_de_envio"]()

    # ── Serie temporal mes a mes ──
    if any(p in t for p in ("mensual", "mes", "evolucion", "tendencia", "temporal", "2022", "2023")):
        anio = 0  # 0 = todos los años
        if "2022" in t:
            anio = 2022
        elif "2023" in t:
            anio = 2023
        return HERRAMIENTAS["evolucion_mensual"](anio)

    # ── Ranking de ciudades por ingreso ──
    if any(p in t for p in ("ciudad", "ciudades", "bogota", "medellin", "cali", "region", "geograf")):
        n = _extraer_numero(t, default=5)
        return HERRAMIENTAS["ventas_por_ciudad"](n)

    # ── Estadísticas de UNA categoría específica ──
    categoria = _detectar_categoria(t)
    if categoria:
        return HERRAMIENTAS["estadisticas_categoria"](categoria)

    # ── Comparar TODAS las categorías por una métrica ──
    if any(p in t for p in ("categoria", "categorias", "comparar", "ranking", "mejor", "top", "peor")):
        metrica = _detectar_metrica(t)
        return HERRAMIENTAS["comparar_categorias"](metrica)

    # ── Si nada coincidió, mostramos ejemplos de preguntas válidas ──
    return (
        "No identifiqué bien tu pregunta. Prueba con algo como:\n\n"
        "  • «Resumen general»\n"
        "  • «Top 5 ciudades»\n"
        "  • «Métodos de pago»\n"
        "  • «Estadísticas de Electrónica»\n"
        "  • «Comparar categorías por ingreso»\n"
        "  • «Evolución mensual 2023»\n"
        "  • «Estados de envío»"
    )
