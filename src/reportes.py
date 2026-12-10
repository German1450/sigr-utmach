"""Generación de reportes de ocupación y exportación para SIGR-UTMACH.

NOTA: Contiene duplicación controlada entre generar_reporte_laboratorios y
generar_reporte_equipos para análisis estático en AD7 y refactorización en AD8.
"""
from typing import Dict, List
from src.repositorio import RepositorioReservas


def generar_reporte_laboratorios(repo: RepositorioReservas) -> Dict:
    recursos_filtrados = [r for r in repo.listar_recursos() if r.tipo == "laboratorio"]
    ids_validos = {r.id_recurso for r in recursos_filtrados}
    reservas_totales = [res for res in repo.listar_reservas() if res.id_recurso in ids_validos]
    reservas_activas = [res for res in reservas_totales if res.estado == "activa"]
    reservas_canceladas = [res for res in reservas_totales if res.estado == "cancelada"]

    horas_ocupadas = 0
    detalle_por_recurso: List[Dict] = []
    for rec in recursos_filtrados:
        res_rec = [r for r in reservas_activas if r.id_recurso == rec.id_recurso]
        horas_rec = sum(r.duracion_horas() for r in res_rec)
        horas_ocupadas += horas_rec
        tasa_uso = round((horas_rec / 14.0) * 100, 2)
        detalle_por_recurso.append({
            "id_recurso": rec.id_recurso,
            "nombre": rec.nombre,
            "reservas_activas": len(res_rec),
            "horas_ocupadas": horas_rec,
            "tasa_ocupacion_pct": tasa_uso,
        })

    return {
        "tipo": "laboratorio",
        "total_recursos": len(recursos_filtrados),
        "total_reservas": len(reservas_totales),
        "activas": len(reservas_activas),
        "canceladas": len(reservas_canceladas),
        "horas_ocupadas": horas_ocupadas,
        "detalle": detalle_por_recurso,
    }


def generar_reporte_equipos(repo: RepositorioReservas) -> Dict:
    recursos_filtrados = [r for r in repo.listar_recursos() if r.tipo == "equipo"]
    ids_validos = {r.id_recurso for r in recursos_filtrados}
    reservas_totales = [res for res in repo.listar_reservas() if res.id_recurso in ids_validos]
    reservas_activas = [res for res in reservas_totales if res.estado == "activa"]
    reservas_canceladas = [res for res in reservas_totales if res.estado == "cancelada"]

    horas_ocupadas = 0
    detalle_por_recurso: List[Dict] = []
    for rec in recursos_filtrados:
        res_rec = [r for r in reservas_activas if r.id_recurso == rec.id_recurso]
        horas_rec = sum(r.duracion_horas() for r in res_rec)
        horas_ocupadas += horas_rec
        tasa_uso = round((horas_rec / 14.0) * 100, 2)
        detalle_por_recurso.append({
            "id_recurso": rec.id_recurso,
            "nombre": rec.nombre,
            "reservas_activas": len(res_rec),
            "horas_ocupadas": horas_rec,
            "tasa_ocupacion_pct": tasa_uso,
        })

    return {
        "tipo": "equipo",
        "total_recursos": len(recursos_filtrados),
        "total_reservas": len(reservas_totales),
        "activas": len(reservas_activas),
        "canceladas": len(reservas_canceladas),
        "horas_ocupadas": horas_ocupadas,
        "detalle": detalle_por_recurso,
    }


def formatear_reporte_csv(reporte: Dict) -> str:
    lineas = ["id_recurso,nombre,reservas_activas,horas_ocupadas,tasa_ocupacion_pct"]
    for item in reporte.get("detalle", []):
        lineas.append(
            f"{item['id_recurso']},{item['nombre']},{item['reservas_activas']},"
            f"{item['horas_ocupadas']},{item['tasa_ocupacion_pct']}"
        )
    return "\n".join(lineas)
