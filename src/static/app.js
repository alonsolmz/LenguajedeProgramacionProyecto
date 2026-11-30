let currentMatchData = null;
let allPlayersData = [];
let allHeroesData = [];
let currentRoleFilter = "Todos";
let labRivalRoles = [];
let chartRolesInstance = null;
let chartHistogramaInstance = null;

// ============================================================================
// NAVEGACIÓN Y UTILIDADES
// ============================================================================
function cambiarVista(tabName) {
    document.querySelectorAll(".view-section").forEach(s => s.classList.remove("active"));
    document.querySelectorAll(".nav-tab").forEach(b => b.classList.remove("active"));

    document.getElementById(`vista-${tabName}`).classList.add("active");
    document.querySelector(`.nav-tab[data-tab="${tabName}"]`).classList.add("active");

    if (tabName === "jugadores") cargarPoolJugadores();
    if (tabName === "laboratorio") cargarCatalogoHeroes();
}

function mostrarToast(mensaje) {
    const container = document.getElementById("toast-container");
    const toast = document.createElement("div");
    toast.className = "toast";
    toast.innerText = mensaje;
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 3400);
}

function actualizarLabelsFiltros() {
    document.getElementById("lbl-ping").innerText = document.getElementById("slider-ping").value + " ms";
    document.getElementById("lbl-score").innerText = document.getElementById("slider-score").value + " pts";
}

// ============================================================================
// VISTA 1: ARENA MATCHMAKER
// ============================================================================
async function buscarPartida() {
    const pingMax = document.getElementById("slider-ping").value;
    const scoreMin = document.getElementById("slider-score").value;
    const modo = document.getElementById("select-modo").value;

    document.getElementById("resultado-simulacion").classList.add("hidden");

    try {
        const res = await fetch(`/api/matchmaking?ping_max=${pingMax}&score_min=${scoreMin}&modo=${modo}`);
        const data = await res.json();

        if (!res.ok) {
            mostrarToast("⚠️ " + (data.error || "Error al buscar partida."));
            return;
        }

        currentMatchData = data;
        allHeroesData = data.heroes_disponibles;
        renderizarMatch(data);
        renderizarAnalitica(data);
    } catch (err) {
        console.error(err);
        mostrarToast("Error de conexión con el servidor.");
    }
}

function renderizarMatch(data) {
    document.getElementById("status-pool-count").innerText = `${data.resumen_cola.total_recibidos} Jugadores en Pool`;
    document.getElementById("val-match-id").innerText = data.partida.id;
    document.getElementById("val-disparidad").innerText = `${data.partida.disparidad} pts`;
    document.getElementById("val-equidad").innerText = `${data.partida.equidad_pct}%`;
    document.getElementById("val-calificacion").innerText = `Calificación: ${data.partida.calificacion}`;
    document.getElementById("val-cola").innerText = `${data.resumen_cola.total_elegibles} / ${data.resumen_cola.total_recibidos}`;
    document.getElementById("val-descartados").innerText = `${data.resumen_cola.descartados} filtrados por ping/score`;

    // Barra de probabilidad
    document.getElementById("prob-azul-txt").innerText = `${data.partida.prob_azul}%`;
    document.getElementById("prob-rojo-txt").innerText = `${data.partida.prob_rojo}%`;
    document.getElementById("prob-bar-azul").style.width = `${data.partida.prob_azul}%`;
    document.getElementById("prob-bar-rojo").style.width = `${data.partida.prob_rojo}%`;

    renderizarEquipo("azul", data.equipo_azul);
    renderizarEquipo("rojo", data.equipo_rojo);
}

