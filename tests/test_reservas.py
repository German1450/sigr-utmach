"""Pruebas unitarias iniciales del sistema SIGR-UTMACH."""
import pytest
from src.repositorio import RepositorioReservas
from src.gestor_reservas import GestorReservas
from src.reportes import generar_reporte_laboratorios, formatear_reporte_csv


def _crear_gestor_demo():
    repo = RepositorioReservas()
    gestor = GestorReservas(repo)
    gestor.registrar_usuario("U01", "Juan", "juan@utmachala.edu.ec", "docente")
    gestor.registrar_usuario("U02", "German", "german@utmachala.edu.ec", "estudiante")
    gestor.registrar_recurso("LAB-01", "Laboratorio A", "laboratorio", 25)
    gestor.registrar_recurso("EQ-01", "Switch Cisco", "equipo", 2)
    return repo, gestor


def test_crear_reserva_valida():
    _, gestor = _crear_gestor_demo()
    reserva = gestor.crear_reserva("U01", "LAB-01", "2026-12-08", 8, 10, "Clase")
    assert reserva.id_reserva == "RES-0001"
    assert reserva.duracion_horas() == 2
    assert reserva.estado == "activa"


def test_rechaza_solapamiento_mismo_recurso():
    _, gestor = _crear_gestor_demo()
    gestor.crear_reserva("U01", "LAB-01", "2026-12-08", 8, 10)
    with pytest.raises(ValueError, match="Conflicto de horario"):
        gestor.crear_reserva("U02", "LAB-01", "2026-12-08", 9, 11)


def test_rechaza_correo_no_institucional():
    repo = RepositorioReservas()
    gestor = GestorReservas(repo)
    with pytest.raises(ValueError, match="dominio"):
        gestor.registrar_usuario("U99", "Externo", "externo@gmail.com")


def test_cancelar_reserva_activa():
    _, gestor = _crear_gestor_demo()
    res = gestor.crear_reserva("U01", "LAB-01", "2026-12-08", 10, 12)
    assert gestor.cancelar_reserva(res.id_reserva) is True
    assert gestor.cancelar_reserva(res.id_reserva) is False


def test_reporte_laboratorios_y_csv():
    repo, gestor = _crear_gestor_demo()
    gestor.crear_reserva("U01", "LAB-01", "2026-12-08", 8, 10)
    rep = generar_reporte_laboratorios(repo)
    assert rep["total_recursos"] == 1
    assert rep["horas_ocupadas"] == 2
    csv_texto = formatear_reporte_csv(rep)
    assert "LAB-01,Laboratorio A,1,2" in csv_texto
