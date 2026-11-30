/**
 * NEXUS ARENA - Frontend Application Script
 * Safe DOM manipulation, XSS sanitization, and responsive SPA views.
 */
let currentMatchData = null;
let allPlayersData = [];
let allHeroesData = [];
let currentRoleFilter = "Todos";
let labRivalRoles = [];
let chartRolesInstance = null;
let chartHistogramaInstance = null;

// ============================================================================
// SANITIZACIÓN XSS Y UTILIDADES SEGURAS
// ============================================================================
function escapeHTML(str) {
    if (str === null || str === undefined) return "";
    return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

function mostrarToast(mensaje) {
    const container = document.getElementById("toast-container");
    if (!container) return;
    const toast = document.createElement("div");
    toast.className = "toast";
    toast.textContent = mensaje;
    container.appendChild(toast);
    setTimeout(() => {
        if (toast.parentNode) {
            toast.parentNode.removeChild(toast);
        }
    }, 3500);
}

function cambiarVista(tabName) {
    document.querySelectorAll(".view-section").forEach(s => s.classList.remove("active"));
    document.querySelectorAll(".nav-tab").forEach(b => b.classList.remove("active"));

    const targetSection = document.getElementById(`vista-${tabName}`);
    const targetTab = document.querySelector(`.nav-tab[data-tab="${tabName}"]`);
    if (targetSection) targetSection.classList.add("active");
    if (targetTab) targetTab.classList.add("active");

    if (tabName === "jugadores") cargarPoolJugadores();
    if (tabName === "laboratorio") cargarCatalogoHeroes();
}

function actualizarLabelsFiltros() {
    const sliderPing = document.getElementById("slider-ping");
    const sliderScore = document.getElementById("slider-score");
    const lblPing = document.getElementById("lbl-ping");
    const lblScore = document.getElementById("lbl-score");
    if (sliderPing && lblPing) lblPing.textContent = `${sliderPing.value} ms`;
    if (sliderScore && lblScore) lblScore.textContent = `${sliderScore.value} pts`;
}

// ============================================================================
// VISTA 1: ARENA MATCHMAKER
// ============================================================================
async function buscarPartida() {
    const sliderPing = document.getElementById("slider-ping");
    const sliderScore = document.getElementById("slider-score");
    const selectModo = document.getElementById("select-modo");
    const resSim = document.getElementById("resultado-simulacion");

    if (resSim) resSim.classList.add("hidden");

    const pingMax = sliderPing ? sliderPing.value : "70";
    const scoreMin = sliderScore ? sliderScore.value : "1400";
    const modo = selectModo ? selectModo.value : "role_queue";

    try {
        const res = await fetch(`/api/matchmaking?ping_max=${encodeURIComponent(pingMax)}&score_min=${encodeURIComponent(scoreMin)}&modo=${encodeURIComponent(modo)}`);
        const data = await res.json();

        if (!res.ok) {
            mostrarToast("⚠️ " + (data.error || "Error al buscar partida."));
            return;
        }

        currentMatchData = data;
        allHeroesData = Array.isArray(data.heroes_disponibles) ? data.heroes_disponibles : [];
        renderizarMatch(data);
        renderizarAnalitica(data);
    } catch (err) {
        console.error(err);
        mostrarToast("Error de conexión con el servidor.");
    }
}

function renderizarMatch(data) {
    const setText = (id, val) => {
        const el = document.getElementById(id);
        if (el) el.textContent = val;
    };

    setText("status-pool-count", `${data.resumen_cola.total_recibidos} Jugadores en Pool`);
    setText("val-match-id", data.partida.id);
    setText("val-disparidad", `${data.partida.disparidad} pts`);
    setText("val-equidad", `${data.partida.equidad_pct}%`);
    setText("val-calificacion", `Calificación: ${data.partida.calificacion}`);
    setText("val-cola", `${data.resumen_cola.total_elegibles} / ${data.resumen_cola.total_recibidos}`);
    setText("val-descartados", `${data.resumen_cola.descartados} filtrados por ping/score`);

    setText("prob-azul-txt", `${data.partida.prob_azul}%`);
    setText("prob-rojo-txt", `${data.partida.prob_rojo}%`);

    const barAzul = document.getElementById("prob-bar-azul");
    const barRojo = document.getElementById("prob-bar-rojo");
    if (barAzul) barAzul.style.width = `${data.partida.prob_azul}%`;
    if (barRojo) barRojo.style.width = `${data.partida.prob_rojo}%`;

    renderizarEquipo("azul", data.equipo_azul);
    renderizarEquipo("rojo", data.equipo_rojo);
}

function renderizarEquipo(lado, equipo) {
    const nombreEl = document.getElementById(`${lado}-nombre`);
    const scoreEl = document.getElementById(`${lado}-score`);
    const listEl = document.getElementById(`${lado}-players`);

    if (nombreEl) nombreEl.textContent = equipo.nombre;
    if (scoreEl) scoreEl.textContent = `Score Promedio: ${equipo.score_promedio}`;
    if (!listEl) return;

    listEl.innerHTML = "";

    equipo.miembros.forEach((m, idx) => {
        const row = document.createElement("div");
        row.className = "player-row";

        const left = document.createElement("div");
        left.className = "player-left";

        const nick = document.createElement("strong");
        nick.textContent = m.nickname;

        const roleTag = document.createElement("span");
        roleTag.className = `role-tag role-${escapeHTML(m.rol_preferido)}`;
        roleTag.textContent = m.rol_preferido;

        const select = document.createElement("select");
        select.className = "hero-select";
        select.dataset.lado = lado;
        select.dataset.idx = String(idx);

        allHeroesData.forEach(h => {
            const opt = document.createElement("option");
            opt.value = h.nombre;
            opt.dataset.rol = h.rol;
            opt.textContent = `${h.nombre} (${h.rol})`;
            if (h.nombre === m.heroe) opt.selected = true;
            select.appendChild(opt);
        });

        select.addEventListener("change", (e) => cambiarHeroeDraft(lado, idx, e.target));

        left.appendChild(nick);
        left.appendChild(roleTag);
        left.appendChild(select);

        const right = document.createElement("div");
        right.className = "player-right";
        right.innerHTML = `<span>Score: <strong style="color:#FFF">${escapeHTML(m.performance_score)}</strong></span><span style="color:#34D399">${escapeHTML(m.ping_ms)}ms</span>`;

        row.appendChild(left);
        row.appendChild(right);
        listEl.appendChild(row);
    });

    renderizarDiagnosticoLogico(lado, equipo.diagnostico_logico, equipo.counter_picks_recomendados);
}

function renderizarDiagnosticoLogico(lado, diag, counters) {
    const panel = document.getElementById(`${lado}-logico`);
    if (!panel) return;
    panel.innerHTML = "";

    const h4 = document.createElement("h4");
    h4.textContent = "🧠 Auditoría Táctica de Composición";
    panel.appendChild(h4);

    if (diag.es_balanceado) {
        const pOk = document.createElement("p");
        pOk.style.color = "#34D399";
        pOk.textContent = "✅ Escuadra tácticamente equilibrada (roles clave cubiertos).";
        panel.appendChild(pOk);
    } else {
        if (diag.roles_faltantes && diag.roles_faltantes.length > 0) {
            const pWarn = document.createElement("p");
            pWarn.style.color = "#F87171";
            pWarn.textContent = `⚠️ Roles críticos ausentes: ${diag.roles_faltantes.join(", ")}`;
            panel.appendChild(pWarn);
        }
        if (diag.alertas && Array.isArray(diag.alertas)) {
            diag.alertas.forEach(a => {
                const pAlert = document.createElement("p");
                pAlert.style.color = "#FBBF24";
                pAlert.textContent = `⚡ ${a}`;
                panel.appendChild(pAlert);
            });
        }
    }

    if (diag.sinergias_activas && diag.sinergias_activas.length > 0) {
        const pSin = document.createElement("p");
        pSin.style.color = "#38BDF8";
        pSin.style.marginTop = "4px";
        pSin.textContent = `🔗 ${diag.sinergias_activas[0]}`;
        panel.appendChild(pSin);
    }

    if (counters && counters.length > 0) {
        const h4C = document.createElement("h4");
        h4C.style.marginTop = "10px";
        h4C.textContent = "⚔️ Counter-Picks Recomendados frente al Rival";
        panel.appendChild(h4C);

        counters.forEach(c => {
            const pC = document.createElement("p");
            pC.textContent = `• Contra ${c.amenaza_rival} → Elegir ${c.rol_recomendado} (${c.heroes_sugeridos.join(", ")})`;
            panel.appendChild(pC);
        });
    }
}

async function cambiarHeroeDraft(lado, idx, selectEl) {
    if (!currentMatchData || !selectEl) return;
    const opcion = selectEl.options[selectEl.selectedIndex];
    const nuevoHeroe = opcion.value;
    const nuevoRol = opcion.getAttribute("data-rol");

    const equipoObj = lado === "azul" ? currentMatchData.equipo_azul : currentMatchData.equipo_rojo;
    equipoObj.miembros[idx].heroe = nuevoHeroe;
    equipoObj.miembros[idx].rol_actual = nuevoRol;

    const rolesAzul = currentMatchData.equipo_azul.miembros.map(m => m.rol_actual || m.rol_preferido);
    const rolesRojo = currentMatchData.equipo_rojo.miembros.map(m => m.rol_actual || m.rol_preferido);

    try {
        const res = await fetch("/api/evaluar-draft", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ roles_azul: rolesAzul, roles_rojo: rolesRojo }),
        });
        const data = await res.json();
        renderizarDiagnosticoLogico("azul", data.azul.diagnostico, data.azul.counter_picks);
        renderizarDiagnosticoLogico("rojo", data.rojo.diagnostico, data.rojo.counter_picks);
        mostrarToast(`Draft actualizado: ${equipoObj.miembros[idx].nickname} ahora juega ${nuevoHeroe}`);
    } catch (err) {
        console.error(err);
    }
}

