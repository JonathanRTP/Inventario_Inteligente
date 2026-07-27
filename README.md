# 📦 Sistema de Gestión de Inventario Inteligente

Sistema profesional de gestión de inventario que monitorea stock, genera alertas automáticas y reportes de rotación usando Python y SQLite.

---

## 🎯 Características

- ✅ **CRUD completo** de productos
- ✅ **Registro automático** de movimientos (entrada/salida)
- ✅ **Alertas inteligentes** cuando stock está fuera de rango
- ✅ **Reportes de rotación** — qué productos se venden más
- ✅ **Auditoría completa** de cada movimiento
- ✅ **Consultas SQL optimizadas** con JOINs complejos

---

## 🚀 Cómo ejecutar

```bash
python Proyecto1_inventario.py
```

Genera automáticamente:
- Base de datos `inventario.db`
- Datos de ejemplo
- Reportes en consola

---

## 📊 Salida esperada

```
📊 REPORTE DE INVENTARIO
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ID  Producto             Categoría       Stock   Precio
🟢  1   Laptop Dell          Electrónica     3    $4500000.00
🟢  2   Mouse Inalámbrico   Accesorios     80    $85000.00
🔴  3   Monitor Samsung      Electrónica    -2    $1200000.00

⚠️  ALERTAS ACTIVAS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STOCK_BAJO           | Monitor Samsung          | 2025-01-15 10:30:45
STOCK_EXCESIVO       | Cable HDMI               | 2025-01-15 10:30:48

📈 ROTACIÓN DE PRODUCTOS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Cable HDMI              | Vendidas: 0      | Ingresos: $0.00
Monitor Samsung         | Vendidas: 5      | Ingresos: $6,000,000.00
Teclado Mecánico       | Vendidas: 8      | Ingresos: $3,600,000.00
```

---

## 🧠 Conceptos de SQL + Python

- **CREATE TABLE con FOREIGN KEY** — relaciones entre tablas
- **INSERT, UPDATE, DELETE** — CRUD completo
- **JOIN** — unir múltiples tablas
- **COUNT, SUM, GROUP BY** — agregaciones
- **pandas** — convertir resultados SQL a DataFrames
- **datetime** — timestamp en cada movimiento

---

## 🔌 Extensiones posibles

- Agregar usuarios y permisos
- Notificaciones por email para alertas
- API REST para acceder desde frontend
- Dashboard con gráficas en tiempo real

---

## 👤 Autor

**Jonathan Restrepo** — [github.com/JonathanRTP](https://github.com/JonathanRTP)
