import sqlite3
import pandas as pd
from datetime import datetime

# ==================================================
# SISTEMA DE GESTIÓN DE INVENTARIO INTELIGENTE
# ==================================================

class InventarioInteligente:
    def __init__(self, db_name="inventario.db"):
        # Se establece la conexión con la base de datos SQLite.
        # Si el archivo no existe, SQLite lo crea automáticamente.
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()

        # Al iniciar el sistema verificamos que existan las tablas necesarias.
        self.crear_tablas()

    def crear_tablas(self):
        """Crea la estructura de base de datos"""

        # Tabla donde se almacena la información principal de cada producto.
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

        # Cada entrada o salida del inventario queda registrada
        # para poder consultar el historial posteriormente.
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

        # Las alertas permiten identificar productos con niveles
        # de inventario fuera de los rangos definidos.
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

            # Se guardan los cambios de forma permanente.
            self.conn.commit()

            print(f"✓ Producto '{nombre}' agregado.")

        # Si el nombre ya existe en la base de datos se captura la excepción
        # para evitar que el programa termine inesperadamente.
        except sqlite3.IntegrityError:
            print(f"✗ El producto '{nombre}' ya existe.")

    def registrar_movimiento(self, producto_id, tipo, cantidad, razon):
        """Registra entrada o salida de stock"""

        # Consultamos el stock actual antes de modificarlo.
        self.cursor.execute("""
            SELECT stock_actual FROM productos WHERE id = ?
        """, (producto_id,))

        stock_actual = self.cursor.fetchone()[0]

        # No se permite vender más unidades de las disponibles.
        if tipo == "salida" and cantidad > stock_actual:
            print(f"✗ Stock insuficiente. Disponible: {stock_actual}")
            return False

        # Dependiendo del movimiento el stock aumenta o disminuye.
        nuevo_stock = stock_actual + cantidad if tipo == "entrada" else stock_actual - cantidad

        # Actualizamos el inventario con la nueva cantidad.
        self.cursor.execute("""
            UPDATE productos SET stock_actual = ? WHERE id = ?
        """, (nuevo_stock, producto_id))

        # Además del stock, también se conserva el historial de movimientos.
        self.cursor.execute("""
            INSERT INTO movimientos (producto_id, tipo, cantidad, fecha, razon)
            VALUES (?, ?, ?, ?, ?)
        """, (producto_id, tipo, cantidad, datetime.now(), razon))

        self.conn.commit()

        # Después de cada movimiento verificamos si el producto requiere alguna alerta.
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

        # Si el inventario está por debajo del mínimo permitido
        # se genera una alerta de reposición.
        if stock < min_stock:

            self.cursor.execute("""
                INSERT INTO alertas (producto_id, tipo_alerta, fecha, estado)
                VALUES (?, ?, ?, ?)
            """, (producto_id, "STOCK_BAJO", datetime.now(), "activa"))

            self.conn.commit()

            print(f"  ⚠️  ALERTA: Stock bajo en '{nombre}'")

        # También se controla cuando existe sobreinventario.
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

        # Se utiliza Pandas para facilitar la consulta y el recorrido
        # de la información obtenida desde SQLite.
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

            # Un indicador visual permite identificar rápidamente
            # los productos que requieren atención.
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

            # Se muestran primero las alertas más recientes.
            for _, row in df.iterrows():
                print(f"  {row['tipo_alerta']:<20} | {row['nombre']:<25} | {row['fecha']}")

    def reportar_rotacion(self):
        """Analiza qué productos se mueven más"""

        # Este reporte permite identificar qué productos tienen
        # mayor rotación dentro del inventario.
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

                # También se estima el ingreso generado por cada producto.
                vendido = row['total_vendido'] if row['total_vendido'] else 0
                ingresos = vendido * row['precio_unitario'] if vendido else 0

                print(f"  {row['nombre']:<25} | Vendidas: {vendido:<6} | Ingresos: ${ingresos:,.2f}")


if __name__ == "__main__":

    # Se crea una instancia del sistema para comenzar a trabajar.
    inv = InventarioInteligente()

    # Cargamos algunos productos de ejemplo para probar el funcionamiento.
    print("  Cargando datos de ejemplo...\n")

    ...

    # Simulación de movimientos típicos de un inventario.
    ...

    # Finalmente se generan los diferentes reportes disponibles.
    inv.reportar_estado()
    inv.reportar_alertas()
    inv.reportar_rotacion()