async function simularPartida() {
    if (!currentMatchData) return;
    try {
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
        if (banner) {
            banner.classList.remove("hidden");
            banner.innerHTML = "";

            const d1 = document.createElement("div");
            d1.innerHTML = `<span style="font-size:12px; color:#34D399; font-weight:700;">🏆 RESULTADO DE PARTIDA SIMULADA</span><h3 style="font-family:'Rajdhani',sans-serif; font-size:22px; margin-top:2px;">Victoria para ${escapeHTML(sim.ganador)}</h3>`;

            const d2 = document.createElement("div");
            d2.style.display = "flex";
            d2.style.gap = "20px";
            d2.style.fontSize = "14px";
            d2.innerHTML = `<span>Marcador: <strong>${escapeHTML(sim.marcador)}</strong></span><span>Duración: <strong>${escapeHTML(sim.duracion)}</strong></span><span>MVP: <strong style="color:#FBBF24">⭐ ${escapeHTML(sim.mvp)}</strong> (${escapeHTML(sim.mvp_score)} pts)</span>`;

            banner.appendChild(d1);
            banner.appendChild(d2);
        }
        mostrarToast(`Partida simulada: ¡Victoria para ${sim.ganador}!`);
    } catch (err) {
        console.error(err);
    }
}

// ============================================================================
// VISTA 2: POOL DE JUGADORES Y REGISTRO
// ============================================================================
async function cargarPoolJugadores() {
    const sliderPing = document.getElementById("slider-ping");
    const sliderScore = document.getElementById("slider-score");
    const pingMax = sliderPing ? sliderPing.value : "70";
    const scoreMin = sliderScore ? sliderScore.value : "1400";

    try {
        const res = await fetch(`/api/jugadores?ping_max=${encodeURIComponent(pingMax)}&score_min=${encodeURIComponent(scoreMin)}`);
        allPlayersData = await res.json();
        const countEl = document.getElementById("status-pool-count");
        if (countEl) countEl.textContent = `${allPlayersData.length} Jugadores en Pool`;
        filtrarTablaJugadores();
    } catch (err) {
        console.error(err);
    }
}