function renderizarEquipo(lado, equipo) {
    document.getElementById(`${lado}-nombre`).innerText = equipo.nombre;
    document.getElementById(`${lado}-score`).innerText = `Score Promedio: ${equipo.score_promedio}`;

    const listEl = document.getElementById(`${lado}-players`);
    listEl.innerHTML = "";

    equipo.miembros.forEach((m, idx) => {
        const opcionesHeroes = allHeroesData
            .map(h => `<option value="${h.nombre}" data-rol="${h.rol}" ${h.nombre === m.heroe ? "selected" : ""}>${h.nombre} (${h.rol})</option>`)
            .join("");

        listEl.innerHTML += `
            <div class="player-row">
                <div class="player-left">
                    <strong>${m.nickname}</strong>
                    <span class="role-tag role-${m.rol_preferido}">${m.rol_preferido}</span>
                    <select class="hero-select" onchange="cambiarHeroeDraft('${lado}', ${idx}, this)">
                        ${opcionesHeroes}
                    </select>
                </div>
                <div class="player-right">
                    <span>Score: <strong style="color:#FFF">${m.performance_score}</strong></span>
                    <span style="color:#34D399">${m.ping_ms}ms</span>
                </div>
            </div>
        `;
    });

    renderizarDiagnosticoLogico(lado, equipo.diagnostico_logico, equipo.counter_picks_recomendados);
}

function renderizarDiagnosticoLogico(lado, diag, counters) {
    let html = `<h4>🧠 Auditoría Táctica de Composición</h4>`;

    if (diag.es_balanceado) {
        html += `<p style="color:#34D399">✅ Escuadra tácticamente equilibrada (roles clave cubiertos).</p>`;
    } else {
        if (diag.roles_faltantes.length > 0) {
            html += `<p style="color:#F87171">⚠️ Roles críticos ausentes: <strong>${diag.roles_faltantes.join(", ")}</strong></p>`;
        }
        diag.alertas.forEach(a => {
            html += `<p style="color:#FBBF24">⚡ ${a}</p>`;
        });
    }

    if (diag.sinergias_activas.length > 0) {
        html += `<p style="color:#38BDF8; margin-top:4px;">🔗 ${diag.sinergias_activas[0]}</p>`;
    }

    if (counters && counters.length > 0) {
        html += `<h4 style="margin-top:10px;">⚔️ Counter-Picks Recomendados frente al Rival</h4>`;
        counters.forEach(c => {
            html += `<p>• Contra <strong>${c.amenaza_rival}</strong> → Elegir <strong>${c.rol_recomendado}</strong> (${c.heroes_sugeridos.join(", ")})</p>`;
        });
    }

    document.getElementById(`${lado}-logico`).innerHTML = html;
}

async function cambiarHeroeDraft(lado, idx, selectEl) {
    if (!currentMatchData) return;
    const opcion = selectEl.options[selectEl.selectedIndex];
    const nuevoHeroe = opcion.value;
    const nuevoRol = opcion.getAttribute("data-rol");

    const equipoObj = lado === "azul" ? currentMatchData.equipo_azul : currentMatchData.equipo_rojo;
    equipoObj.miembros[idx].heroe = nuevoHeroe;
    equipoObj.miembros[idx].rol_actual = nuevoRol;

    const rolesAzul = currentMatchData.equipo_azul.miembros.map(m => m.rol_actual || m.rol_preferido);
    const rolesRojo = currentMatchData.equipo_rojo.miembros.map(m => m.rol_actual || m.rol_preferido);

    const res = await fetch("/api/evaluar-draft", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ roles_azul: rolesAzul, roles_rojo: rolesRojo }),
    });
    const data = await res.json();

    renderizarDiagnosticoLogico("azul", data.azul.diagnostico, data.azul.counter_picks);
    renderizarDiagnosticoLogico("rojo", data.rojo.diagnostico, data.rojo.counter_picks);
    mostrarToast(`Draft actualizado: ${equipoObj.miembros[idx].nickname} ahora juega ${nuevoHeroe}`);
}

