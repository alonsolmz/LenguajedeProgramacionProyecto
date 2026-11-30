"""
Servidor Web Interactivo del Sistema Multiparadigma (Flask).
Permite visualizar y accionar el pipeline de los 3 paradigmas en tiempo real:
- Paradigma Funcional: Filtro inmutable y partición recursiva 5 vs 5.
- Paradigma Lógico: Motor de inferencia de balance y deducción de counter-picks.
- Paradigma Multiparadigma: Modelos POO y analítica matricial con NumPy y Pandas.
"""
import os
import sys
import json
from flask import Flask, jsonify, request, render_template_string

# Asegurar path de importación
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from src.funcional.metrics import (
    enriquecer_lista_jugadores,
    filtrar_jugadores_elegibles,
    ordenar_jugadores_por_score,
    calcular_promedio_metrica,
    balancear_equipos_recursivo,
)
from src.logico.engine_rules import MotorInferenciaLogica
from src.multiparadigma.models import Jugador, Heroe, Equipo, Partida
from src.multiparadigma.analytics import AnaliticaPartidas

app = Flask(__name__)

RUTA_JUGADORES = os.path.join(BASE_DIR, "data", "jugadores.csv")
RUTA_HEROES = os.path.join(BASE_DIR, "data", "heroes.csv")


def ejecutar_pipeline_completo():
    """Ejecuta los tres paradigmas de extremo a extremo y retorna un diccionario con todo."""
    df_raw = AnaliticaPartidas.cargar_jugadores_csv(RUTA_JUGADORES)
    df_heroes = AnaliticaPartidas.cargar_heroes_csv(RUTA_HEROES)
    jugadores_raw = df_raw.to_dict(orient="records")
    heroes_lista = df_heroes.to_dict(orient="records")

    # 1. FUNCIONAL
    jugadores_enriquecidos = enriquecer_lista_jugadores(jugadores_raw)
    jugadores_elegibles = filtrar_jugadores_elegibles(
        jugadores_enriquecidos, criterio_ping=70, criterio_min_score=1400.0
    )
    jugadores_ordenados = ordenar_jugadores_por_score(jugadores_elegibles)
    top_10 = jugadores_ordenados[:10]
    roster_a, roster_b = balancear_equipos_recursivo(top_10)

    prom_a = calcular_promedio_metrica(roster_a, "performance_score")
    prom_b = calcular_promedio_metrica(roster_b, "performance_score")

    # 2. MULTIPARADIGMA (POO)
    equipo_azul = Equipo(nombre_equipo="Dragons Vanguard", lado="Azul")
    equipo_rojo = Equipo(nombre_equipo="Phoenix Legion", lado="Rojo")
    dict_heroes = {h["nombre"]: Heroe(**h) for h in heroes_lista}

    for d in roster_a:
        j = Jugador(
            d["id_jugador"], d["nickname"], d["victorias"], d["derrotas"],
            d["kills"], d["deaths"], d["assists"], d["rol_preferido"],
            d["ping_ms"], d["mmr_base"]
        )
        j.performance_score = d["performance_score"]
        h_match = next((h for h in dict_heroes.values() if h.rol == j.rol_preferido), None)
        if h_match:
            j.asignar_heroe(h_match)
        equipo_azul.agregar_miembro(j)

    for d in roster_b:
        j = Jugador(
            d["id_jugador"], d["nickname"], d["victorias"], d["derrotas"],
            d["kills"], d["deaths"], d["assists"], d["rol_preferido"],
            d["ping_ms"], d["mmr_base"]
        )
        j.performance_score = d["performance_score"]
        h_match = next((h for h in dict_heroes.values() if h.rol == j.rol_preferido), None)
        if h_match:
            j.asignar_heroe(h_match)
        equipo_rojo.agregar_miembro(j)

    partida = Partida("MATCH-2026-X01", equipo_azul, equipo_rojo)

    # 3. LÓGICO
    motor_logico = MotorInferenciaLogica()
    diag_azul = motor_logico.evaluar_balance_composicion(equipo_azul.roles_seleccionados)
    diag_rojo = motor_logico.evaluar_balance_composicion(equipo_rojo.roles_seleccionados)
    counters_azul = motor_logico.inferir_counter_pick(equipo_rojo.roles_seleccionados, heroes_lista)
    counters_rojo = motor_logico.inferir_counter_pick(equipo_azul.roles_seleccionados, heroes_lista)

    # 4. CIENCIA DE DATOS (NUMPY & PANDAS)
    scores_azul = [j.performance_score for j in equipo_azul.miembros]
    scores_rojo = [j.performance_score for j in equipo_rojo.miembros]
    calidad = AnaliticaPartidas.evaluar_calidad_match(scores_azul, scores_rojo)
    stats_cola = AnaliticaPartidas.calcular_metricas_numpy([j["performance_score"] for j in jugadores_elegibles])
    tabla_roles = AnaliticaPartidas.generar_reporte_roles(df_raw).to_dict(orient="records")

    return {
        "resumen_cola": {
            "total_recibidos": len(jugadores_raw),
            "total_elegibles": len(jugadores_elegibles),
            "descartados_ping": len(jugadores_raw) - len(jugadores_elegibles),
        },
        "partida": {
            "id": partida.id_partida,
            "disparidad": round(partida.disparidad_score, 2),
            "equidad_pct": calidad["indice_equidad_pct"],
            "calificacion": calidad["calificacion"],
        },
        "equipo_azul": {
            "nombre": equipo_azul.nombre,
            "lado": equipo_azul.lado,
            "score_promedio": prom_a,
            "miembros": [j.to_dict() for j in equipo_azul.miembros],
            "diagnostico_logico": diag_azul,
            "counter_picks_recomendados": counters_azul[:3],
        },
        "equipo_rojo": {
            "nombre": equipo_rojo.nombre,
            "lado": equipo_rojo.lado,
            "score_promedio": prom_b,
            "miembros": [j.to_dict() for j in equipo_rojo.miembros],
            "diagnostico_logico": diag_rojo,
            "counter_picks_recomendados": counters_rojo[:3],
        },
        "analitica_numpy": stats_cola,
        "analitica_pandas_roles": tabla_roles,
    }