function setFiltroRol(rol, btnEl) {
    currentRoleFilter = rol;
    document.querySelectorAll("#filtros-rol-pool .filter-btn").forEach(b => b.classList.remove("active"));
    if (btnEl) btnEl.classList.add("active");
    filtrarTablaJugadores();
}

function filtrarTablaJugadores() {
    const input = document.getElementById("input-buscar-jugador");
    const query = input ? input.value.toLowerCase().trim() : "";

    const filtrados = allPlayersData.filter(j => {
        const nick = (j.nickname || "").toLowerCase();
        const id = (j.id_jugador || "").toLowerCase();
        const matchNombre = nick.includes(query) || id.includes(query);
        const matchRol = currentRoleFilter === "Todos" || j.rol_preferido === currentRoleFilter;
        return matchNombre && matchRol;
    });

    const tbody = document.getElementById("tbody-jugadores");
    if (!tbody) return;
    tbody.innerHTML = "";

    filtrados.forEach(j => {
        const tr = document.createElement("tr");

        const tdId = document.createElement("td");
        tdId.style.color = "#94A3B8";
        tdId.textContent = j.id_jugador;

        const tdNick = document.createElement("td");
        const bNick = document.createElement("strong");
        bNick.textContent = j.nickname;
        tdNick.appendChild(bNick);

        const tdRol = document.createElement("td");
        const spRol = document.createElement("span");
        spRol.className = `role-tag role-${escapeHTML(j.rol_preferido)}`;
        spRol.textContent = j.rol_preferido;
        tdRol.appendChild(spRol);

        const tdMmr = document.createElement("td");
        tdMmr.textContent = j.mmr_base;

        const tdKda = document.createElement("td");
        tdKda.textContent = j.kda;

        const tdWin = document.createElement("td");
        tdWin.style.color = "#34D399";
        tdWin.textContent = `${(Number(j.winrate) * 100).toFixed(1)}%`;

        const tdPing = document.createElement("td");
        tdPing.textContent = `${j.ping_ms} ms`;

        const tdScore = document.createElement("td");
        const bScore = document.createElement("strong");
        bScore.style.color = "#38BDF8";
        bScore.textContent = j.performance_score;
        tdScore.appendChild(bScore);

        const tdEst = document.createElement("td");
        const spEst = document.createElement("span");
        spEst.className = j.elegible ? "status-pill status-ok" : "status-pill status-no";
        spEst.textContent = j.elegible ? "Elegible" : "Filtrado";
        tdEst.appendChild(spEst);

        tr.appendChild(tdId);
        tr.appendChild(tdNick);
        tr.appendChild(tdRol);
        tr.appendChild(tdMmr);
        tr.appendChild(tdKda);
        tr.appendChild(tdWin);
        tr.appendChild(tdPing);
        tr.appendChild(tdScore);
        tr.appendChild(tdEst);

        tbody.appendChild(tr);
    });
}