async function simularPartida() {
    if (!currentMatchData) return;
    const res = await fetch("/api/simular-partida", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            prob_azul: currentMatchData.partida.prob_azul,
            miembros_azul: currentMatchData.equipo_azul.miembros,
            miembros_rojo: currentMatchData.equipo_rojo.miembros,
        }),
    });
    const sim = await res.json();

    const banner = document.getElementById("resultado-simulacion");
    banner.classList.remove("hidden");
    banner.innerHTML = `
        <div>
            <span style="font-size:12px; color:#34D399; font-weight:700;">🏆 RESULTADO DE PARTIDA SIMULADA</span>
            <h3 style="font-family:'Rajdhani',sans-serif; font-size:22px; margin-top:2px;">Victoria para ${sim.ganador}</h3>
        </div>
        <div style="display:flex; gap:20px; font-size:14px;">
            <span>Marcador: <strong>${sim.marcador}</strong></span>
            <span>Duración: <strong>${sim.duracion}</strong></span>
            <span>MVP: <strong style="color:#FBBF24">⭐ ${sim.mvp}</strong> (${sim.mvp_score} pts)</span>
        </div>
    `;
    mostrarToast(`Partida simulada: ¡Victoria para ${sim.ganador}!`);
}

// ============================================================================
// VISTA 2: POOL DE JUGADORES Y REGISTRO
// ============================================================================
async function cargarPoolJugadores() {
    const pingMax = document.getElementById("slider-ping").value;
    const scoreMin = document.getElementById("slider-score").value;
    const res = await fetch(`/api/jugadores?ping_max=${pingMax}&score_min=${scoreMin}`);
    allPlayersData = await res.json();
    document.getElementById("status-pool-count").innerText = `${allPlayersData.length} Jugadores en Pool`;
    filtrarTablaJugadores();
}

function setFiltroRol(rol, btnEl) {
    currentRoleFilter = rol;
    document.querySelectorAll("#filtros-rol-pool .filter-btn").forEach(b => b.classList.remove("active"));
    btnEl.classList.add("active");
    filtrarTablaJugadores();
}

function filtrarTablaJugadores() {
    const query = document.getElementById("input-buscar-jugador").value.toLowerCase();
    const filtrados = allPlayersData.filter(j => {
        const matchNombre = j.nickname.toLowerCase().includes(query) || j.id_jugador.toLowerCase().includes(query);
        const matchRol = currentRoleFilter === "Todos" || j.rol_preferido === currentRoleFilter;
        return matchNombre && matchRol;
    });

    const tbody = document.getElementById("tbody-jugadores");
    tbody.innerHTML = "";
    filtrados.forEach(j => {
        const estadoPill = j.elegible
            ? `<span class="status-pill status-ok">Elegible</span>`
            : `<span class="status-pill status-no">Filtrado</span>`;
        tbody.innerHTML += `
            <tr>
                <td style="color:#94A3B8">${j.id_jugador}</td>
                <td><strong>${j.nickname}</strong></td>
                <td><span class="role-tag role-${j.rol_preferido}">${j.rol_preferido}</span></td>
                <td>${j.mmr_base}</td>
                <td>${j.kda}</td>
                <td style="color:#34D399">${(j.winrate * 100).toFixed(1)}%</td>
                <td>${j.ping_ms} ms</td>
                <td><strong style="color:#38BDF8">${j.performance_score}</strong></td>
                <td>${estadoPill}</td>
            </tr>
        `;
    });
}

function abrirModalJugador() {
    document.getElementById("modal-jugador").classList.remove("hidden");
}

function cerrarModalJugador() {
    document.getElementById("modal-jugador").classList.add("hidden");
}

async function guardarNuevoJugador(event) {
    event.preventDefault();
    const payload = {
        nickname: document.getElementById("new-nick").value,
        rol_preferido: document.getElementById("new-rol").value,
        mmr_base: document.getElementById("new-mmr").value,
        ping_ms: document.getElementById("new-ping").value,
        victorias: document.getElementById("new-wins").value,
        derrotas: document.getElementById("new-losses").value,
        kills: document.getElementById("new-kills").value,
        deaths: document.getElementById("new-deaths").value,
        assists: document.getElementById("new-assists").value,
    };

    const res = await fetch("/api/jugadores", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
    });

    if (res.ok) {
        const resp = await res.json();
        cerrarModalJugador();
        document.getElementById("form-nuevo-jugador").reset();
        mostrarToast(`✅ Jugador ${resp.jugador.nickname} registrado (Score: ${resp.jugador.performance_score})`);
        await cargarPoolJugadores();
        await buscarPartida();
    } else {
        mostrarToast("❌ Error al registrar el jugador.");
    }
}

