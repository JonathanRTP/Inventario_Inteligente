import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import random

# ================================================
# SISTEMA DE GESTIÓN DE INVENTARIO INTELIGENTE
# ================================================

class InventarioInteligente:
    def __init__(self, db_name="inventario.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.crear_tablas()

    def crear_tablas(self):
        """Crea la estructura de base de datos"""
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY,
                nombre TEXT UNIQUE NOT NULL,
                categoria TEXT,
                precio_unitario REAL,
                stock_actual INTEGER,
                stock_minimo INTEGER,
                stock_maximo INTEGER
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS movimientos (
                id INTEGER PRIMARY KEY,
                producto_id INTEGER,
                tipo TEXT,
                cantidad INTEGER,
                fecha TIMESTAMP,
                razon TEXT,
                FOREIGN KEY (producto_id) REFERENCES productos(id)
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS alertas (
                id INTEGER PRIMARY KEY,
                producto_id INTEGER,
                tipo_alerta TEXT,
                fecha TIMESTAMP,
                estado TEXT,
                FOREIGN KEY (producto_id) REFERENCES productos(id)
            )
        """)

        self.conn.commit()

    def agregar_producto(self, nombre, categoria, precio, stock_actual, stock_min, stock_max):
        """Agrega un nuevo producto al inventario"""
        try:
            self.cursor.execute("""
                INSERT INTO productos 
                (nombre, categoria, precio_unitario, stock_actual, stock_minimo, stock_maximo)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (nombre, categoria, precio, stock_actual, stock_min, stock_max))
            self.conn.commit()
            print(f"✓ Producto '{nombre}' agregado.")
        except sqlite3.IntegrityError:
            print(f"✗ El producto '{nombre}' ya existe.")

    def registrar_movimiento(self, producto_id, tipo, cantidad, razon):
        """Registra entrada o salida de stock"""
        self.cursor.execute("""
            SELECT stock_actual FROM productos WHERE id = ?
        """, (producto_id,))
        stock_actual = self.cursor.fetchone()[0]

        if tipo == "salida" and cantidad > stock_actual:
            print(f"✗ Stock insuficiente. Disponible: {stock_actual}")
            return False

        nuevo_stock = stock_actual + cantidad if tipo == "entrada" else stock_actual - cantidad

        self.cursor.execute("""
            UPDATE productos SET stock_actual = ? WHERE id = ?
        """, (nuevo_stock, producto_id))

        self.cursor.execute("""
            INSERT INTO movimientos (producto_id, tipo, cantidad, fecha, razon)
            VALUES (?, ?, ?, ?, ?)
        """, (producto_id, tipo, cantidad, datetime.now(), razon))

        self.conn.commit()
        self.verificar_alertas(producto_id)
        print(f"✓ Movimiento registrado. Nuevo stock: {nuevo_stock}")
        return True

    def verificar_alertas(self, producto_id):
        """Crea alertas cuando el stock está fuera de rango"""
        self.cursor.execute("""
            SELECT stock_actual, stock_minimo, stock_maximo, nombre 
            FROM productos WHERE id = ?
        """, (producto_id,))
        stock, min_stock, max_stock, nombre = self.cursor.fetchone()

        if stock < min_stock:
            self.cursor.execute("""
                INSERT INTO alertas (producto_id, tipo_alerta, fecha, estado)
                VALUES (?, ?, ?, ?)
            """, (producto_id, "STOCK_BAJO", datetime.now(), "activa"))
            self.conn.commit()
            print(f"  ⚠️  ALERTA: Stock bajo en '{nombre}'")

        elif stock > max_stock:
            self.cursor.execute("""
                INSERT INTO alertas (producto_id, tipo_alerta, fecha, estado)
                VALUES (?, ?, ?, ?)
            """, (producto_id, "STOCK_EXCESIVO", datetime.now(), "activa"))
            self.conn.commit()
            print(f"  ⚠️  ALERTA: Stock excesivo en '{nombre}'")

    def reportar_estado(self):
        """Genera reporte del estado actual del inventario"""
        print("\n" + "="*60)
        print("  📊 REPORTE DE INVENTARIO")
        print("="*60)

        df = pd.read_sql_query("""
            SELECT id, nombre, categoria, precio_unitario, stock_actual, stock_minimo
            FROM productos
            ORDER BY categoria
        """, self.conn)

        if df.empty:
            print("  No hay productos registrados.")
            return

        print(f"\n{'ID':<4} {'Producto':<20} {'Categoría':<15} {'Stock':<8} {'Precio':<10}")
        print("─" * 60)
        for _, row in df.iterrows():
            estado = "🔴" if row['stock_actual'] < row['stock_minimo'] else "🟢"
            print(f"{estado} {row['id']:<3} {row['nombre']:<20} {row['categoria']:<15} "
                  f"{row['stock_actual']:<8} ${row['precio_unitario']:.2f}")

    def reportar_alertas(self):
        """Muestra todas las alertas activas"""
        df = pd.read_sql_query("""
            SELECT a.tipo_alerta, p.nombre, a.fecha
            FROM alertas a
            JOIN productos p ON a.producto_id = p.id
            WHERE a.estado = 'activa'
            ORDER BY a.fecha DESC
        """, self.conn)

        print("\n" + "="*60)
        print("  ⚠️  ALERTAS ACTIVAS")
        print("="*60)

        if df.empty:
            print("  No hay alertas.")
        else:
            for _, row in df.iterrows():
                print(f"  {row['tipo_alerta']:<20} | {row['nombre']:<25} | {row['fecha']}")

    def reportar_rotacion(self):
        """Analiza qué productos se mueven más"""
        df = pd.read_sql_query("""
            SELECT 
                p.nombre,
                COUNT(m.id) as num_movimientos,
                SUM(CASE WHEN m.tipo = 'salida' THEN m.cantidad ELSE 0 END) as total_vendido,
                p.precio_unitario
            FROM productos p
            LEFT JOIN movimientos m ON p.id = m.producto_id
            GROUP BY p.id
            ORDER BY total_vendido DESC
        """, self.conn)

        print("\n" + "="*60)
        print("  📈 ROTACIÓN DE PRODUCTOS")
        print("="*60)

        if df.empty:
            print("  Sin datos de movimientos.")
        else:
            for _, row in df.iterrows():
                vendido = row['total_vendido'] if row['total_vendido'] else 0
                ingresos = vendido * row['precio_unitario'] if vendido else 0
                print(f"  {row['nombre']:<25} | Vendidas: {vendido:<6} | Ingresos: ${ingresos:,.2f}")


if __name__ == "__main__":
    inv = InventarioInteligente()

    # Datos de ejemplo
    print("  Cargando datos de ejemplo...\n")
    inv.agregar_producto("Laptop Dell", "Electrónica", 4500000, 5, 2, 10)
    inv.agregar_producto("Mouse Inalámbrico", "Accesorios", 85000, 50, 10, 100)
    inv.agregar_producto("Monitor Samsung", "Electrónica", 1200000, 3, 1, 8)
    inv.agregar_producto("Teclado Mecánico", "Accesorios", 450000, 15, 5, 30)
    inv.agregar_producto("Cable HDMI", "Cables", 35000, 200, 50, 500)

    # Simular movimientos
    inv.registrar_movimiento(1, "salida", 2, "Venta")
    inv.registrar_movimiento(2, "entrada", 30, "Reabastecimiento")
    inv.registrar_movimiento(3, "salida", 5, "Venta")  # Esto genera alerta
    inv.registrar_movimiento(4, "salida", 8, "Venta")
    inv.registrar_movimiento(5, "entrada", 500, "Reabastecimiento")

    # Reportes
    inv.reportar_estado()
    inv.reportar_alertas()
    inv.reportar_rotacion()
