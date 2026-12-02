"""
Servidor Web Interactivo - NEXUS ARENA (Matchmaking & Tactical Synergy Engine)
Expone la API REST y sirve la aplicación web interactiva.
"""
import os
import sys
import secrets
import re
from typing import Tuple, List, Dict, Any, Optional
import numpy as np
import pandas as pd
from flask import Flask, jsonify, request, render_template, Response

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from src.funcional.metrics import (
    enriquecer_lista_jugadores,
    filtrar_jugadores_elegibles,
    ordenar_jugadores_por_score,
    calcular_promedio_metrica,
    balancear_equipos_recursivo,
    seleccionar_lote_role_queue,
)
from src.logico.engine_rules import MotorInferenciaLogica
from src.multiparadigma.models import Jugador, Heroe, Equipo, Partida
from src.multiparadigma.analytics import AnaliticaPartidas

TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)

RUTA_JUGADORES = os.path.join(BASE_DIR, "data", "jugadores.csv")
RUTA_HEROES = os.path.join(BASE_DIR, "data", "heroes.csv")

motor_logico = MotorInferenciaLogica()
crypto_gen = secrets.SystemRandom()


def _construir_equipo(nombre: str, lado: str, roster: List[Dict[str, Any]], dict_heroes: Dict[str, Heroe]) -> Equipo:
    equipo = Equipo(nombre_equipo=nombre, lado=lado)
    for d in roster:
        j = Jugador(
            str(d["id_jugador"]), str(d["nickname"]), int(d["victorias"]), int(d["derrotas"]),
            int(d["kills"]), int(d["deaths"]), int(d["assists"]), str(d["rol_preferido"]),
            int(d["ping_ms"]), int(d["mmr_base"])
        )
        j.performance_score = float(d["performance_score"])
        h_match = dict_heroes.get(j.rol_preferido)
        if not h_match:
            h_match = next((h for h in dict_heroes.values() if h.rol == j.rol_preferido), None)
        if h_match:
            j.asignar_heroe(h_match)
        equipo.agregar_miembro(j)
    return equipo


def _calcular_probabilidad_victoria(score_a: float, score_b: float, bal_a: bool, bal_b: bool) -> Tuple[float, float]:
    """Calcula probabilidad logística considerando score y bono táctico de balance."""
    bonus_a = 18.0 if bal_a else 0.0
    bonus_b = 18.0 if bal_b else 0.0
    diff = (score_a + bonus_a) - (score_b + bonus_b)
    prob_a = float(1.0 / (1.0 + np.exp(-diff / 45.0)) * 100.0)
    prob_a = round(prob_a, 1)
    prob_b = round(100.0 - prob_a, 1)
    return prob_a, prob_b


