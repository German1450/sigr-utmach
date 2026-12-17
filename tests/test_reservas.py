"""Pruebas unitarias iniciales del sistema SIGR-UTMACH."""
import pytest
from src.repositorio import RepositorioReservas
from src.gestor_reservas import GestorReservas
from src.reportes import (
    generar_reporte_laboratorios,
    generar_reporte_equipos,
    formatear_reporte_csv,
)
from src.validadores import (
    validar_correo_institucional,
    validar_fecha,
    validar_rango_horario,
)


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


def test_evaluar_solicitud_prioritaria_casos_principales():
    repo, gestor = _crear_gestor_demo()
    # Usuario y recurso inexistentes / no disponible / fecha inválida
    assert gestor.evaluar_solicitud_prioritaria("U99", "LAB-01", "2026-12-08", 8, 10)[0] == "RECHAZADA"
    assert gestor.evaluar_solicitud_prioritaria("U01", "LAB-99", "2026-12-08", 8, 10)[0] == "RECHAZADA"
    repo.obtener_recurso("LAB-01").disponible = False
    assert gestor.evaluar_solicitud_prioritaria("U01", "LAB-01", "2026-12-08", 8, 10)[0] == "RECHAZADA"
    repo.obtener_recurso("LAB-01").disponible = True
    assert gestor.evaluar_solicitud_prioritaria("U01", "LAB-01", "fecha-mala", 8, 10)[0] == "RECHAZADA"

    # Fin de semana (2026-12-12 es sábado)
    assert gestor.evaluar_solicitud_prioritaria("U02", "LAB-01", "2026-12-12", 8, 10)[0] == "RECHAZADA"
    assert gestor.evaluar_solicitud_prioritaria(
        "U01", "LAB-01", "2026-12-12", 8, 13, autorizacion_decano=True
    )[0] == "APROBADA_EXCEPCION"
    assert gestor.evaluar_solicitud_prioritaria(
        "U01", "LAB-01", "2026-12-12", 8, 16, autorizacion_decano=True
    )[0] == "RECHAZADA"

    # Horario fuera de rango y horario disponible
    assert gestor.evaluar_solicitud_prioritaria("U01", "LAB-01", "2026-12-08", 5, 8)[0] == "RECHAZADA"
    assert gestor.evaluar_solicitud_prioritaria("U01", "LAB-01", "2026-12-08", 8, 10)[0] == "APROBADA"

    # Conflicto con reserva existente
    gestor.crear_reserva("U02", "LAB-01", "2026-12-08", 8, 10, "Práctica")
    assert gestor.evaluar_solicitud_prioritaria("U02", "LAB-01", "2026-12-08", 8, 10)[0] == "RECHAZADA"
    assert gestor.evaluar_solicitud_prioritaria(
        "U01", "LAB-01", "2026-12-08", 8, 10, es_examen=True, autorizacion_decano=False
    )[0] == "PENDIENTE"
    assert gestor.evaluar_solicitud_prioritaria(
        "U01", "LAB-01", "2026-12-08", 8, 10, es_examen=True, autorizacion_decano=True
    )[0] == "APROBADA_PRIORIDAD"


def test_reporte_equipos_y_filtro_fechas():
    repo, gestor = _crear_gestor_demo()
    gestor.crear_reserva("U01", "EQ-01", "2026-12-08", 9, 11, "Redes")
    gestor.crear_reserva("U02", "EQ-01", "2026-12-10", 14, 16, "Práctica")
    rep_total = generar_reporte_equipos(repo)
    assert rep_total["tipo"] == "equipo"
    assert rep_total["total_recursos"] == 1
    assert rep_total["horas_ocupadas"] == 4

    rep_filtrado = generar_reporte_equipos(repo, fecha_inicio="2026-12-09", fecha_fin="2026-12-11")
    assert rep_filtrado["horas_ocupadas"] == 2


def test_validadores_casos_borde():
    assert validar_correo_institucional("  docente@utmachala.edu.ec ") is True
    assert validar_correo_institucional("") is False
    assert validar_correo_institucional("sin-arroba") is False
    assert validar_fecha("2026-12-08") is True
    assert validar_fecha("2026-99-99") is False
    assert validar_fecha(None) is False  # type: ignore[arg-type]
    assert validar_rango_horario(8, 10) is True
    assert validar_rango_horario(10, 10) is False
    assert validar_rango_horario(8, 15) is False


def test_persistencia_json_exportar_y_cargar(tmp_path):
    ruta = tmp_path / "respaldo" / "reservas.json"
    repo = RepositorioReservas(str(ruta))
    gestor = GestorReservas(repo)
    gestor.registrar_usuario("U01", "Juan", "juan@utmachala.edu.ec", "docente")
    gestor.registrar_recurso("LAB-01", "Laboratorio A", "laboratorio", 25)
    gestor.crear_reserva("U01", "LAB-01", "2026-12-08", 8, 10, "Clase")

    assert repo.exportar_json() is True
    assert ruta.exists()

    repo_cargado = RepositorioReservas(str(ruta))
    assert repo_cargado.cargar_json() is True
    assert repo_cargado.obtener_usuario("U01") is not None
    assert len(repo_cargado.listar_reservas()) == 1

    # Casos de error controlado
    repo_sin_ruta = RepositorioReservas()
    assert repo_sin_ruta.exportar_json() is False
    assert repo_sin_ruta.cargar_json() is False

    ruta_corrupta = tmp_path / "corrupto.json"
    ruta_corrupta.write_text("{json invalido", encoding="utf-8")
    assert RepositorioReservas(str(ruta_corrupta)).cargar_json() is False
