"""
Punto de Entrada Principal (Main Pipeline) del Sistema Multiparadigma.
Integra y demuestra secuencialmente:
1. Paradigma Funcional: Inmutabilidad, map, filter, cálculo de scores y balanceo recursivo.
2. Paradigma Lógico: Motor de inferencia, reglas de composición de roles y counter-picks.
3. Multiparadigma (POO + NumPy/Pandas): Modelos de objetos, matrices estadísticas y DataFrames.
"""
import os
import sys

# Asegurar path de importación
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.funcional.metrics import (
    enriquecer_lista_jugadores,
    filtrar_jugadores_elegibles,
    ordenar_jugadores_por_score,
    calcular_promedio_metrica,
    balancear_equipos_recursivo,
)
from src.logico.engine_rules import MotorInferenciaLogica, BaseConocimiento
from src.multiparadigma.models import Jugador, Heroe, Equipo, Partida
from src.multiparadigma.analytics import AnaliticaPartidas


def banner(titulo: str):
    print("\n" + "=" * 75)
    print(f" {titulo.upper()} ")
    print("=" * 75)


def main():
    banner("SISTEMA INTELIGENTE DE MATCHMAKING Y SINERGIAS COMPETITIVAS")
    print("Proyecto Final: Lenguajes de Programación (100000SI68)")
    print("Paradigmas implementados: Funcional | Lógico | Multiparadigma (POO + Datos)\n")

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ruta_jugadores = os.path.join(base_dir, "data", "jugadores.csv")
    ruta_heroes = os.path.join(base_dir, "data", "heroes.csv")

    # -------------------------------------------------------------------------
    # 1. CARGA CON PANDAS Y TRANSFORMACIÓN FUNCIONAL (PARADIGMA FUNCIONAL)
    # -------------------------------------------------------------------------
    banner("1. PARADIGMA FUNCIONAL: Procesamiento Inmutable de Cola de Espera")
    df_raw = AnaliticaPartidas.cargar_jugadores_csv(ruta_jugadores)
    df_heroes = AnaliticaPartidas.cargar_heroes_csv(ruta_heroes)
    jugadores_raw = df_raw.to_dict(orient="records")
    heroes_lista = df_heroes.to_dict(orient="records")

    print(f"[+] Total de jugadores recibidos en cola cruda: {len(jugadores_raw)}")

    # Enriquecimiento inmutable (Uso de map y funciones puras)
    jugadores_enriquecidos = enriquecer_lista_jugadores(jugadores_raw)

    # Filtrado funcional (Uso de filter y lambdas: ping <= 70ms y score >= 1400)
    jugadores_elegibles = filtrar_jugadores_elegibles(
        jugadores_enriquecidos, criterio_ping=70, criterio_min_score=1400.0
    )
    print(f"[+] Jugadores filtrados como elegibles (Ping <= 70ms, Score >= 1400): {len(jugadores_elegibles)}")

    # Ordenamiento funcional (puro, sin mutar)
    jugadores_ordenados = ordenar_jugadores_por_score(jugadores_elegibles)

    print("\nTop 5 Jugadores con mejor Performance Score calculado funcionalmente:")
    for j in jugadores_ordenados[:5]:
        print(f"  - {j['nickname']:<15} | Score: {j['performance_score']:<7} | KDA: {j['kda']:<5} | Winrate: {j['winrate']*100:.1f}% | Ping: {j['ping_ms']}ms")

    # Balanceo funcional recursivo para tomar a los mejores 10 y repartir 5 vs 5
    top_10 = jugadores_ordenados[:10]
    roster_a, roster_b = balancear_equipos_recursivo(top_10)

    prom_a = calcular_promedio_metrica(roster_a, "performance_score")
    prom_b = calcular_promedio_metrica(roster_b, "performance_score")
    print(f"\n[+] Distribución Recursiva Funcional de Partida:")
    print(f"    Equipo A: 5 jugadores | Score Promedio: {prom_a}")
    print(f"    Equipo B: 5 jugadores | Score Promedio: {prom_b}")
    print(f"    Disparidad absoluta de habilidad: {round(abs(prom_a - prom_b), 2)} pts")

    # -------------------------------------------------------------------------
    # 2. INSTANCIACIÓN MULTIPARADIGMA (POO - ORIENTADO A OBJETOS)
    # -------------------------------------------------------------------------
    banner("2. PARADIGMA MULTIPARADIGMA: Modelado Orientado a Objetos (POO)")
    equipo_azul = Equipo(nombre_equipo="Dragons Vanguard", lado="Azul")
    equipo_rojo = Equipo(nombre_equipo="Phoenix Legion", lado="Rojo")

    # Mapeo a instancias de Jugador y asignación a escuadras
    dict_heroes = {h["nombre"]: Heroe(**h) for h in heroes_lista}

    # Poblar Equipo Azul
    for d in roster_a:
        obj_j = Jugador(
            id_jugador=d["id_jugador"],
            nickname=d["nickname"],
            victorias=d["victorias"],
            derrotas=d["derrotas"],
            kills=d["kills"],
            deaths=d["deaths"],
            assists=d["assists"],
            rol_preferido=d["rol_preferido"],
            ping_ms=d["ping_ms"],
            mmr_base=d["mmr_base"],
        )
        obj_j.performance_score = d["performance_score"]
        # Asignar un héroe según rol preferido
        heroe_match = next((h for h in dict_heroes.values() if h.rol == obj_j.rol_preferido), None)
        if heroe_match:
            obj_j.asignar_heroe(heroe_match)
        equipo_azul.agregar_miembro(obj_j)

    # Poblar Equipo Rojo
    for d in roster_b:
        obj_j = Jugador(
            id_jugador=d["id_jugador"],
            nickname=d["nickname"],
            victorias=d["victorias"],
            derrotas=d["derrotas"],
            kills=d["kills"],
            deaths=d["deaths"],
            assists=d["assists"],
            rol_preferido=d["rol_preferido"],
            ping_ms=d["ping_ms"],
            mmr_base=d["mmr_base"],
        )
        obj_j.performance_score = d["performance_score"]
        heroe_match = next((h for h in dict_heroes.values() if h.rol == obj_j.rol_preferido), None)
        if heroe_match:
            obj_j.asignar_heroe(heroe_match)
        equipo_rojo.agregar_miembro(obj_j)

    partida = Partida("MATCH-2026-X01", equipo_azul, equipo_rojo)
    print(f"[+] Partida creada: ID {partida.id_partida}")
    print(f"    {equipo_azul.nombre} ({len(equipo_azul.miembros)} miembros) vs {equipo_rojo.nombre} ({len(equipo_rojo.miembros)} miembros)")

    # -------------------------------------------------------------------------
    # 3. MOTOR DE INFERENCIA LÓGICA (PARADIGMA LÓGICO)
    # -------------------------------------------------------------------------
    banner("3. PARADIGMA LÓGICO: Motor de Reglas Declarativas y Sinergias")
    motor_logico = MotorInferenciaLogica()

    # Evaluación lógica del Equipo Azul
    roles_azul = equipo_azul.roles_seleccionados
    diagnostico_azul = motor_logico.evaluar_balance_composicion(roles_azul)

    print(f"Roles en {equipo_azul.nombre}: {roles_azul}")
    print(f"- ¿Composición Balanceada?: {'SÍ' if diagnostico_azul['es_balanceado'] else 'NO'}")
    if diagnostico_azul["roles_faltantes"]:
        print(f"- [REGLA INFERIDA] Roles críticos ausentes: {diagnostico_azul['roles_faltantes']}")
    if diagnostico_azul["alertas"]:
        for alerta in diagnostico_azul["alertas"]:
            print(f"- [ALERTA DE REGLA] {alerta}")
    print("- Sinergias lógicas activadas:")
    for sin in diagnostico_azul["sinergias_activas"]:
        print(f"  * {sin}")

    # Deducción lógica de Counter-Picks frente al equipo rival
    roles_rojo = equipo_rojo.roles_seleccionados
    print(f"\nDeducción de Contra-Estrategia (Counter-picks frente a {equipo_rojo.nombre}):")
    sugerencias_counter = motor_logico.inferir_counter_pick(roles_rojo, heroes_lista)
    for sug in sugerencias_counter[:3]:
        print(f"  * Amenaza detectada: {sug['amenaza_rival']} -> Contramedida lógica: {sug['rol_recomendado']}")
        print(f"    Razón: {sug['justificacion_logica']}")
        print(f"    Héroes sugeridos: {', '.join(sug['heroes_sugeridos'])}")

    # -------------------------------------------------------------------------
    # 4. CIENCIA DE DATOS Y ESTADÍSTICA (NUMPY Y PANDAS)
    # -------------------------------------------------------------------------
    banner("4. CIENCIA DE DATOS: Análisis Numérico y Estadístico (NumPy & Pandas)")
    scores_azul = [j.performance_score for j in equipo_azul.miembros]
    scores_rojo = [j.performance_score for j in equipo_rojo.miembros]

    calidad_match = AnaliticaPartidas.evaluar_calidad_match(scores_azul, scores_rojo)
    print("Métricas de Equidad de la Partida (Calculadas con NumPy):")
    print(f"  * Media Score Azul: {calidad_match['media_equipo_a']}")
    print(f"  * Media Score Rojo: {calidad_match['media_equipo_b']}")
    print(f"  * Disparidad de habilidad: {calidad_match['diferencia_score']} puntos")
    print(f"  * Índice de Equidad (Fairness Index): {calidad_match['indice_equidad_pct']}%")
    print(f"  * Calificación del Matchmaking: {calidad_match['calificacion']}")

    stats_globales = AnaliticaPartidas.calcular_metricas_numpy([j["performance_score"] for j in jugadores_elegibles])
    print(f"\nDispersión General de la Cola (NumPy): Desv. Estándar = {stats_globales['desviacion_std']} | Varianza = {stats_globales['varianza']}")

    print("\nResumen Estadístico de Jugadores por Rol (Generado con Pandas groupby):")
    tabla_roles = AnaliticaPartidas.generar_reporte_roles(df_raw)
    print(tabla_roles.to_string(index=False))

    banner("SISTEMA EJECUTADO CON ÉXITO - TODOS LOS PARADIGMAS DEMOSTRADOS")


if __name__ == "__main__":
    main()