def ejecutar_matchmaking(ping_max: int = 70, score_min: float = 1400.0, modo: str = "role_queue") -> Dict[str, Any]:
    df_raw = AnaliticaPartidas.cargar_jugadores_csv(RUTA_JUGADORES)
    df_heroes = AnaliticaPartidas.cargar_heroes_csv(RUTA_HEROES)
    jugadores_raw = df_raw.to_dict(orient="records")
    heroes_lista = df_heroes.to_dict(orient="records")

    # 1. Pipeline Funcional
    jugadores_enriquecidos = enriquecer_lista_jugadores(jugadores_raw)
    jugadores_elegibles = filtrar_jugadores_elegibles(
        jugadores_enriquecidos, criterio_ping=ping_max, criterio_min_score=score_min
    )
    jugadores_ordenados = ordenar_jugadores_por_score(jugadores_elegibles)

    if len(jugadores_ordenados) < 10:
        return {"error": f"Solo hay {len(jugadores_ordenados)} jugadores elegibles. Se requieren al menos 10 para una partida 5v5."}

    if modo == "role_queue":
        lote_10 = seleccionar_lote_role_queue(jugadores_ordenados)
    elif modo == "aleatorio":
        muestra = crypto_gen.sample(jugadores_ordenados, 10)
        lote_10 = ordenar_jugadores_por_score(muestra)
    else:
        lote_10 = jugadores_ordenados[:10]

    roster_a, roster_b = balancear_equipos_recursivo(lote_10)
    prom_a = calcular_promedio_metrica(roster_a, "performance_score")
    prom_b = calcular_promedio_metrica(roster_b, "performance_score")

    # 2. Modelado POO
    dict_heroes = {h["nombre"]: Heroe(**h) for h in heroes_lista}
    equipo_azul = _construir_equipo("Dragons Vanguard", "Azul", roster_a, dict_heroes)
    equipo_rojo = _construir_equipo("Phoenix Legion", "Rojo", roster_b, dict_heroes)
    partida_id = f"NX-{crypto_gen.randint(1000, 9999)}"
    partida = Partida(partida_id, equipo_azul, equipo_rojo)

    # 3. Motor Lógico
    diag_azul = motor_logico.evaluar_balance_composicion(equipo_azul.roles_seleccionados)
    diag_rojo = motor_logico.evaluar_balance_composicion(equipo_rojo.roles_seleccionados)
    counters_azul = motor_logico.inferir_counter_pick(equipo_rojo.roles_seleccionados, heroes_lista)
    counters_rojo = motor_logico.inferir_counter_pick(equipo_azul.roles_seleccionados, heroes_lista)

    # 4. Analítica NumPy & Pandas
    scores_azul = [j.performance_score for j in equipo_azul.miembros]
    scores_rojo = [j.performance_score for j in equipo_rojo.miembros]
    calidad = AnaliticaPartidas.evaluar_calidad_match(scores_azul, scores_rojo)
    stats_cola = AnaliticaPartidas.calcular_metricas_numpy([j["performance_score"] for j in jugadores_elegibles])
    tabla_roles = AnaliticaPartidas.generar_reporte_roles(df_raw).to_dict(orient="records")

    prob_a, prob_b = _calcular_probabilidad_victoria(
        prom_a, prom_b, diag_azul["es_balanceado"], diag_rojo["es_balanceado"]
    )

    all_scores = np.array([j["performance_score"] for j in jugadores_enriquecidos])
    counts, bin_edges = np.histogram(all_scores, bins=6)
    histograma = [
        {
            "rango": f"{int(bin_edges[i])}-{int(bin_edges[i+1])}",
            "cantidad": int(counts[i])
        }
        for i in range(len(counts))
    ]

    return {
        "resumen_cola": {
            "total_recibidos": len(jugadores_raw),
            "total_elegibles": len(jugadores_elegibles),
            "descartados": len(jugadores_raw) - len(jugadores_elegibles),
        },
        "partida": {
            "id": partida.id_partida,
            "modo": modo,
            "disparidad": round(partida.disparidad_score, 2),
            "equidad_pct": calidad["indice_equidad_pct"],
            "calificacion": calidad["calificacion"],
            "prob_azul": prob_a,
            "prob_rojo": prob_b,
        },
        "equipo_azul": {
            "nombre": equipo_azul.nombre,
            "lado": equipo_azul.lado,
            "score_promedio": prom_a,
            "miembros": [j.to_dict() for j in equipo_azul.miembros],
            "diagnostico_logico": diag_azul,
            "counter_picks_recomendados": counters_azul[:4],
        },
        "equipo_rojo": {
            "nombre": equipo_rojo.nombre,
            "lado": equipo_rojo.lado,
            "score_promedio": prom_b,
            "miembros": [j.to_dict() for j in equipo_rojo.miembros],
            "diagnostico_logico": diag_rojo,
            "counter_picks_recomendados": counters_rojo[:4],
        },
        "heroes_disponibles": heroes_lista,
        "analitica_numpy": stats_cola,
        "histograma_scores": histograma,
        "analitica_pandas_roles": tabla_roles,
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/matchmaking", methods=["GET"])
def api_matchmaking():
    try:
        ping_max = request.args.get("ping_max", default=70, type=int)
        score_min = request.args.get("score_min", default=1400.0, type=float)
        modo = request.args.get("modo", default="role_queue", type=str)
        datos = ejecutar_matchmaking(ping_max=ping_max, score_min=score_min, modo=modo)
        if "error" in datos:
            return jsonify(datos), 400
        return jsonify(datos)
    except Exception as exc:
        return jsonify({"error": f"Error al procesar matchmaking: {str(exc)}"}), 500


@app.route("/api/evaluar-draft", methods=["POST"])
def api_evaluar_draft():
    try:
        payload = request.get_json() or {}
        roles_azul = payload.get("roles_azul", [])
        roles_rojo = payload.get("roles_rojo", [])
        df_heroes = AnaliticaPartidas.cargar_heroes_csv(RUTA_HEROES)
        heroes_lista = df_heroes.to_dict(orient="records")

        diag_azul = motor_logico.evaluar_balance_composicion(roles_azul)
        diag_rojo = motor_logico.evaluar_balance_composicion(roles_rojo)
        counters_azul = motor_logico.inferir_counter_pick(roles_rojo, heroes_lista)
        counters_rojo = motor_logico.inferir_counter_pick(roles_azul, heroes_lista)

        return jsonify({
            "azul": {"diagnostico": diag_azul, "counter_picks": counters_azul[:4]},
            "rojo": {"diagnostico": diag_rojo, "counter_picks": counters_rojo[:4]},
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/simular-partida", methods=["POST"])
def api_simular_partida():
    try:
        payload = request.get_json() or {}
        prob_azul = float(payload.get("prob_azul", 50.0))
        miembros_azul = payload.get("miembros_azul", [])
        miembros_rojo = payload.get("miembros_rojo", [])

        gana_azul = (crypto_gen.random() * 100.0) <= prob_azul
        ganador = "Dragons Vanguard (Azul)" if gana_azul else "Phoenix Legion (Rojo)"
        equipo_ganador = miembros_azul if gana_azul else miembros_rojo

        mvp = max(equipo_ganador, key=lambda x: x.get("performance_score", 0)) if equipo_ganador else {"nickname": "N/A"}

        kills_ganador = int(crypto_gen.randint(24, 42))
        kills_perdedor = int(crypto_gen.randint(12, max(13, kills_ganador - 4)))
        duracion_min = int(crypto_gen.randint(22, 38))
        duracion_seg = int(crypto_gen.randint(10, 59))

        return jsonify({
            "ganador": ganador,
            "lado_ganador": "Azul" if gana_azul else "Rojo",
            "marcador": f"{kills_ganador} - {kills_perdedor}" if gana_azul else f"{kills_perdedor} - {kills_ganador}",
            "duracion": f"{duracion_min}m {duracion_seg:02d}s",
            "mvp": mvp.get("nickname", "N/A"),
            "mvp_score": mvp.get("performance_score", 0),
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/jugadores", methods=["GET"])
def api_listar_jugadores():
    try:
        ping_max = request.args.get("ping_max", default=70, type=int)
        score_min = request.args.get("score_min", default=1400.0, type=float)

        df_raw = AnaliticaPartidas.cargar_jugadores_csv(RUTA_JUGADORES)
        enriquecidos = enriquecer_lista_jugadores(df_raw.to_dict(orient="records"))
        ordenados = ordenar_jugadores_por_score(enriquecidos)

        for j in ordenados:
            j["elegible"] = (j["ping_ms"] <= ping_max) and (j["performance_score"] >= score_min)

        return jsonify(ordenados)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


def _normalizar_datos_jugador(data: Dict[str, Any], id_jugador: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    raw_nickname = str(data.get("nickname", "")).strip()
    nickname = re.sub(r"[^\w\-]", "", raw_nickname)[:24]
    if not nickname:
        return None, "El nickname contiene caracteres inválidos o está vacío."

    registro = {
        "id_jugador": id_jugador,
        "nickname": nickname,
        "victorias": max(0, int(data.get("victorias", 50))),
        "derrotas": max(0, int(data.get("derrotas", 40))),
        "kills": max(0, int(data.get("kills", 300))),
        "deaths": max(0, int(data.get("deaths", 200))),
        "assists": max(0, int(data.get("assists", 350))),
        "rol_preferido": str(data.get("rol_preferido", "Tirador")),
        "ping_ms": max(5, min(999, int(data.get("ping_ms", 35)))),
        "mmr_base": max(500, min(3500, int(data.get("mmr_base", 1550)))),
    }
    return registro, None


@app.route("/api/jugadores", methods=["POST"])
def api_agregar_jugador():
    try:
        data = request.get_json() or {}
        df_raw = pd.read_csv(RUTA_JUGADORES)

        # Generar siguiente ID único evitando colisiones tras eliminaciones
        max_num = 0
        for pid in df_raw["id_jugador"].astype(str):
            m = re.search(r"(\d+)$", pid)
            if m:
                max_num = max(max_num, int(m.group(1)))
        nuevo_id = f"P{max_num + 1:03d}"

        nuevo_registro, err = _normalizar_datos_jugador(data, nuevo_id)
        if err or not nuevo_registro:
            return jsonify({"error": err}), 400

        df_actualizado = pd.concat([df_raw, pd.DataFrame([nuevo_registro])], ignore_index=True)
        df_actualizado.to_csv(RUTA_JUGADORES, index=False)

        enriquecido = enriquecer_lista_jugadores([nuevo_registro])[0]
        return jsonify({"mensaje": "Jugador registrado exitosamente.", "jugador": enriquecido}), 201
    except Exception as exc:
        return jsonify({"error": f"Error al registrar jugador: {str(exc)}"}), 500


@app.route("/api/jugadores/<id_jugador>", methods=["PUT"])
def api_editar_jugador(id_jugador: str):
    try:
        data = request.get_json() or {}
        df_raw = pd.read_csv(RUTA_JUGADORES)
        mask = df_raw["id_jugador"].astype(str) == str(id_jugador)
        if not mask.any():
            return jsonify({"error": f"Jugador {id_jugador} no encontrado."}), 404

        registro, err = _normalizar_datos_jugador(data, str(id_jugador))
        if err or not registro:
            return jsonify({"error": err}), 400

        for col, val in registro.items():
            df_raw.loc[mask, col] = val

        df_raw.to_csv(RUTA_JUGADORES, index=False)
        enriquecido = enriquecer_lista_jugadores([registro])[0]
        return jsonify({"mensaje": "Jugador actualizado.", "jugador": enriquecido})
    except Exception as exc:
        return jsonify({"error": f"Error al editar jugador: {str(exc)}"}), 500


@app.route("/api/jugadores/<id_jugador>", methods=["DELETE"])
def api_eliminar_jugador(id_jugador: str):
    try:
        df_raw = pd.read_csv(RUTA_JUGADORES)
        mask = df_raw["id_jugador"].astype(str) == str(id_jugador)
        if not mask.any():
            return jsonify({"error": f"Jugador {id_jugador} no encontrado."}), 404

        df_filtrado = df_raw[~mask]
        df_filtrado.to_csv(RUTA_JUGADORES, index=False)
        return jsonify({"mensaje": f"Jugador {id_jugador} eliminado correctamente."})
    except Exception as exc:
        return jsonify({"error": f"Error al eliminar jugador: {str(exc)}"}), 500


@app.route("/api/exportar/jugadores", methods=["GET"])
def api_exportar_jugadores():
    try:
        formato = request.args.get("formato", default="csv", type=str).lower()
        df_raw = AnaliticaPartidas.cargar_jugadores_csv(RUTA_JUGADORES)
        enriquecidos = enriquecer_lista_jugadores(df_raw.to_dict(orient="records"))
        ordenados = ordenar_jugadores_por_score(enriquecidos)

        if formato == "json":
            df_out = pd.DataFrame(ordenados)
            return Response(
                df_out.to_json(orient="records", indent=2),
                mimetype="application/json",
                headers={"Content-Disposition": "attachment; filename=nexus_jugadores_reporte.json"},
            )

        df_out = pd.DataFrame(ordenados)
        return Response(
            df_out.to_csv(index=False),
            mimetype="text/csv; charset=utf-8",
            headers={"Content-Disposition": "attachment; filename=nexus_jugadores_reporte.csv"},
        )
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/recalcular-balance", methods=["POST"])
def api_recalcular_balance():
    """Recalcula métricas, equidad, probabilidad y lógica tras intercambio manual 5v5."""
    try:
        payload = request.get_json() or {}
        miembros_azul = payload.get("miembros_azul", [])
        miembros_rojo = payload.get("miembros_rojo", [])

        scores_azul = [float(m.get("performance_score", 0.0)) for m in miembros_azul]
        scores_rojo = [float(m.get("performance_score", 0.0)) for m in miembros_rojo]

        prom_a = calcular_promedio_metrica(miembros_azul, "performance_score")
        prom_b = calcular_promedio_metrica(miembros_rojo, "performance_score")
        calidad = AnaliticaPartidas.evaluar_calidad_match(scores_azul, scores_rojo)

        roles_azul = [m.get("rol_actual") or m.get("rol_preferido") for m in miembros_azul]
        roles_rojo = [m.get("rol_actual") or m.get("rol_preferido") for m in miembros_rojo]

        df_heroes = AnaliticaPartidas.cargar_heroes_csv(RUTA_HEROES)
        heroes_lista = df_heroes.to_dict(orient="records")

        diag_azul = motor_logico.evaluar_balance_composicion(roles_azul)
        diag_rojo = motor_logico.evaluar_balance_composicion(roles_rojo)
        counters_azul = motor_logico.inferir_counter_pick(roles_rojo, heroes_lista)
        counters_rojo = motor_logico.inferir_counter_pick(roles_azul, heroes_lista)

        prob_a, prob_b = _calcular_probabilidad_victoria(
            prom_a, prom_b, diag_azul["es_balanceado"], diag_rojo["es_balanceado"]
        )

        return jsonify({
            "score_promedio_azul": prom_a,
            "score_promedio_rojo": prom_b,
            "disparidad": calidad["diferencia_score"],
            "equidad_pct": calidad["indice_equidad_pct"],
            "calificacion": calidad["calificacion"],
            "prob_azul": prob_a,
            "prob_rojo": prob_b,
            "azul": {"diagnostico": diag_azul, "counter_picks": counters_azul[:4]},
            "rojo": {"diagnostico": diag_rojo, "counter_picks": counters_rojo[:4]},
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/heroes", methods=["GET"])
def api_listar_heroes():
    try:
        df_heroes = AnaliticaPartidas.cargar_heroes_csv(RUTA_HEROES)
        return jsonify(df_heroes.to_dict(orient="records"))
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", 5000))
    host = os.environ.get("HOST", "127.0.0.1")
    app.run(host=host, port=puerto, debug=False)
