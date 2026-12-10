"""Interfaz de línea de comandos de demostración para SIGR-UTMACH."""
from src.repositorio import RepositorioReservas
from src.gestor_reservas import GestorReservas
from src.reportes import generar_reporte_laboratorios, formatear_reporte_csv


def ejecutar_demo() -> str:
    repo = RepositorioReservas()
    gestor = GestorReservas(repo)
    gestor.registrar_usuario("U01", "Terry", "terry@utmachala.edu.ec", "administrador")
    gestor.registrar_usuario("U02", "Juan", "juan@utmachala.edu.ec", "docente")
    gestor.registrar_recurso("LAB-01", "Laboratorio de Redes", "laboratorio", 30)
    gestor.registrar_recurso("EQ-01", "Proyector Epson", "equipo", 1)
    gestor.crear_reserva("U02", "LAB-01", "2026-12-08", 8, 10, "Práctica de Ingeniería de Software II")
    reporte = generar_reporte_laboratorios(repo)
    return formatear_reporte_csv(reporte)


if __name__ == "__main__":
    print("=== DEMO SIGR-UTMACH ===")
    print(ejecutar_demo())