function abrirModalJugador() {
    const modal = document.getElementById("modal-jugador");
    if (modal) modal.classList.remove("hidden");
}

function cerrarModalJugador() {
    const modal = document.getElementById("modal-jugador");
    if (modal) modal.classList.add("hidden");
}

async function guardarNuevoJugador(e) {
    if (e && e.preventDefault) e.preventDefault();
    const val = (id) => {
        const el = document.getElementById(id);
        return el ? el.value : "";
    };

    const payload = {
        nickname: val("new-nick"),
        rol_preferido: val("new-rol"),
        mmr_base: val("new-mmr"),
        ping_ms: val("new-ping"),
        victorias: val("new-wins"),
        derrotas: val("new-losses"),
        kills: val("new-kills"),
        deaths: val("new-deaths"),
        assists: val("new-assists"),
    };

    try {
        const res = await fetch("/api/jugadores", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });

        if (res.ok) {
            const resp = await res.json();
            cerrarModalJugador();
            const form = document.getElementById("form-nuevo-jugador");
            if (form) form.reset();
            mostrarToast(`✅ Jugador ${resp.jugador.nickname} registrado (Score: ${resp.jugador.performance_score})`);
            await cargarPoolJugadores();
            await buscarPartida();
        } else {
            const errData = await res.json();
            mostrarToast("❌ " + (errData.error || "Error al registrar el jugador."));
        }
    } catch (err) {
        console.error(err);
        mostrarToast("Error de conexión al registrar jugador.");
    }
}