# HTML / CSS / JS del Dashboard Interactivo
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Matchmaking & Sinergias Multiparadigma - UTP</title>
    <link href="https://fonts.googleapis.com/css2?family=Rajdhani:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-dark: #0B0F19;
            --card-bg: #111827;
            --border: #1F2937;
            --blue-team: #2563EB;
            --red-team: #DC2626;
            --accent-cyan: #06B6D4;
            --accent-gold: #F59E0B;
            --text-light: #F9FAFB;
            --text-muted: #9CA3AF;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            background-color: var(--bg-dark);
            color: var(--text-light);
            font-family: 'Inter', sans-serif;
            padding: 24px;
            min-height: 100vh;
        }
        header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 2px solid var(--border);
            padding-bottom: 16px;
            margin-bottom: 24px;
        }
        .header-title h1 {
            font-family: 'Rajdhani', sans-serif;
            font-size: 28px;
            font-weight: 700;
            color: #FFFFFF;
            letter-spacing: 1px;
        }
        .header-title p {
            color: var(--accent-cyan);
            font-size: 13px;
            font-weight: 600;
            margin-top: 4px;
        }
        .badges-top {
            display: flex;
            gap: 10px;
        }
        .badge {
            padding: 6px 12px;
            border-radius: 6px;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        .badge-funcional { background: #065F46; color: #34D399; }
        .badge-logico { background: #581C87; color: #C084FC; }
        .badge-multi { background: #1E3A8A; color: #60A5FA; }

        .btn-action {
            background: linear-gradient(135deg, #DC2626 0%, #B91C1C 100%);
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            font-family: 'Rajdhani', sans-serif;
            font-size: 16px;
            font-weight: 700;
            letter-spacing: 1px;
            cursor: pointer;
            transition: all 0.2s;
            box-shadow: 0 4px 14px rgba(220, 38, 38, 0.4);
        }
        .btn-action:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(220, 38, 38, 0.6);
        }

        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }
        .stat-card {
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: 10px;
            padding: 16px;
        }
        .stat-card h3 {
            font-size: 12px;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        .stat-card .value {
            font-family: 'Rajdhani', sans-serif;
            font-size: 28px;
            font-weight: 700;
            margin-top: 6px;
            color: #FFFFFF;
        }
        .stat-card .desc {
            font-size: 11px;
            color: var(--accent-cyan);
            margin-top: 4px;
        }

        .match-container {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 24px;
            margin-bottom: 24px;
        }
        @media (max-width: 900px) {
            .match-container { grid-template-columns: 1fr; }
        }
        .team-card {
            background: var(--card-bg);
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid var(--border);
        }
        .team-card.blue { border-top: 4px solid var(--blue-team); }
        .team-card.red { border-top: 4px solid var(--red-team); }
        .team-header {
            padding: 16px 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: rgba(255, 255, 255, 0.02);
            border-bottom: 1px solid var(--border);
        }
        .team-name {
            font-family: 'Rajdhani', sans-serif;
            font-size: 20px;
            font-weight: 700;
        }
        .team-score {
            font-family: 'Rajdhani', sans-serif;
            font-size: 16px;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 6px;
        }
        .blue .team-score { background: rgba(37, 99, 235, 0.2); color: #60A5FA; }
        .red .team-score { background: rgba(220, 38, 38, 0.2); color: #F87171; }

        .players-list {
            padding: 16px;
            display: flex;
            flex-direction: column;
            gap: 10px;
        }
        .player-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: rgba(255, 255, 255, 0.03);
            padding: 10px 14px;
            border-radius: 8px;
            font-size: 13px;
        }
        .player-info { display: flex; align-items: center; gap: 10px; }
        .role-tag {
            font-size: 10px;
            font-weight: 700;
            padding: 2px 8px;
            border-radius: 4px;
            text-transform: uppercase;
        }
        .role-Asesino { background: #7F1D1D; color: #FCA5A5; }
        .role-Tanque { background: #14532D; color: #86EFAC; }
        .role-Soporte { background: #0E7490; color: #67E8F9; }
        .role-Tirador { background: #78350F; color: #FCD34D; }
        .role-Mago { background: #4C1D95; color: #D8B4FE; }
        .role-Luchador { background: #831843; color: #F472B6; }

        .logic-panel {
            padding: 14px 16px;
            background: rgba(0, 0, 0, 0.2);
            border-top: 1px solid var(--border);
            font-size: 12px;
        }
        .logic-panel h4 {
            color: var(--accent-gold);
            font-size: 12px;
            text-transform: uppercase;
            margin-bottom: 6px;
        }

        .data-section {
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 24px;
        }
        .data-section h3 {
            font-family: 'Rajdhani', sans-serif;
            font-size: 18px;
            margin-bottom: 14px;
            color: #FFFFFF;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
        }
        th, td {
            text-align: left;
            padding: 10px 14px;
            border-bottom: 1px solid var(--border);
        }
        th {
            color: var(--text-muted);
            text-transform: uppercase;
            font-size: 11px;
            letter-spacing: 0.5px;
        }
        tr:hover td { background: rgba(255, 255, 255, 0.02); }
    </style>
</head>
<body>
    <header>
        <div class="header-title">
            <h1>SISTEMA INTELIGENTE DE MATCHMAKING & SINERGIAS</h1>
            <p>PROYECTO FINAL - LENGUAJES DE PROGRAMACIÓN (100000SI68) | UTP 2026</p>
        </div>
        <div class="badges-top">
            <span class="badge badge-funcional">U1: Funcional</span>
            <span class="badge badge-logico">U2: Lógico</span>
            <span class="badge badge-multi">U3: POO + Datos</span>
            <button class="btn-action" onclick="ejecutarMatchmaking()">⚡ RE-EJECUTAR MATCHMAKING</button>
        </div>
    </header>

    <div class="stats-grid">
        <div class="stat-card">
            <h3>Disparidad de Habilidad</h3>
            <div class="value" id="val-disparidad">0.09 pts</div>
            <div class="desc">Cálculo NumPy paritario</div>
        </div>
        <div class="stat-card">
            <h3>Índice de Equidad</h3>
            <div class="value" id="val-equidad" style="color: #34D399;">99.99%</div>
            <div class="desc">Calificación: EXCELENTE</div>
        </div>
        <div class="stat-card">
            <h3>Cola Procesada (Funcional)</h3>
            <div class="value" id="val-cola">47 / 50</div>
            <div class="desc">3 descartados por latencia > 70ms</div>
        </div>
        <div class="stat-card">
            <h3>Desv. Estándar (NumPy)</h3>
            <div class="value" id="val-std">119.99</div>
            <div class="desc">Varianza de score: 14,398.17</div>
        </div>
    </div>

    <div class="match-container">
        <!-- EQUIPO AZUL -->
        <div class="team-card blue" id="card-azul">
            <div class="team-header">
                <span class="team-name" id="azul-nombre">Dragons Vanguard (Azul)</span>
                <span class="team-score" id="azul-score">Score Promedio: 1950.99</span>
            </div>
            <div class="players-list" id="azul-players">
                <!-- Se llena dinámicamente -->
            </div>
            <div class="logic-panel" id="azul-logico">
                <!-- Diagnóstico lógico -->
            </div>
        </div>

        <!-- EQUIPO ROJO -->
        <div class="team-card red" id="card-rojo">
            <div class="team-header">
                <span class="team-name" id="rojo-nombre">Phoenix Legion (Rojo)</span>
                <span class="team-score" id="rojo-score">Score Promedio: 1951.08</span>
            </div>
            <div class="players-list" id="rojo-players">
                <!-- Se llena dinámicamente -->
            </div>
            <div class="logic-panel" id="rojo-logico">
                <!-- Diagnóstico lógico -->
            </div>
        </div>
    </div>

    <!-- ANÁLISIS PANDAS -->
    <div class="data-section">
        <h3>REPORTE AGREGADO POR ROL DE JUEGO (CIENCIA DE DATOS CON PANDAS)</h3>
        <table>
            <thead>
                <tr>
                    <th>Rol Preferido</th>
                    <th>Total Jugadores</th>
                    <th>Promedio MMR</th>
                    <th>Winrate Global Promedio</th>
                    <th>Latencia Promedio (Ping)</th>
                </tr>
            </thead>
            <tbody id="tabla-roles-body">
                <!-- Se llena dinámicamente -->
            </tbody>
        </table>
    </div>

    <script>
        async function cargarDatos() {
            try {
                const res = await fetch('/api/matchmaking');
                const data = await res.json();
                renderizarDashboard(data);
            } catch (err) {
                console.error("Error al cargar datos:", err);
            }
        }

        function renderizarDashboard(data) {
            document.getElementById('val-disparidad').innerText = data.partida.disparidad + " pts";
            document.getElementById('val-equidad').innerText = data.partida.equidad_pct + "%";
            document.getElementById('val-cola').innerText = data.resumen_cola.total_elegibles + " / " + data.resumen_cola.total_recibidos;
            document.getElementById('val-std').innerText = data.analitica_numpy.desviacion_std;

            // Render Azul
            document.getElementById('azul-nombre').innerText = data.equipo_azul.nombre + " (Azul)";
            document.getElementById('azul-score').innerText = "Score Promedio: " + data.equipo_azul.score_promedio;
            const containerAzul = document.getElementById('azul-players');
            containerAzul.innerHTML = "";
            data.equipo_azul.miembros.forEach(m => {
                containerAzul.innerHTML += `
                    <div class="player-row">
                        <div class="player-info">
                            <strong>${m.nickname}</strong>
                            <span class="role-tag role-${m.rol_preferido}">${m.rol_preferido}</span>
                            <span style="color: #9CA3AF; font-size: 11px;">(${m.heroe || 'Sin Héroe'})</span>
                        </div>
                        <div>
                            <span>Score: <strong>${m.performance_score}</strong></span> |
                            <span style="color: #6EE7B7;">Ping: ${m.ping_ms}ms</span>
                        </div>
                    </div>
                `;
            });

            // Lógica Azul
            let logicoAzulHtml = `<h4>🧠 Auditoría Lógica de Escuadra:</h4>`;
            if (data.equipo_azul.diagnostico_logico.roles_faltantes.length > 0) {
                logicoAzulHtml += `<p style="color: #F87171;">⚠️ Roles ausentes: ${data.equipo_azul.diagnostico_logico.roles_faltantes.join(', ')}</p>`;
            } else {
                logicoAzulHtml += `<p style="color: #34D399;">✅ Escuadra balanceada con todos los roles clave.</p>`;
            }
            if (data.equipo_azul.counter_picks_recomendados.length > 0) {
                logicoAzulHtml += `<h4 style="margin-top: 8px;">⚔️ Counter-Picks deducidos frente al rival:</h4>`;
                data.equipo_azul.counter_picks_recomendados.forEach(c => {
                    logicoAzulHtml += `<p>• Frente a <strong>${c.amenaza_rival}</strong> -> Usar <strong>${c.rol_recomendado}</strong> (${c.heroes_sugeridos.join(', ')})</p>`;
                });
            }
            document.getElementById('azul-logico').innerHTML = logicoAzulHtml;

            // Render Rojo
            document.getElementById('rojo-nombre').innerText = data.equipo_rojo.nombre + " (Rojo)";
            document.getElementById('rojo-score').innerText = "Score Promedio: " + data.equipo_rojo.score_promedio;
            const containerRojo = document.getElementById('rojo-players');
            containerRojo.innerHTML = "";
            data.equipo_rojo.miembros.forEach(m => {
                containerRojo.innerHTML += `
                    <div class="player-row">
                        <div class="player-info">
                            <strong>${m.nickname}</strong>
                            <span class="role-tag role-${m.rol_preferido}">${m.rol_preferido}</span>
                            <span style="color: #9CA3AF; font-size: 11px;">(${m.heroe || 'Sin Héroe'})</span>
                        </div>
                        <div>
                            <span>Score: <strong>${m.performance_score}</strong></span> |
                            <span style="color: #6EE7B7;">Ping: ${m.ping_ms}ms</span>
                        </div>
                    </div>
                `;
            });

            // Lógica Rojo
            let logicoRojoHtml = `<h4>🧠 Auditoría Lógica de Escuadra:</h4>`;
            if (data.equipo_rojo.diagnostico_logico.roles_faltantes.length > 0) {
                logicoRojoHtml += `<p style="color: #F87171;">⚠️ Roles ausentes: ${data.equipo_rojo.diagnostico_logico.roles_faltantes.join(', ')}</p>`;
            } else {
                logicoRojoHtml += `<p style="color: #34D399;">✅ Escuadra balanceada con todos los roles clave.</p>`;
            }
            if (data.equipo_rojo.counter_picks_recomendados.length > 0) {
                logicoRojoHtml += `<h4 style="margin-top: 8px;">⚔️ Counter-Picks deducidos frente al rival:</h4>`;
                data.equipo_rojo.counter_picks_recomendados.forEach(c => {
                    logicoRojoHtml += `<p>• Frente a <strong>${c.amenaza_rival}</strong> -> Usar <strong>${c.rol_recomendado}</strong> (${c.heroes_sugeridos.join(', ')})</p>`;
                });
            }
            document.getElementById('rojo-logico').innerHTML = logicoRojoHtml;

            // Render Tabla Pandas
            const tbody = document.getElementById('tabla-roles-body');
            tbody.innerHTML = "";
            data.analitica_pandas_roles.forEach(r => {
                tbody.innerHTML += `
                    <tr>
                        <td><span class="role-tag role-${r.rol_preferido}">${r.rol_preferido}</span></td>
                        <td><strong>${r.total_jugadores}</strong></td>
                        <td>${r.promedio_mmr}</td>
                        <td style="color: #34D399;">${r.promedio_winrate}%</td>
                        <td>${r.ping_promedio} ms</td>
                    </tr>
                `;
            });
        }

        async function ejecutarMatchmaking() {
            const btn = document.querySelector('.btn-action');
            btn.innerText = "PROCESANDO PIPELINE...";
            btn.style.opacity = "0.7";
            await cargarDatos();
            setTimeout(() => {
                btn.innerText = "⚡ RE-EJECUTAR MATCHMAKING";
                btn.style.opacity = "1";
            }, 400);
        }

        // Carga inicial
        cargarDatos();
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/api/matchmaking")
def api_matchmaking():
    datos = ejecutar_pipeline_completo()
    return jsonify(datos)

@app.route("/api/estadisticas")
def api_estadisticas():
    df_raw = AnaliticaPartidas.cargar_jugadores_csv(RUTA_JUGADORES)
    tabla = AnaliticaPartidas.generar_reporte_roles(df_raw).to_dict(orient="records")
    return jsonify(tabla)


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", 5000))
    print(f"\n[+] Servidor Web Iniciado exitosamente en http://localhost:{puerto}")
    print("[+] Presiona CTRL+C para detener el servidor.\n")
    app.run(host="0.0.0.0", port=puerto, debug=False)
