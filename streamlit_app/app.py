# ============================================================
# streamlit_app/app.py
# Dashboard de e-commerce + chat con el agente
#
# Ejecucion: streamlit run streamlit_app/app.py
# ============================================================

# ============================================================
# INSTRUCCIONES
# ============================================================
#
# En este archivo debes construir una aplicacion de Streamlit
# con DOS secciones navegables desde el sidebar:
#
# SECCION 1: DASHBOARD
# --------------------
# Mostrar visualizaciones de los CSVs generados por Big Data.
# Debes incluir minimo:
#
#   a) 4 metricas globales en la parte superior (st.metric):
#      - Total de ordenes
#      - Ingreso total
#      - Ticket promedio
#      - Calificacion promedio
#
#   b) Grafico de barras con ingresos por categoria
#      Usar plotly express (px.bar)
#
#   c) Grafico de torta con distribucion de metodos de pago
#      Usar plotly express (px.pie)
#
#   d) Grafico de lineas con evolucion mensual de ordenes
#      Usar plotly express (px.line)
#
#   e) Tabla interactiva con el top de ciudades
#      Usar st.dataframe
#
# SECCION 2: CHAT CON EL AGENTE
# ------------------------------
# Crear un chat donde el usuario pueda hacerle preguntas
# al agente de IA. Debes incluir:
#
#   a) Campo para ingresar la API key si no esta en .env
#      Usar st.text_input con type="password"
#
#   b) Historial de mensajes que se mantiene entre preguntas
#      Usar st.session_state para guardar el historial
#
#   c) Campo de entrada para la pregunta del usuario
#      Usar st.chat_input
#
#   d) Mostrar los mensajes con st.chat_message
#
#   e) Boton para limpiar la conversacion
#      Usar st.button y st.rerun()
#
# ============================================================

import os
import sys
import json
import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ------------------------------------------------------------
# CONFIGURACION DE LA PAGINA
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# st.set_page_config( ... )


# ------------------------------------------------------------
# CARGAR LOS DATOS
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# @st.cache_data
# def cargar_datos():
#     ...


# ------------------------------------------------------------
# SIDEBAR
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# with st.sidebar:
#     seccion = st.radio(...)


# ------------------------------------------------------------
# SECCION 1: DASHBOARD
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# if seccion == "Dashboard":
#
#     # a) Metricas globales
#     col1, col2, col3, col4 = st.columns(4)
#     with col1:
#         st.metric(...)
#
#     # b) Grafico de barras por categoria
#     fig = px.bar(...)
#     st.plotly_chart(fig, use_container_width=True)
#
#     # c) Torta de metodos de pago
#     fig = px.pie(...)
#     st.plotly_chart(fig, use_container_width=True)
#
#     # d) Evolucion mensual
#     fig = px.line(...)
#     st.plotly_chart(fig, use_container_width=True)
#
#     # e) Tabla de ciudades
#     st.dataframe(...)


# ------------------------------------------------------------
# SECCION 2: CHAT CON EL AGENTE
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# elif seccion == "Chat con IA":
#
#     # API Key
#     api_key = os.environ.get("OPENAI_API_KEY", "")
#     if not api_key:
#         api_key = st.text_input("API Key:", type="password")
#
#     # Historial en session_state
#     if "mensajes" not in st.session_state:
#         st.session_state.mensajes = []
#
#     # Mostrar historial
#     for msg in st.session_state.mensajes:
#         with st.chat_message(msg["role"]):
#             st.write(msg["content"])
#
#     # Input del usuario
#     if pregunta := st.chat_input("Escribe tu pregunta..."):
#         ...