// ============================================================================
// VISTA 3: LABORATORIO TÁCTICO Y CATÁLOGO DE HÉROES
// ============================================================================
async function cargarCatalogoHeroes() {
    if (allHeroesData.length === 0) {
        try {
            const res = await fetch("/api/heroes");
            allHeroesData = await res.json();
        } catch (err) {
            console.error(err);
        }
    }

    const grid = document.getElementById("heroes-catalog-grid");
    if (!grid) return;
    grid.innerHTML = "";

    allHeroesData.forEach(h => {
        const card = document.createElement("div");
        card.className = "hero-card";

        const top = document.createElement("div");
        top.className = "hero-card-top";

        const bNom = document.createElement("strong");
        bNom.textContent = h.nombre;

        const spRol = document.createElement("span");
        spRol.className = `role-tag role-${escapeHTML(h.rol)}`;
        spRol.textContent = h.rol;

        top.appendChild(bNom);
        top.appendChild(spRol);

        const pArq = document.createElement("p");
        pArq.style.color = "#94A3B8";
        pArq.style.marginBottom = "4px";
        pArq.textContent = `Arquetipo: ${h.arquetipo}`;

        const pFuerte = document.createElement("p");
        pFuerte.style.color = "#34D399";
        pFuerte.textContent = `▲ Fuerte vs: ${h.fuerte_contra}`;

        const pDebil = document.createElement("p");
        pDebil.style.color = "#F87171";
        pDebil.textContent = `▼ Débil vs: ${h.debil_contra}`;

        card.appendChild(top);
        card.appendChild(pArq);
        card.appendChild(pFuerte);
        card.appendChild(pDebil);
        grid.appendChild(card);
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
    const diagEl = document.getElementById("lab-diagnosis-result");
    if (!slotsEl || !diagEl) return;

    if (labRivalRoles.length === 0) {
        slotsEl.innerHTML = `<span class="empty-slot">Haz clic en los roles de arriba para armar la escuadra rival (0/5)</span>`;
        diagEl.innerHTML = `<h4>Diagnóstico Táctico en Tiempo Real</h4><p class="muted-text">Agrega al menos un rol rival para deducir alertas de composición y counter-picks recomendados.</p>`;
        return;
    }

    slotsEl.innerHTML = "";
    labRivalRoles.forEach((r, i) => {
        const chip = document.createElement("span");
        chip.className = `slot-chip role-${escapeHTML(r)}`;
        chip.textContent = `${r} `;

        const btnRemove = document.createElement("button");
        btnRemove.type = "button";
        btnRemove.textContent = "✕";
        btnRemove.addEventListener("click", () => quitarRolLab(i));

        chip.appendChild(btnRemove);
        slotsEl.appendChild(chip);
    });

    try {
        const res = await fetch("/api/evaluar-draft", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ roles_azul: [], roles_rojo: labRivalRoles }),
        });
        const data = await res.json();
        const diagRival = data.rojo.diagnostico;
        const countersParaGanar = data.azul.counter_picks;

        diagEl.innerHTML = "";

        const h4Title = document.createElement("h4");
        h4Title.textContent = `Análisis de Debilidades Rivales (${labRivalRoles.length}/5)`;
        diagEl.appendChild(h4Title);

        const pRoles = document.createElement("p");
        if (diagRival.roles_faltantes && diagRival.roles_faltantes.length > 0) {
            pRoles.style.color = "#FBBF24";
            pRoles.textContent = `• El rival carece de: ${diagRival.roles_faltantes.join(", ")}`;
        } else {
            pRoles.style.color = "#34D399";
            pRoles.textContent = "• El rival tiene cobertura de roles esenciales completa.";
        }
        diagEl.appendChild(pRoles);

        if (diagRival.alertas && Array.isArray(diagRival.alertas)) {
            diagRival.alertas.forEach(a => {
                const pAlert = document.createElement("p");
                pAlert.style.color = "#F87171";
                pAlert.textContent = `• Alerta rival: ${a}`;
                diagEl.appendChild(pAlert);
            });
        }

        if (countersParaGanar && countersParaGanar.length > 0) {
            const h4Strat = document.createElement("h4");
            h4Strat.style.marginTop = "12px";
            h4Strat.textContent = "⚔️ Estrategia Óptima para Contrarrestar";
            diagEl.appendChild(h4Strat);

            countersParaGanar.forEach(c => {
                const pC = document.createElement("p");
                pC.textContent = `• Frente a su ${c.amenaza_rival} → Selecciona ${c.rol_recomendado} (Recomendados: ${c.heroes_sugeridos.join(", ")})`;
                diagEl.appendChild(pC);
            });
        }
    } catch (err) {
        console.error(err);
    }
}

