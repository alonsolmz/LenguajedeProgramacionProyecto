"""
Módulo Multiparadigma - Modelos Orientados a Objetos (POO).
Demuestra los conceptos de la Unidad 3 del Sílabo:
- Clases y Objetos
- Encapsulamiento y propiedades
- Herencia y métodos de dominio
- Estructuras compuestas
"""
from typing import List, Optional
import datetime


class EntidadJuego:
    """Clase base para demostrar herencia en el ecosistema."""

    def __init__(self, identificador: str, nombre: str):
        self._id = identificador
        self._nombre = nombre
        self._fecha_creacion = datetime.datetime.now()

    @property
    def id(self) -> str:
        return self._id

    @property
    def nombre(self) -> str:
        return self._nombre

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} {self._id}: {self._nombre}>"


class Heroe(EntidadJuego):
    """Representa a un héroe/campeón elegible en el juego."""

    def __init__(
        self,
        id_heroe: str,
        nombre: str,
        rol: str,
        tipo_ataque: str,
        fuerte_contra: str,
        debil_contra: str,
        arquetipo: str,
    ):
        super().__init__(id_heroe, nombre)
        self.rol = rol
        self.tipo_ataque = tipo_ataque
        self.fuerte_contra = fuerte_contra
        self.debil_contra = debil_contra
        self.arquetipo = arquetipo


class Jugador(EntidadJuego):
    """Representa a un jugador con sus estadísticas y estado competitivo."""

    def __init__(
        self,
        id_jugador: str,
        nickname: str,
        victorias: int,
        derrotas: int,
        kills: int,
        deaths: int,
        assists: int,
        rol_preferido: str,
        ping_ms: int,
        mmr_base: int,
    ):
        super().__init__(id_jugador, nickname)
        self.victorias = victorias
        self.derrotas = derrotas
        self.kills = kills
        self.deaths = deaths
        self.assists = assists
        self.rol_preferido = rol_preferido
        self.ping_ms = ping_ms
        self.mmr_base = mmr_base
        self.performance_score: float = 0.0
        self.heroe_asignado: Optional[Heroe] = None

    def asignar_heroe(self, heroe: Heroe) -> None:
        self.heroe_asignado = heroe

    def to_dict(self) -> dict:
        """Serialización a diccionario compatible con el módulo funcional y pandas."""
        return {
            "id_jugador": self.id,
            "nickname": self.nombre,
            "victorias": self.victorias,
            "derrotas": self.derrotas,
            "kills": self.kills,
            "deaths": self.deaths,
            "assists": self.assists,
            "rol_preferido": self.rol_preferido,
            "ping_ms": self.ping_ms,
            "mmr_base": self.mmr_base,
            "performance_score": self.performance_score,
            "heroe": self.heroe_asignado.nombre if self.heroe_asignado else None,
        }


class Equipo:
    """Contenedor de jugadores y lógica de escuadra."""

    def __init__(self, nombre_equipo: str, lado: str):
        self.nombre = nombre_equipo
        self.lado = lado  # 'Azul' o 'Rojo'
        self.miembros: List[Jugador] = []

    def agregar_miembro(self, jugador: Jugador) -> None:
        if len(self.miembros) >= 5:
            raise ValueError("Un equipo no puede exceder 5 jugadores.")
        self.miembros.append(jugador)

    @property
    def roles_seleccionados(self) -> List[str]:
        return [
            j.heroe_asignado.rol if j.heroe_asignado else j.rol_preferido
            for j in self.miembros
        ]

    @property
    def promedio_score(self) -> float:
        if not self.miembros:
            return 0.0
        return sum(j.performance_score for j in self.miembros) / len(self.miembros)


class Partida:
    """Modelo del ciclo de vida del match competitivo."""

    def __init__(self, id_partida: str, equipo_azul: Equipo, equipo_rojo: Equipo):
        self.id_partida = id_partida
        self.equipo_azul = equipo_azul
        self.equipo_rojo = equipo_rojo
        self.fecha = datetime.datetime.now()
        self.estado = "EN_PREPARACION"

    @property
    def disparidad_score(self) -> float:
        return abs(self.equipo_azul.promedio_score - self.equipo_rojo.promedio_score)
