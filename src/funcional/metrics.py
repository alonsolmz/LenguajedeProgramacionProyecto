"""
Módulo Funcional: Métricas y Transformaciones de Jugadores.
Demuestra:
- Inmutabilidad de datos (retorno de nuevas listas/diccionarios, tuplas)
- Funciones puras (sin efectos secundarios)
- Funciones de orden superior (map, filter, reduce, funciones como argumentos)
- Expresiones lambda
- Recursión funcional
"""
from functools import reduce
from typing import List, Dict, Any, Callable


# 1. Funciones puras elementales
def calcular_kda(kills: int, deaths: int, assists: int) -> float:
    """Calcula el ratio KDA de manera determinista y pura."""
    muertes_reales = max(1, deaths)
    return round((kills + assists) / muertes_reales, 2)


def calcular_winrate(victorias: int, derrotas: int) -> float:
    """Calcula el porcentaje de victorias como valor inmutable [0.0 - 1.0]."""
    total = victorias + derrotas
    return round(victorias / total, 4) if total > 0 else 0.0


def calcular_performance_score(jugador: Dict[str, Any]) -> float:
    """
    Función pura que combina métricas ponderadas:
    Score = MMR + (KDA * 25) + (Winrate * 100) - (Ping * 0.5)
    """
    kda = calcular_kda(jugador["kills"], jugador["deaths"], jugador["assists"])
    winrate = calcular_winrate(jugador["victorias"], jugador["derrotas"])
    score = (
        jugador["mmr_base"]
        + (kda * 25.0)
        + (winrate * 100.0)
        - (jugador["ping_ms"] * 0.5)
    )
    return round(score, 2)


# 2. Funciones de orden superior y transformaciones inmutables
def enriquecer_jugador(jugador: Dict[str, Any]) -> Dict[str, Any]:
    """Crea una NUEVA copia del diccionario con métricas funcionales añadidas."""
    return {
        **jugador,
        "kda": calcular_kda(jugador["kills"], jugador["deaths"], jugador["assists"]),
        "winrate": calcular_winrate(jugador["victorias"], jugador["derrotas"]),
        "performance_score": calcular_performance_score(jugador),
    }


def enriquecer_lista_jugadores(jugadores: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Uso de map() y funciones puras para proyectar la lista de jugadores inmutablemente."""
    return list(map(enriquecer_jugador, jugadores))


def filtrar_jugadores_elegibles(
    jugadores: List[Dict[str, Any]],
    criterio_ping: int = 80,
    criterio_min_score: float = 1200.0,
) -> List[Dict[str, Any]]:
    """Uso de filter() y expresión lambda para aislar candidatos a partida competitiva."""
    es_elegible: Callable[[Dict[str, Any]], bool] = (
        lambda j: j.get("ping_ms", 999) <= criterio_ping
        and j.get("performance_score", 0.0) >= criterio_min_score
    )
    return list(filter(es_elegible, jugadores))


def ordenar_jugadores_por_score(
    jugadores: List[Dict[str, Any]], reverso: bool = True
) -> List[Dict[str, Any]]:
    """Ordenamiento funcional puro que no muta la lista original (retorna una nueva lista)."""
    return sorted(jugadores, key=lambda j: j["performance_score"], reverse=reverso)


def calcular_promedio_metrica(
    jugadores: List[Dict[str, Any]], clave_metrica: str
) -> float:
    """Uso de reduce() y lambda para cálculo funcional acumulativo."""
    if not jugadores:
        return 0.0
    suma_total = reduce(lambda acc, j: acc + j.get(clave_metrica, 0.0), jugadores, 0.0)
    return round(suma_total / len(jugadores), 2)


# 3. Recursión funcional: Emparejamiento por balanceo de Score
def balancear_equipos_recursivo(
    jugadores_ordenados: List[Dict[str, Any]],
    equipo_a: List[Dict[str, Any]] = None,
    equipo_b: List[Dict[str, Any]] = None,
) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Algoritmo funcional recursivo que reparte jugadores ordenados
    alternando el envío al equipo con menor score acumulado para minimizar la disparidad.
    No muta listas previas; construye nuevas tuplas en cada llamada recursiva.
    """
    if equipo_a is None:
        equipo_a = []
    if equipo_b is None:
        equipo_b = []

    if not jugadores_ordenados:
        return equipo_a, equipo_b

    siguiente = jugadores_ordenados[0]
    resto = jugadores_ordenados[1:]

    score_a = sum(j["performance_score"] for j in equipo_a)
    score_b = sum(j["performance_score"] for j in equipo_b)

    # Heurística voraz funcional: agregar al equipo con menor score o menor cantidad si empate
    if len(equipo_a) < 5 and (score_a <= score_b or len(equipo_b) >= 5):
        return balancear_equipos_recursivo(resto, equipo_a + [siguiente], equipo_b)
    elif len(equipo_b) < 5:
        return balancear_equipos_recursivo(resto, equipo_a, equipo_b + [siguiente])
    else:
        # Si ambos tienen 5 jugadores, el balanceo terminó
        return equipo_a, equipo_b


def seleccionar_lote_role_queue(
    jugadores_ordenados: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Selecciona funcionalmente hasta 2 jugadores por cada uno de los 5 roles
    clave (Tanque, Soporte, Tirador, Mago, Asesino/Luchador) para formar una
    sala de 10 jugadores tácticamente completa sin mutar la lista original.
    """
    roles_objetivo = ("Tanque", "Soporte", "Tirador", "Mago")
    seleccionados: List[Dict[str, Any]] = []
    ids_usados = set()

    for rol in roles_objetivo:
        candidatos_rol = list(filter(lambda j: j["rol_preferido"] == rol, jugadores_ordenados))[:2]
        seleccionados.extend(candidatos_rol)
        ids_usados.update(j["id_jugador"] for j in candidatos_rol)

    # Completar los cupos de daño cuerpo a cuerpo (Asesino / Luchador) hasta llegar a 10
    faltantes = 10 - len(seleccionados)
    if faltantes > 0:
        melee = list(
            filter(
                lambda j: j["id_jugador"] not in ids_usados
                and j["rol_preferido"] in ("Asesino", "Luchador"),
                jugadores_ordenados,
            )
        )[:faltantes]
        seleccionados.extend(melee)
        ids_usados.update(j["id_jugador"] for j in melee)

    # Fallback si aún faltan jugadores
    faltantes = 10 - len(seleccionados)
    if faltantes > 0:
        extras = list(filter(lambda j: j["id_jugador"] not in ids_usados, jugadores_ordenados))[:faltantes]
        seleccionados.extend(extras)

    return ordenar_jugadores_por_score(seleccionados)

