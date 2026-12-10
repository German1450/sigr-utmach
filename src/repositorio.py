"""Capa de persistencia en memoria y respaldo JSON para SIGR-UTMACH."""
import json
from pathlib import Path
from typing import Dict, List, Optional
from src.modelos import Usuario, Recurso, Reserva


class RepositorioReservas:
    def __init__(self, ruta_archivo: Optional[str] = None):
        self.ruta_archivo = Path(ruta_archivo) if ruta_archivo else None
        self.usuarios: Dict[str, Usuario] = {}
        self.recursos: Dict[str, Recurso] = {}
        self.reservas: Dict[str, Reserva] = {}

    def guardar_usuario(self, usuario: Usuario) -> None:
        self.usuarios[usuario.id_usuario] = usuario

    def obtener_usuario(self, id_usuario: str) -> Optional[Usuario]:
        return self.usuarios.get(id_usuario)

    def guardar_recurso(self, recurso: Recurso) -> None:
        self.recursos[recurso.id_recurso] = recurso

    def obtener_recurso(self, id_recurso: str) -> Optional[Recurso]:
        return self.recursos.get(id_recurso)

    def guardar_reserva(self, reserva: Reserva) -> None:
        self.reservas[reserva.id_reserva] = reserva

    def obtener_reserva(self, id_reserva: str) -> Optional[Reserva]:
        return self.reservas.get(id_reserva)

    def listar_reservas(self, solo_activas: bool = False) -> List[Reserva]:
        if solo_activas:
            return [r for r in self.reservas.values() if r.estado == "activa"]
        return list(self.reservas.values())

    def listar_recursos(self) -> List[Recurso]:
        return list(self.recursos.values())

    def exportar_json(self) -> bool:
        if self.ruta_archivo is None:
            return False
        try:
            self.ruta_archivo.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                "usuarios": [u.a_diccionario() for u in self.usuarios.values()],
                "recursos": [r.a_diccionario() for r in self.recursos.values()],
                "reservas": [res.a_diccionario() for res in self.reservas.values()],
            }
            self.ruta_archivo.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
            return True
        except Exception:  # Manejo genérico silencioso (hallazgo para AD7/AD8)
            return False

    def cargar_json(self) -> bool:
        if self.ruta_archivo is None or not self.ruta_archivo.exists():
            return False
        try:
            raw = json.loads(self.ruta_archivo.read_text(encoding="utf-8"))
            self.usuarios = {u["id_usuario"]: Usuario(**u) for u in raw.get("usuarios", [])}
            self.recursos = {r["id_recurso"]: Recurso(**r) for r in raw.get("recursos", [])}
            self.reservas = {res["id_reserva"]: Reserva(**res) for res in raw.get("reservas", [])}
            return True
        except Exception:
            return False