// ============================================================================
// VISTA 4: ANALÍTICA GLOBAL Y GRÁFICOS (CHART.JS)
// ============================================================================
function renderizarAnalitica(data) {
    const stats = data.analitica_numpy;
    const setText = (id, val) => {
        const el = document.getElementById(id);
        if (el) el.textContent = val;
    };

    setText("ana-media", stats.media);
    setText("ana-mediana", stats.mediana);
    setText("ana-std", stats.desviacion_std);
    setText("ana-var", stats.varianza);
    setText("ana-percentiles", `${stats.percentil_25} - ${stats.percentil_75}`);
    setText("ana-extremos", `${stats.min} / ${stats.max}`);

    const tbody = document.getElementById("tbody-roles-analitica");
    if (tbody) {
        tbody.innerHTML = "";
        data.analitica_pandas_roles.forEach(r => {
            const tr = document.createElement("tr");

            const tdRol = document.createElement("td");
            const spRol = document.createElement("span");
            spRol.className = `role-tag role-${escapeHTML(r.rol_preferido)}`;
            spRol.textContent = r.rol_preferido;
            tdRol.appendChild(spRol);

            const tdTot = document.createElement("td");
            const bTot = document.createElement("strong");
            bTot.textContent = r.total_jugadores;
            tdTot.appendChild(bTot);

            const tdMmr = document.createElement("td");
            tdMmr.textContent = r.promedio_mmr;

            const tdWin = document.createElement("td");
            tdWin.style.color = "#34D399";
            tdWin.textContent = `${r.promedio_winrate}%`;

            const tdPing = document.createElement("td");
            tdPing.textContent = `${r.ping_promedio} ms`;

            tr.appendChild(tdRol);
            tr.appendChild(tdTot);
            tr.appendChild(tdMmr);
            tr.appendChild(tdWin);
            tr.appendChild(tdPing);
            tbody.appendChild(tr);
        });
    }

    // Gráfico 1: Winrate por Rol
    const canvasRoles = document.getElementById("chart-roles");
    if (canvasRoles) {
        const labelsRoles = data.analitica_pandas_roles.map(r => r.rol_preferido);
        const dataWinrate = data.analitica_pandas_roles.map(r => r.promedio_winrate);
        const dataPing = data.analitica_pandas_roles.map(r => r.ping_promedio);

        if (chartRolesInstance) chartRolesInstance.destroy();
        const ctxRoles = canvasRoles.getContext("2d");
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
    }

    // Gráfico 2: Histograma de Scores
    const canvasHist = document.getElementById("chart-histograma");
    if (canvasHist && Array.isArray(data.histograma_scores)) {
        const labelsHist = data.histograma_scores.map(h => h.rango);
        const countsHist = data.histograma_scores.map(h => h.cantidad);

        if (chartHistogramaInstance) chartHistogramaInstance.destroy();
        const ctxHist = canvasHist.getContext("2d");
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
}

// ============================================================================
// REGISTRO DE EVENT LISTENERS (SIN INLINE HANDLERS)
// ============================================================================
function inicializarEventListeners() {
    // Tabs de navegación
    const tabArena = document.getElementById("tab-btn-arena");
    const tabJugadores = document.getElementById("tab-btn-jugadores");
    const tabLab = document.getElementById("tab-btn-laboratorio");
    const tabAnalitica = document.getElementById("tab-btn-analitica");

    if (tabArena) tabArena.addEventListener("click", () => cambiarVista("arena"));
    if (tabJugadores) tabJugadores.addEventListener("click", () => cambiarVista("jugadores"));
    if (tabLab) tabLab.addEventListener("click", () => cambiarVista("laboratorio"));
    if (tabAnalitica) tabAnalitica.addEventListener("click", () => cambiarVista("analitica"));

    // Controles de Matchmaking
    const selectModo = document.getElementById("select-modo");
    const sliderPing = document.getElementById("slider-ping");
    const sliderScore = document.getElementById("slider-score");
    const btnBuscar = document.getElementById("btn-buscar-partida");
    const btnSimular = document.getElementById("btn-simular-partida");

    if (selectModo) selectModo.addEventListener("change", buscarPartida);
    if (sliderPing) {
        sliderPing.addEventListener("input", actualizarLabelsFiltros);
        sliderPing.addEventListener("change", buscarPartida);
    }
    if (sliderScore) {
        sliderScore.addEventListener("input", actualizarLabelsFiltros);
        sliderScore.addEventListener("change", buscarPartida);
    }
    if (btnBuscar) btnBuscar.addEventListener("click", buscarPartida);
    if (btnSimular) btnSimular.addEventListener("click", simularPartida);

    // Búsqueda y filtros de Pool
    const inputBuscar = document.getElementById("input-buscar-jugador");
    if (inputBuscar) inputBuscar.addEventListener("input", filtrarTablaJugadores);

    document.querySelectorAll("#filtros-rol-pool .filter-btn").forEach(btn => {
        btn.addEventListener("click", () => setFiltroRol(btn.getAttribute("data-rol"), btn));
    });

    // Modal nuevo jugador
    const btnAbrirModal = document.getElementById("btn-abrir-modal-jugador");
    const btnCerrarModal = document.getElementById("btn-cerrar-modal-jugador");
    const btnCancelModal = document.getElementById("btn-cancelar-modal-jugador");
    const formNuevo = document.getElementById("form-nuevo-jugador");

    if (btnAbrirModal) btnAbrirModal.addEventListener("click", abrirModalJugador);
    if (btnCerrarModal) btnCerrarModal.addEventListener("click", cerrarModalJugador);
    if (btnCancelModal) btnCancelModal.addEventListener("click", cerrarModalJugador);
    if (formNuevo) formNuevo.addEventListener("submit", guardarNuevoJugador);

    // Laboratorio de Draft
    const btnLimpiarDraft = document.getElementById("btn-limpiar-draft-lab");
    if (btnLimpiarDraft) btnLimpiarDraft.addEventListener("click", limpiarDraftLab);

    document.querySelectorAll("#lab-role-selector-btns .btn-role-add").forEach(btn => {
        btn.addEventListener("click", () => {
            const r = btn.getAttribute("data-rol");
            if (r) agregarRolLab(r);
        });
    });
}

// Inicialización de la aplicación
window.addEventListener("DOMContentLoaded", () => {
    inicializarEventListeners();
    actualizarLabelsFiltros();
    buscarPartida();
});
