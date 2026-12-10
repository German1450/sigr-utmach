# Arquitectura del Sistema — SIGR-UTMACH (v1.0.0)

## Vista de módulos

```text
+-------------------+
|     src/cli.py    |  Interfaz de línea de comandos
+---------+---------+
          |
          v
+-------------------+      +----------------------+
| gestor_reservas.py|----->|    validadores.py    |
+---------+---------+      +----------------------+
          |
          +----------------+
          v                v
+-------------------+  +-------------------+
|  repositorio.py   |  |    reportes.py    |
+---------+---------+  +-------------------+
          |
          v
+-------------------+  +-------------------+
|    modelos.py     |  | config/settings   |
+-------------------+  +-------------------+
```

## Flujo principal de reserva
1. El usuario invoca la operación desde `cli.py` o directamente sobre `GestorReservas`.
2. `validadores.py` verifica formato de fecha, rango horario (07:00–21:00) y correo institucional.
3. `gestor_reservas.py` consulta `repositorio.py` para detectar solapamientos y cupos por usuario.
4. Si todas las reglas se cumplen, se registra la `Reserva` y se actualiza la persistencia JSON.
5. `reportes.py` consume los datos almacenados para calcular métricas de ocupación.