// ============================================================================
// VISTA 3: LABORATORIO TÁCTICO Y CATÁLOGO DE HÉROES
// ============================================================================
async function cargarCatalogoHeroes() {
    if (allHeroesData.length === 0) {
        const res = await fetch("/api/heroes");
        allHeroesData = await res.json();
    }
    const grid = document.getElementById("heroes-catalog-grid");
    grid.innerHTML = "";
    allHeroesData.forEach(h => {
        grid.innerHTML += `
            <div class="hero-card">
                <div class="hero-card-top">
                    <strong>${h.nombre}</strong>
                    <span class="role-tag role-${h.rol}">${h.rol}</span>
                </div>
                <p style="color:#94A3B8; margin-bottom:4px;">Arquetipo: <span style="color:#FFF">${h.arquetipo}</span></p>
                <p style="color:#34D399;">▲ Fuerte vs: ${h.fuerte_contra}</p>
                <p style="color:#F87171;">▼ Débil vs: ${h.debil_contra}</p>
            </div>
        `;
    });
}

function agregarRolLab(rol) {
    if (labRivalRoles.length >= 5) {
        mostrarToast("La escuadra rival ya tiene el máximo de 5 roles.");
        return;
    }
    labRivalRoles.push(rol);
    actualizarLabUI();
}

function quitarRolLab(idx) {
    labRivalRoles.splice(idx, 1);
    actualizarLabUI();
}

function limpiarDraftLab() {
    labRivalRoles = [];
    actualizarLabUI();
}

async function actualizarLabUI() {
    const slotsEl = document.getElementById("lab-rival-slots");
    if (labRivalRoles.length === 0) {
        slotsEl.innerHTML = `<span class="empty-slot">Haz clic en los roles de arriba para armar la escuadra rival (0/5)</span>`;
        document.getElementById("lab-diagnosis-result").innerHTML = `
            <h4>Diagnóstico Táctico en Tiempo Real</h4>
            <p class="muted-text">Agrega al menos un rol rival para deducir alertas de composición y counter-picks recomendados.</p>
        `;
        return;
    }

    slotsEl.innerHTML = labRivalRoles
        .map((r, i) => `<span class="slot-chip role-${r}">${r} <button onclick="quitarRolLab(${i})">✕</button></span>`)
        .join("");

    const res = await fetch("/api/evaluar-draft", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ roles_azul: [], roles_rojo: labRivalRoles }),
    });
    const data = await res.json();
    const diagRival = data.rojo.diagnostico;
    const countersParaGanar = data.azul.counter_picks;

    let html = `<h4>Análisis de Debilidades Rivales (${labRivalRoles.length}/5)</h4>`;
    if (diagRival.roles_faltantes.length > 0) {
        html += `<p style="color:#FBBF24">• El rival carece de: <strong>${diagRival.roles_faltantes.join(", ")}</strong></p>`;
    } else {
        html += `<p style="color:#34D399">• El rival tiene cobertura de roles esenciales completa.</p>`;
    }
    diagRival.alertas.forEach(a => {
        html += `<p style="color:#F87171">• Alerta rival: ${a}</p>`;
    });

    if (countersParaGanar.length > 0) {
        html += `<h4 style="margin-top:12px;">⚔️ Estrategia Óptima para Contrarrestar</h4>`;
        countersParaGanar.forEach(c => {
            html += `<p>• Frente a su <strong>${c.amenaza_rival}</strong> → Selecciona <strong>${c.rol_recomendado}</strong> (Recomendados: <span style="color:#38BDF8">${c.heroes_sugeridos.join(", ")}</span>)</p>`;
        });
    }

    document.getElementById("lab-diagnosis-result").innerHTML = html;
}

