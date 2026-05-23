# ============================================================
# 02_limpieza.py
# Lee el CSV con PySpark y aplica limpieza de datos
#
# Ejecucion: python bigdata/02_limpieza.py
# ============================================================

# ============================================================
# INSTRUCCIONES
# ============================================================
#
# En este archivo debes:
#
# 1. INICIAR SPARK
#    Crear una SparkSession con:
#    - appName: el nombre que quieras
#    - master: "local[*]"
#    - shuffle.partitions: "8"
#
# 2. LEER EL CSV
#    Leer el archivo "data/ecommerce.csv" con:
#    - header: true
#    - inferSchema: true
#
# 3. EXPLORAR LOS DATOS
#    Mostrar:
#    - El esquema (tipos de datos de cada columna)
#    - Las primeras 5 filas
#    - El total de filas
#
# 4. RELLENAR NULOS
#    - calificacion → rellenar con el promedio
#    - descuento_pct → rellenar con 0
#
# 5. LIMPIAR DATOS INVALIDOS
#    - Eliminar filas donde precio_unitario <= 0
#    - Eliminar filas donde cantidad <= 0
#
# 6. CREAR COLUMNAS NUEVAS
#    - total_venta = precio_unitario * cantidad * (1 - descuento_pct/100)
#    - tiene_descuento = 1 si descuento_pct > 0, sino 0
#    - anio = año extraido de la fecha
#    - mes  = mes extraido de la fecha
#    - hora = hora extraida de la fecha
#    - ruta = concat de ciudad + ">" + departamento
#
# 7. GUARDAR COMO PARQUET
#    Guardar en "data/ecommerce_limpio.parquet"
#
# 8. CERRAR SPARK
#    spark.stop()
#
# ============================================================

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType

# ------------------------------------------------------------
# PASO 1: INICIAR SPARK
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# spark = SparkSession.builder \
#     ...


# ------------------------------------------------------------
# PASO 2: LEER EL CSV
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# df = spark.read \
#     ...


# ------------------------------------------------------------
# PASO 3: EXPLORAR LOS DATOS
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# df.printSchema()
# df.show(5)
# print("Total filas:", ...)


# ------------------------------------------------------------
# PASO 4: RELLENAR NULOS
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# promedio_calificacion = ...
# df = df.fillna({ ... })


# ------------------------------------------------------------
# PASO 5: ELIMINAR FILAS INVALIDAS
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# df = df.filter( ... )


# ------------------------------------------------------------
# PASO 6: CREAR COLUMNAS NUEVAS
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# df = df.withColumn("total_venta", ...)
# df = df.withColumn("tiene_descuento", ...)
# df = df.withColumn("anio", F.year( ... ))
# df = df.withColumn("mes",  F.month( ... ))
# df = df.withColumn("hora", F.hour( ... ))


# ------------------------------------------------------------
# PASO 7: GUARDAR COMO PARQUET
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# df.write \
#     .mode("overwrite") \
#     .parquet("data/ecommerce_limpio.parquet")


# ------------------------------------------------------------
# PASO 8: CERRAR SPARK
# ------------------------------------------------------------

# PON TU CÓDIGO AQUÍ
# ------------------
# spark.stop()
