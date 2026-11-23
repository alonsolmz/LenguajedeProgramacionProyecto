"""
Módulo Lógico: Motor de Reglas Declarativas, Hechos e Inferencia de Sinergia.
Demuestra los conceptos de la Unidad 2 del Sílabo:
- Hechos (facts): Base de conocimiento sobre arquetipos, roles y relaciones de ventaja.
- Predicados (predicates): Consultas declarativas sobre el estado del equipo.
- Reglas (rules): Inferencia de si un equipo está balanceado o qué le falta.
- Unificación y resolución declarativa.
"""
from typing import List, Dict, Any, Set


class BaseConocimiento:
    """Representa la Base de Conocimiento (Knowledge Base) del Paradigma Lógico."""

    def __init__(self):
        # Hechos: Roles obligatorios para una composición competitiva estándar
        self.roles_esenciales: Set[str] = {"Tanque", "Soporte", "Tirador"}
        self.roles_recomendados: Set[str] = {"Mago", "Luchador", "Asesino"}

        # Hechos: Sinergias directas (Si tienes A, es altamente compatible con B)
        # predicado: sinergia_fuerte(Rol1, Rol2)
        self.sinergias = {
            ("Tanque", "Tirador"): "El Tanque absorbe daño permitiendo posicionamiento del Tirador.",
            ("Soporte", "Tirador"): "El Soporte mantiene vivo y potencia al atacante a distancia.",
            ("Tanque", "Mago"): "El Tanque agrupa enemigos para habilidades de área del Mago.",
            ("Luchador", "Asesino"): "El Luchador inicia combate y el Asesino remata objetivos frágiles.",
        }

        # Hechos: Relaciones de ventaja (Predicado: ventaja_sobre(Atacante, Defensor))
        self.ventajas = {
            "Asesino": "Tirador",
            "Tirador": "Tanque",
            "Tanque": "Asesino",
            "Mago": "Luchador",
            "Luchador": "Tanque",
        }


class MotorInferenciaLogica:
    """Motor de resolución de reglas de primer orden."""

    def __init__(self, kb: BaseConocimiento = None):
        self.kb = kb or BaseConocimiento()

    # --- PREDICADOS DECLARATIVOS ---
    def tiene_rol(self, roles_equipo: List[str], rol_objetivo: str) -> bool:
        """Predicado: rol_presente(Equipo, Rol)."""
        return rol_objetivo in roles_equipo

    def contar_rol(self, roles_equipo: List[str], rol_objetivo: str) -> int:
        """Predicado contador de átomos en lista."""
        return roles_equipo.count(rol_objetivo)

    # --- REGLAS DE INFERENCIA ---
    def evaluar_balance_composicion(self, roles_equipo: List[str]) -> Dict[str, Any]:
        """
        Regla Lógica 1:
        Un equipo está BALANCEADO si y solo si:
        - Posee al menos 1 Tanque
        - Posee al menos 1 Soporte
        - Posee al menos 1 Daño sostenido (Tirador o Mago)
        - No tiene más de 2 Asesinos (sobresaturación frágil)
        """
        roles_presentes = set(roles_equipo)
        roles_faltantes = list(self.kb.roles_esenciales - roles_presentes)

        alertas = []
        # Regla de saturación
        if self.contar_rol(roles_equipo, "Asesino") > 2:
            alertas.append("SOBRESATURACIÓN: Demasiados Asesinos reducen la resistencia del equipo.")
        if self.contar_rol(roles_equipo, "Tanque") > 2:
            alertas.append("FALTA_DPS: Exceso de Tanques sin suficiente daño por segundo.")

        # Inferencia de estado
        es_balanceado = len(roles_faltantes) == 0 and len(alertas) == 0

        # Inferencia de sinergias detectadas
        sinergias_activas = []
        for (r1, r2), desc in self.kb.sinergias.items():
            if self.tiene_rol(roles_equipo, r1) and self.tiene_rol(roles_equipo, r2):
                sinergias_activas.append(f"Sinergia [{r1} + {r2}]: {desc}")

        return {
            "es_balanceado": es_balanceado,
            "roles_faltantes": roles_faltantes,
            "alertas": alertas,
            "sinergias_activas": sinergias_activas,
        }

    def inferir_counter_pick(
        self, roles_equipo_rival: List[str], heroes_disponibles: List[Dict[str, Any]]
    ) -> List[Dict[str, str]]:
        """
        Regla Lógica 2 (Resolución de contra-estrategia):
        Para cada rol dominante en el equipo rival, deducir qué rol y héroe tiene ventaja.
        Regla: si rival tiene rol R_rival y ventaja(R_mi_rol, R_rival) -> sugerir R_mi_rol
        """
        sugerencias = []
        for rol_rival in set(roles_equipo_rival):
            for rol_counter, presa in self.kb.ventajas.items():
                if presa == rol_rival:
                    # Encontrar héroes disponibles que cumplan la regla
                    heroes_candidatos = [
                        h["nombre"] for h in heroes_disponibles if h.get("rol") == rol_counter
                    ]
                    sugerencias.append({
                        "amenaza_rival": rol_rival,
                        "rol_recomendado": rol_counter,
                        "justificacion_logica": f"El rol '{rol_counter}' tiene ventaja táctica directa sobre '{rol_rival}'.",
                        "heroes_sugeridos": heroes_candidatos[:2],
                    })
        return sugerencias