// ============================================================================
// VISTA 4: ANALÍTICA GLOBAL Y GRÁFICOS (CHART.JS)
// ============================================================================
function renderizarAnalitica(data) {
    const stats = data.analitica_numpy;
    document.getElementById("ana-media").innerText = stats.media;
    document.getElementById("ana-mediana").innerText = stats.mediana;
    document.getElementById("ana-std").innerText = stats.desviacion_std;
    document.getElementById("ana-var").innerText = stats.varianza;
    document.getElementById("ana-percentiles").innerText = `${stats.percentil_25} - ${stats.percentil_75}`;
    document.getElementById("ana-extremos").innerText = `${stats.min} / ${stats.max}`;

    // Tabla de roles
    const tbody = document.getElementById("tbody-roles-analitica");
    tbody.innerHTML = "";
    data.analitica_pandas_roles.forEach(r => {
        tbody.innerHTML += `
            <tr>
                <td><span class="role-tag role-${r.rol_preferido}">${r.rol_preferido}</span></td>
                <td><strong>${r.total_jugadores}</strong></td>
                <td>${r.promedio_mmr}</td>
                <td style="color:#34D399">${r.promedio_winrate}%</td>
                <td>${r.ping_promedio} ms</td>
            </tr>
        `;
    });

    // Gráfico 1: Winrate por Rol
    const labelsRoles = data.analitica_pandas_roles.map(r => r.rol_preferido);
    const dataWinrate = data.analitica_pandas_roles.map(r => r.promedio_winrate);
    const dataPing = data.analitica_pandas_roles.map(r => r.ping_promedio);

    if (chartRolesInstance) chartRolesInstance.destroy();
    const ctxRoles = document.getElementById("chart-roles").getContext("2d");
    chartRolesInstance = new Chart(ctxRoles, {
        type: "bar",
        data: {
            labels: labelsRoles,
            datasets: [
                {
                    label: "Winrate Promedio (%)",
                    data: dataWinrate,
                    backgroundColor: "rgba(56, 189, 248, 0.7)",
                    borderColor: "#38BDF8",
                    borderWidth: 1,
                    borderRadius: 6,
                },
                {
                    label: "Ping Promedio (ms)",
                    data: dataPing,
                    backgroundColor: "rgba(245, 158, 11, 0.65)",
                    borderColor: "#F59E0B",
                    borderWidth: 1,
                    borderRadius: 6,
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { labels: { color: "#CBD5E1" } } },
            scales: {
                x: { ticks: { color: "#94A3B8" }, grid: { color: "#1E293B" } },
                y: { ticks: { color: "#94A3B8" }, grid: { color: "#1E293B" } }
            }
        }
    });

    // Gráfico 2: Histograma de Scores
    const labelsHist = data.histograma_scores.map(h => h.rango);
    const countsHist = data.histograma_scores.map(h => h.cantidad);

    if (chartHistogramaInstance) chartHistogramaInstance.destroy();
    const ctxHist = document.getElementById("chart-histograma").getContext("2d");
    chartHistogramaInstance = new Chart(ctxHist, {
        type: "line",
        data: {
            labels: labelsHist,
            datasets: [{
                label: "Jugadores por Rango de Score",
                data: countsHist,
                fill: true,
                backgroundColor: "rgba(16, 185, 129, 0.2)",
                borderColor: "#10B981",
                tension: 0.35,
                pointBackgroundColor: "#34D399",
                pointRadius: 5,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { labels: { color: "#CBD5E1" } } },
            scales: {
                x: { ticks: { color: "#94A3B8" }, grid: { color: "#1E293B" } },
                y: { beginAtZero: true, ticks: { color: "#94A3B8", stepSize: 2 }, grid: { color: "#1E293B" } }
            }
        }
    });
}

// ============================================================================
// INICIALIZACIÓN
// ============================================================================
window.addEventListener("DOMContentLoaded", () => {
    actualizarLabelsFiltros();
    buscarPartida();
});
