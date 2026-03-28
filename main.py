import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from pymongo import MongoClient
import matplotlib.pyplot as plt
import seaborn as sns

# ======================================================
# 1. CONEXIÓN A MONGODB LOCAL
# ======================================================

client = MongoClient("mongodb://localhost:27017/")
db = client["Demo"]
collection = db["online_store"]

print("Conexión exitosa a MongoDB local")

# ======================================================
# 2. LIMPIAR LA COLECCIÓN (OPCIONAL)
# ======================================================
# Si quieres volver a generar los datos desde cero,
# deja esta línea activa.
# Si NO quieres borrar los datos previos, coméntala.

collection.delete_many({})
print("Colección limpia correctamente")

# ======================================================
# 3. GENERACIÓN DE DATOS ALEATORIOS
# ======================================================

categorias = ["Electrónica", "Ropa", "Hogar", "Deportes"]
metodos_pago = ["Tarjeta", "PayPal", "Transferencia", "Efectivo"]

comentarios = [
    "Entrega rápida y en buen estado",
    "El producto llegó con retraso",
    "Muy buena calidad, recomendado",
    "No era lo que esperaba",
    "Excelente servicio al cliente",
    "La compra fue sencilla y rápida",
    "Producto con buen empaque",
    "Volvería a comprar",
    "Tuve problemas con el pago",
    "Todo correcto en el pedido"
]

descripciones = [
    "Producto premium con materiales de alta calidad",
    "Artículo de uso diario con buen rendimiento",
    "Modelo económico con funciones básicas",
    "Versión actualizada con mejores características",
    "Producto popular entre los clientes",
    "Edición limitada con diseño exclusivo",
    "Ideal para uso doméstico",
    "Excelente relación calidad-precio",
    "Producto recomendado para principiantes",
    "Diseño moderno y funcional"
]

def fecha_aleatoria(inicio, fin):
    diferencia = fin - inicio
    dias_aleatorios = random.randint(0, diferencia.days)
    return inicio + timedelta(days=dias_aleatorios)

registros = []

fecha_inicio = datetime(2024, 1, 1)
fecha_fin = datetime(2025, 12, 31)

for i in range(5000):
    precio_unitario = round(random.uniform(50, 20000), 2)
    cantidad = random.randint(1, 10)
    descuento = round(random.uniform(0, 0.30), 2)
    subtotal = precio_unitario * cantidad
    total_venta = round(subtotal * (1 - descuento), 2)

    registro = {
        "id_cliente": f"CLI{str(random.randint(1, 1200)).zfill(4)}",
        "fecha_venta": fecha_aleatoria(fecha_inicio, fecha_fin),
        "precio_unitario": precio_unitario,
        "cantidad": cantidad,
        "descuento": descuento,
        "total_venta": total_venta,
        "categoria_producto": random.choice(categorias),
        "metodo_pago": random.choice(metodos_pago),
        "comentario_cliente": random.choice(comentarios),
        "descripcion_producto": random.choice(descripciones)
    }

    registros.append(registro)

# ======================================================
# 4. INSERTAR DATOS EN MONGODB
# ======================================================

collection.insert_many(registros)
print(f"Registros insertados: {collection.count_documents({})}")

# ======================================================
# 5. LEER DATOS DESDE MONGODB
# ======================================================

datos_mongo = list(collection.find({}, {"_id": 0}))
df = pd.DataFrame(datos_mongo)

print("\nPrimeras 5 filas del DataFrame:")
print(df.head())

# ======================================================
# 6. EXPLORACIÓN INICIAL
# ======================================================

print("\nInformación general del DataFrame:")
print(df.info())

print("\nValores faltantes por columna:")
print(df.isnull().sum())

print("\nEstadísticas descriptivas:")
print(df.describe())

print("\nModa de variables categóricas:")
print(df[["categoria_producto", "metodo_pago"]].mode())

# ======================================================
# 7. ANÁLISIS CON NUMPY Y PANDAS
# ======================================================

print("\n========== ANÁLISIS NUMÉRICO ==========")
print("Media de precio_unitario:", np.mean(df["precio_unitario"]))
print("Mediana de precio_unitario:", np.median(df["precio_unitario"]))
print("Moda de cantidad:", df["cantidad"].mode()[0])
print("Desviación estándar de total_venta:", np.std(df["total_venta"]))
print("Valor máximo de total_venta:", np.max(df["total_venta"]))
print("Valor mínimo de total_venta:", np.min(df["total_venta"]))

print("\n========== FRECUENCIA DE CATEGORÍAS ==========")
print(df["categoria_producto"].value_counts())

print("\n========== FRECUENCIA DE MÉTODOS DE PAGO ==========")
print(df["metodo_pago"].value_counts())

print("\n========== VENTAS POR CATEGORÍA ==========")
ventas_por_categoria = df.groupby("categoria_producto")["total_venta"].sum().sort_values(ascending=False)
print(ventas_por_categoria)

print("\n========== VENTAS POR MÉTODO DE PAGO ==========")
ventas_por_pago = df.groupby("metodo_pago")["total_venta"].sum().sort_values(ascending=False)
print(ventas_por_pago)

# ======================================================
# 8. RESUMEN ESTADÍSTICO EN DATAFRAME
# ======================================================

resumen = pd.DataFrame({
    "Media": df[["precio_unitario", "cantidad", "descuento", "total_venta"]].mean(),
    "Mediana": df[["precio_unitario", "cantidad", "descuento", "total_venta"]].median(),
    "Moda": df[["precio_unitario", "cantidad", "descuento", "total_venta"]].mode().iloc[0],
    "Desv_Estandar": df[["precio_unitario", "cantidad", "descuento", "total_venta"]].std(),
    "Min": df[["precio_unitario", "cantidad", "descuento", "total_venta"]].min(),
    "Max": df[["precio_unitario", "cantidad", "descuento", "total_venta"]].max()
})

print("\n========== RESUMEN ESTADÍSTICO ==========")
print(resumen)

# ======================================================
# 9. VISUALIZACIONES
# ======================================================

sns.set(style="whitegrid")

# --- Boxplot ---
plt.figure(figsize=(10, 5))
sns.boxplot(x=df["total_venta"])
plt.title("Diagrama de cajas de total_venta")
plt.xlabel("Total de venta")
plt.tight_layout()
plt.show()

# --- Scatter plot ---
plt.figure(figsize=(10, 6))
sns.scatterplot(
    data=df,
    x="precio_unitario",
    y="total_venta",
    hue="categoria_producto",
    alpha=0.7
)
plt.title("Relación entre precio_unitario y total_venta")
plt.xlabel("Precio unitario")
plt.ylabel("Total de venta")
plt.tight_layout()
plt.show()

# --- Histograma ---
plt.figure(figsize=(10, 5))
sns.histplot(df["total_venta"], bins=30, kde=True)
plt.title("Histograma de total_venta")
plt.xlabel("Total de venta")
plt.ylabel("Frecuencia")
plt.tight_layout()
plt.show()

print("\nProceso completado correctamente")