# ============================================================
# 03_agregaciones.py
# Calcula resumenes estadisticos y los guarda como CSV
#
# Ejecucion: python bigdata/03_agregaciones.py
# ============================================================

# ============================================================
# INSTRUCCIONES

import os
import glob
import shutil
from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F
# ============================================================
#
# En este archivo debes calcular 5 agregaciones y guardar
# cada una como CSV en la carpeta data/.
#
# Para guardar cada resultado como un solo CSV usa este patron:
#
spark = SparkSession.builder \
    .appName("AgregacionesEcommerce") \
    .master("local[*]") \
    .config("spark.sql.shuffle.partitions", "8") \
    .getOrCreate()

df = spark.read.parquet("data/ecommerce_limpio.parquet")
df.cache()
print("================================================")
print("Filas en parquet:", df.count())
print("================================================")
#
# ------------------------------------------------------------
#
# AGREGACION 1: POR CATEGORIA → "data/agg_categorias.csv"
categorias = df.groupBy("categoria").agg(
    F.count("*").alias("total_ordenes"),
    F.sum("cantidad").alias("total_unidades"),
    F.sum("total_venta").alias("ingreso_total"),
    F.avg("total_venta").alias("ticket_promedio"),
    F.avg("calificacion").alias("calificacion_promedio"),
    (F.avg(
        F.when(F.col("descuento_pct") > 0, 1).otherwise(0)
    ) * 100).alias("pct_descuento")
).orderBy(F.desc("ingreso_total"))

categorias.show()
print("================================================")
print("Agregacion 1: Por categoria guardada correctamente")
print("================================================")
#
# AGREGACION 2: POR CIUDAD → "data/agg_ciudades.csv"
ciudades = df.groupBy("ciudad", "departamento").agg(
    F.count("*").alias("total_ordenes"),
    F.sum("total_venta").alias("ingreso_total"),
    F.avg("total_venta").alias("ticket_promedio"),
    F.avg("calificacion").alias("calificacion_promedio")
).filter(F.col("total_ordenes") > 500) \
 .orderBy(F.desc("ingreso_total"))
ciudades.show()
print("================================================")
print("Agregacion 2: Por ciudad guardada correctamente")
print("================================================")
#
# AGREGACION 3: POR METODO DE PAGO → "data/agg_pagos.csv"

total_ordenes_global = df.count()

pagos = df.groupBy("metodo_pago").agg(
    F.count("*").alias("total_ordenes"),
    F.sum("total_venta").alias("ingreso_total")
).withColumn(
    "pct_ordenes",
    F.col("total_ordenes") / total_ordenes_global * 100
).orderBy(F.desc("total_ordenes"))

pagos.show()
print("================================================")
print("Agregacion 3: Por metodo de pago guardada correctamente")
print("================================================")

# AGREGACION 4: EVOLUCION MENSUAL → "data/agg_mensual.csv"
ventana = Window.partitionBy("anio").orderBy("mes")

#   Calcular por anio y mes:
mensual = df.groupBy("anio", "mes").agg(
    F.count("*").alias("total_ordenes"),
    F.sum("total_venta").alias("ingreso_total"),
    F.avg("calificacion").alias("calificacion_promedio")
).orderBy("anio", "mes")

#   Agregar columna de variacion porcentual respecto al mes anterior
mensual = mensual.withColumn(
    "ingreso_anterior",
    F.lag("ingreso_total").over(ventana)
)

#   Agregar columna de variacion porcentual respecto al mes anterior
mensual = mensual.withColumn(
    "variacion_pct",
    F.when(
        F.col("ingreso_anterior").isNull(),
        None
    ).otherwise(
        (F.col("ingreso_total") - F.col("ingreso_anterior")) /
        F.col("ingreso_anterior") * 100
    )
).drop("ingreso_anterior")

mensual.show(30)

print("================================================")
print(mensual.toPandas().head(30))
print("Agregacion 4: Evolucion mensual guardada correctamente")
print("================================================")


estados = df.groupBy("estado_envio").agg(
    F.count("*").alias("total_ordenes"),
    F.sum("total_venta").alias("ingreso_total"),
    F.avg("calificacion").alias("calificacion_promedio")
).orderBy(F.desc("total_ordenes"))
estados.show()
print("================================================")
print("Agregacion 5: Por estado de envio guardada correctamente")
print("================================================")



def guardar_csv(resultado, nombre):
    tmp = f"data/tmp_{nombre}"
    resultado.coalesce(1).write.mode("overwrite") \
        .option("header", "true").csv(tmp)
    archivo = glob.glob(f"{tmp}/part-*.csv")[0]
    shutil.move(archivo, f"data/agg_{nombre}.csv")
    shutil.rmtree(tmp)
    print(f"OK → data/agg_{nombre}.csv")

guardar_csv(categorias, "categorias")
guardar_csv(ciudades, "ciudades")
guardar_csv(pagos, "pagos")
guardar_csv(mensual, "mensual")
guardar_csv(estados, "estados")

print("================================================")
print("Todos los agregados guardados correctamente")
print("================================================")

spark.stop()
print("================================================")
print("Spark cerrado correctamente")
print("================================================")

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
