# ============================================================
# 03_agregaciones.py
# Calcula resumenes estadisticos y los guarda como CSV
#
# Ejecucion: python bigdata/03_agregaciones.py
# ============================================================

# ============================================================
# INSTRUCCIONES
# ============================================================
#
# En este archivo debes calcular 5 agregaciones y guardar
# cada una como CSV en la carpeta data/.
#
# Para guardar cada resultado como un solo CSV usa este patron:
#
#   import glob, shutil
#   resultado.coalesce(1).write.mode("overwrite") \
#       .option("header","true").csv("data/tmp_nombre")
#   archivo = glob.glob("data/tmp_nombre/part-*.csv")[0]
#   shutil.move(archivo, "data/agg_nombre.csv")
#   shutil.rmtree("data/tmp_nombre")
#
# ------------------------------------------------------------
#
# AGREGACION 1: POR CATEGORIA → "data/agg_categorias.csv"
#   Calcular por categoria:
#   - total de ordenes
#   - total de unidades vendidas (suma de cantidad)
#   - ingreso total (suma de total_venta)
#   - ticket promedio (promedio de total_venta)
#   - calificacion promedio
#   - porcentaje de ordenes con descuento
#   Ordenar de mayor a menor por ingreso total
#
# AGREGACION 2: POR CIUDAD → "data/agg_ciudades.csv"
#   Calcular por ciudad y departamento:
#   - total de ordenes
#   - ingreso total
#   - ticket promedio
#   - calificacion promedio
#   Solo incluir ciudades con mas de 500 ordenes
#   Ordenar de mayor a menor por ingreso total
#
# AGREGACION 3: POR METODO DE PAGO → "data/agg_pagos.csv"
#   Calcular por metodo_pago:
#   - total de ordenes
#   - ingreso total
#   - porcentaje del total de ordenes
#   Ordenar de mayor a menor por total de ordenes
#
# AGREGACION 4: EVOLUCION MENSUAL → "data/agg_mensual.csv"
#   Calcular por anio y mes:
#   - total de ordenes
#   - ingreso total
#   - calificacion promedio
#   Agregar columna de variacion porcentual respecto al mes anterior
#   usando Window y lag()
#   Ordenar por anio y mes
#
# AGREGACION 5: POR ESTADO DE ENVIO → "data/agg_estados.csv"
#   Calcular por estado_envio:
#   - total de ordenes
#   - ingreso total
#   - calificacion promedio
#   Ordenar de mayor a menor por total de ordenes
#
# ============================================================

import os
import glob
import shutil
from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F

# ------------------------------------------------------------
# INICIAR SPARK Y LEER EL PARQUET
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# spark = ...
# df = spark.read.parquet("data/ecommerce_limpio.parquet")
# df.cache()
# print("Filas:", df.count())


# ------------------------------------------------------------
# AGREGACION 1: POR CATEGORIA
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# categorias = df.groupBy("categoria").agg( ... )


# ------------------------------------------------------------
# AGREGACION 2: POR CIUDAD
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# ciudades = df.groupBy("ciudad", "departamento").agg( ... )


# ------------------------------------------------------------
# AGREGACION 3: POR METODO DE PAGO
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# pagos = df.groupBy("metodo_pago").agg( ... )


# ------------------------------------------------------------
# AGREGACION 4: EVOLUCION MENSUAL
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# ventana = Window.orderBy("anio", "mes")
# mensual = df.groupBy("anio", "mes").agg( ... )
# mensual = mensual.withColumn("variacion_pct", F.lag(...).over(ventana))


# ------------------------------------------------------------
# AGREGACION 5: POR ESTADO DE ENVIO
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# estados = df.groupBy("estado_envio").agg( ... )


# ------------------------------------------------------------
# GUARDAR TODOS LOS RESULTADOS
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# (usar el patron coalesce/glob/shutil de las instrucciones)


# ------------------------------------------------------------
# CERRAR SPARK
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# spark.stop()
