"""Entidades de dominio del sistema SIGR-UTMACH."""
from dataclasses import dataclass, asdict
from typing import Dict, Any


@dataclass
class Usuario:
    id_usuario: str
    nombre: str
    correo: str
    rol: str = "estudiante"  # estudiante | docente | administrador

    def a_diccionario(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Recurso:
    id_recurso: str
    nombre: str
    tipo: str  # laboratorio | equipo
    capacidad: int
    disponible: bool = True

    def a_diccionario(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Reserva:
    id_reserva: str
    id_usuario: str
    id_recurso: str
    fecha: str       # Formato YYYY-MM-DD
    hora_inicio: int # 0-23
    hora_fin: int    # 1-24
    estado: str = "activa"  # activa | cancelada | completada
    motivo: str = ""

    def duracion_horas(self) -> int:
        return self.hora_fin - self.hora_inicio

    def a_diccionario(self) -> Dict[str, Any]:
        return asdict(self)
