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
# Importamos las librerias de PySpark
from pyspark.sql import SparkSession    # para iniciar el motor de Spark
from pyspark.sql import functions as F  # funciones para transformar columnas
from pyspark.sql.types import IntegerType  # tipo de dato entero

#
# 1. INICIAR SPARK

spark = SparkSession.builder \
.appName("LimpiezaEcommerce") \
.master("local[*]") \
.config("spark.sql.shuffle.partitions", "8") \
.config("spark.driver.memory", "2g") \
.getOrCreate()

print("================================================")
print("Spark iniciado, version:", spark.version)
print("================================================")

# 2. LEER EL CSV

df = spark.read \
    .option("header", True) \
    .option("inferSchema", True) \
    .csv("data/ecommerce.csv")
#
print("================================================")
print("archivo leido correctamente:", "data/ecommerce.csv")
print("================================================")

# 3. EXPLORAR LOS DATOS
#    Mostrar:
df.printSchema()
df.show(5)
print("Total filas:", df.count())
#
# 4. RELLENAR NULOS
promedio_calificacion = df.select(F.avg("calificacion")).collect()[0][0]
df = df.fillna({
    "calificacion": promedio_calificacion,
    "descuento_pct": 0
})
print("================================================")
print("Nulos rellenados correctamente")
print("================================================")

#
# 5. LIMPIAR DATOS INVALIDOS
df = df.filter(
    (F.col("precio_unitario") > 0) &
    (F.col("cantidad") > 0)
)
print("================================================")
print("Datos invalidos eliminados correctamente")
print("================================================")

# 6. CREAR COLUMNAS NUEVAS
df = df.withColumn("fecha_ts", F.to_timestamp("fecha"))
df = df.withColumn(
    "total_venta",
    F.col("precio_unitario") * F.col("cantidad") * (1 - F.col("descuento_pct") / 100))

df = df.withColumn("anio", F.year("fecha_ts"))
df = df.withColumn("mes", F.month("fecha_ts"))
df = df.withColumn("hora", F.hour("fecha_ts"))

df = df.withColumn(
    "ruta",
    F.concat(F.col("ciudad"), F.lit(">"), F.col("departamento"))
)

print("================================================")
print("Columnas nuevas creadas correctamente")
print("nuevas columnas:", df.columns)
print("================================================")

# 7. GUARDAR COMO PARQUET
df.write \
    .mode("overwrite") \
    .parquet("data/ecommerce_limpio.parquet")
print("================================================")
print("Parquet guardado correctamente")
print("================================================")
#
# 8. CERRAR SPARK
spark.stop()
print("================================================")
print("Spark cerrado correctamente")
print("================================================")
#
# ============================================================

