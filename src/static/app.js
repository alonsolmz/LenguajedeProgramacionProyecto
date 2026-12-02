/**
 * NEXUS ARENA - Frontend Application Script
 * Safe DOM manipulation, XSS sanitization, and responsive SPA views.
 */
let currentMatchData = null;
let allPlayersData = [];
let allHeroesData = [];
let currentRoleFilter = "Todos";
let labRivalRoles = [];
let swapSelection = null;
let chartRolesInstance = null;
let chartHistogramaInstance = null;
let chartRadar1v1Instance = null;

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
    if (tabName === "comparador") cargarComparador1v1();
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
        const isSelected = swapSelection && swapSelection.lado === lado && swapSelection.idx === idx;
        row.className = isSelected ? "player-row swap-selected" : "player-row";

        const left = document.createElement("div");
        left.className = "player-left";

        const btnSwap = document.createElement("button");
        btnSwap.type = "button";
        btnSwap.className = "btn-swap";
        btnSwap.title = "Intercambiar jugador con el equipo contrario";
        btnSwap.textContent = "⇄";
        btnSwap.addEventListener("click", () => manejarSwapJugador(lado, idx));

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

        left.appendChild(btnSwap);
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

async function manejarSwapJugador(lado, idx) {
    if (!currentMatchData) return;

    if (!swapSelection) {
        swapSelection = { lado, idx };
        renderizarEquipo("azul", currentMatchData.equipo_azul);
        renderizarEquipo("rojo", currentMatchData.equipo_rojo);
        const jugador = (lado === "azul" ? currentMatchData.equipo_azul : currentMatchData.equipo_rojo).miembros[idx];
        mostrarToast(`⇄ ${jugador.nickname} seleccionado. Elige un jugador del equipo contrario.`);
        return;
    }

    if (swapSelection.lado === lado && swapSelection.idx === idx) {
        swapSelection = null;
        renderizarEquipo("azul", currentMatchData.equipo_azul);
        renderizarEquipo("rojo", currentMatchData.equipo_rojo);
        return;
    }

    if (swapSelection.lado === lado) {
        swapSelection = { lado, idx };
        renderizarEquipo("azul", currentMatchData.equipo_azul);
        renderizarEquipo("rojo", currentMatchData.equipo_rojo);
        return;
    }

    // Realizar intercambio entre Azul y Rojo
    const idxAzul = swapSelection.lado === "azul" ? swapSelection.idx : idx;
    const idxRojo = swapSelection.lado === "rojo" ? swapSelection.idx : idx;

    const jAzul = currentMatchData.equipo_azul.miembros[idxAzul];
    const jRojo = currentMatchData.equipo_rojo.miembros[idxRojo];

    currentMatchData.equipo_azul.miembros[idxAzul] = jRojo;
    currentMatchData.equipo_rojo.miembros[idxRojo] = jAzul;
    swapSelection = null;

    try {
        const res = await fetch("/api/recalcular-balance", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                miembros_azul: currentMatchData.equipo_azul.miembros,
                miembros_rojo: currentMatchData.equipo_rojo.miembros,
            }),
        });
        const recalc = await res.json();

        currentMatchData.equipo_azul.score_promedio = recalc.score_promedio_azul;
        currentMatchData.equipo_rojo.score_promedio = recalc.score_promedio_rojo;
        currentMatchData.equipo_azul.diagnostico_logico = recalc.azul.diagnostico;
        currentMatchData.equipo_azul.counter_picks_recomendados = recalc.azul.counter_picks;
        currentMatchData.equipo_rojo.diagnostico_logico = recalc.rojo.diagnostico;
        currentMatchData.equipo_rojo.counter_picks_recomendados = recalc.rojo.counter_picks;

        currentMatchData.partida.disparidad = recalc.disparidad;
        currentMatchData.partida.equidad_pct = recalc.equidad_pct;
        currentMatchData.partida.calificacion = recalc.calificacion;
        currentMatchData.partida.prob_azul = recalc.prob_azul;
        currentMatchData.partida.prob_rojo = recalc.prob_rojo;

        renderizarMatch(currentMatchData);
        mostrarToast(`✅ Intercambio realizado: ${jAzul.nickname} ⇄ ${jRojo.nickname}`);
    } catch (err) {
        console.error(err);
        mostrarToast("Error al recalcular el balance.");
    }
}

function exportarMatchJSON() {
    if (!currentMatchData) return;
    const blob = new Blob([JSON.stringify(currentMatchData, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `partida_${currentMatchData.partida.id}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    mostrarToast(`📥 Reporte partida_${currentMatchData.partida.id}.json descargado.`);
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

        const tdAct = document.createElement("td");
        const divAct = document.createElement("div");
        divAct.className = "table-actions";

        const btnEdit = document.createElement("button");
        btnEdit.type = "button";
        btnEdit.className = "btn-icon edit";
        btnEdit.title = "Editar jugador";
        btnEdit.textContent = "✏️";
        btnEdit.addEventListener("click", () => abrirModalEditarJugador(j));

        const btnDel = document.createElement("button");
        btnDel.type = "button";
        btnDel.className = "btn-icon delete";
        btnDel.title = "Eliminar jugador";
        btnDel.textContent = "🗑️";
        btnDel.addEventListener("click", () => eliminarJugador(j.id_jugador, j.nickname));

        divAct.appendChild(btnEdit);
        divAct.appendChild(btnDel);
        tdAct.appendChild(divAct);

        tr.appendChild(tdId);
        tr.appendChild(tdNick);
        tr.appendChild(tdRol);
        tr.appendChild(tdMmr);
        tr.appendChild(tdKda);
        tr.appendChild(tdWin);
        tr.appendChild(tdPing);
        tr.appendChild(tdScore);
        tr.appendChild(tdEst);
        tr.appendChild(tdAct);

        tbody.appendChild(tr);
    });
}

function abrirModalJugador() {
    const modal = document.getElementById("modal-jugador");
    const title = document.getElementById("modal-jugador-titulo");
    const editId = document.getElementById("edit-player-id");
    const form = document.getElementById("form-nuevo-jugador");
    if (form) form.reset();
    if (editId) editId.value = "";
    if (title) title.textContent = "Registrar Nuevo Jugador en Cola";
    if (modal) modal.classList.remove("hidden");
}

function abrirModalEditarJugador(j) {
    const modal = document.getElementById("modal-jugador");
    const title = document.getElementById("modal-jugador-titulo");
    const setVal = (id, val) => {
        const el = document.getElementById(id);
        if (el) el.value = val;
    };

    setVal("edit-player-id", j.id_jugador);
    setVal("new-nick", j.nickname);
    setVal("new-rol", j.rol_preferido);
    setVal("new-mmr", j.mmr_base);
    setVal("new-ping", j.ping_ms);
    setVal("new-wins", j.victorias);
    setVal("new-losses", j.derrotas);
    setVal("new-kills", j.kills);
    setVal("new-deaths", j.deaths);
    setVal("new-assists", j.assists);

    if (title) title.textContent = `Editar Jugador (${j.id_jugador})`;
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

    const editId = val("edit-player-id").trim();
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

    const url = editId ? `/api/jugadores/${encodeURIComponent(editId)}` : "/api/jugadores";
    const method = editId ? "PUT" : "POST";

    try {
        const res = await fetch(url, {
            method,
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });

        if (res.ok) {
            const resp = await res.json();
            cerrarModalJugador();
            const form = document.getElementById("form-nuevo-jugador");
            if (form) form.reset();
            const accionTxt = editId ? "actualizado" : "registrado";
            mostrarToast(`✅ Jugador ${resp.jugador.nickname} ${accionTxt} (Score: ${resp.jugador.performance_score})`);
            await cargarPoolJugadores();
            await buscarPartida();
        } else {
            const errData = await res.json();
            mostrarToast("❌ " + (errData.error || "Error al guardar el jugador."));
        }
    } catch (err) {
        console.error(err);
        mostrarToast("Error de conexión al guardar jugador.");
    }
}

async function eliminarJugador(idJugador, nickname) {
    if (!window.confirm(`¿Seguro que deseas eliminar a ${nickname} (${idJugador}) del pool?`)) {
        return;
    }
    try {
        const res = await fetch(`/api/jugadores/${encodeURIComponent(idJugador)}`, {
            method: "DELETE",
        });
        if (res.ok) {
            mostrarToast(`🗑️ Jugador ${nickname} eliminado.`);
            await cargarPoolJugadores();
            await buscarPartida();
        } else {
            const errData = await res.json();
            mostrarToast("❌ " + (errData.error || "No se pudo eliminar."));
        }
    } catch (err) {
        console.error(err);
        mostrarToast("Error de conexión al eliminar jugador.");
    }
}

function exportarPool(formato) {
    window.location.href = `/api/exportar/jugadores?formato=${encodeURIComponent(formato)}`;
    mostrarToast(`📥 Descargando reporte en formato ${formato.toUpperCase()}...`);
}

// ============================================================================
// VISTA: COMPARADOR 1 VS 1 (HEAD-TO-HEAD)
// ============================================================================
async function cargarComparador1v1() {
    if (allPlayersData.length === 0) {
        await cargarPoolJugadores();
    }
    const selA = document.getElementById("select-comp-a");
    const selB = document.getElementById("select-comp-b");
    if (!selA || !selB || allPlayersData.length < 2) return;

    const prevA = selA.value;
    const prevB = selB.value;

    selA.innerHTML = "";
    selB.innerHTML = "";

    allPlayersData.forEach(j => {
        const label = `${j.nickname} (${j.rol_preferido} - ${j.performance_score} pts)`;
        const optA = document.createElement("option");
        optA.value = j.id_jugador;
        optA.textContent = label;

        const optB = document.createElement("option");
        optB.value = j.id_jugador;
        optB.textContent = label;

        selA.appendChild(optA);
        selB.appendChild(optB);
    });

    selA.value = prevA && allPlayersData.some(j => j.id_jugador === prevA) ? prevA : allPlayersData[0].id_jugador;
    selB.value = prevB && allPlayersData.some(j => j.id_jugador === prevB) ? prevB : allPlayersData[1].id_jugador;

    renderizarComparador1v1();
}

function renderizarComparador1v1() {
    const selA = document.getElementById("select-comp-a");
    const selB = document.getElementById("select-comp-b");
    if (!selA || !selB) return;

    const jA = allPlayersData.find(j => j.id_jugador === selA.value);
    const jB = allPlayersData.find(j => j.id_jugador === selB.value);
    if (!jA || !jB) return;

    // Normalizar 5 métricas [0-100] para el gráfico de radar
    const norm = (j) => [
        Math.min(100, Number(((j.performance_score / 2200) * 100).toFixed(1))),
        Math.min(100, Number(((j.mmr_base / 2000) * 100).toFixed(1))),
        Math.min(100, Number((j.winrate * 100).toFixed(1))),
        Math.min(100, Number((j.kda * 10).toFixed(1))),
        Math.max(5, Math.min(100, Number((100 - j.ping_ms * 0.45).toFixed(1)))),
    ];

    const canvasRadar = document.getElementById("chart-radar-1v1");
    if (canvasRadar) {
        if (chartRadar1v1Instance) chartRadar1v1Instance.destroy();
        const ctx = canvasRadar.getContext("2d");
        chartRadar1v1Instance = new Chart(ctx, {
            type: "radar",
            data: {
                labels: ["Performance Score", "MMR Base", "Winrate %", "KDA Ratio", "Estabilidad Ping"],
                datasets: [
                    {
                        label: jA.nickname,
                        data: norm(jA),
                        backgroundColor: "rgba(59, 130, 246, 0.25)",
                        borderColor: "#3B82F6",
                        pointBackgroundColor: "#60A5FA",
                        borderWidth: 2,
                    },
                    {
                        label: jB.nickname,
                        data: norm(jB),
                        backgroundColor: "rgba(239, 68, 68, 0.25)",
                        borderColor: "#EF4444",
                        pointBackgroundColor: "#F87171",
                        borderWidth: 2,
                    },
                ],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { labels: { color: "#E2E8F0" } } },
                scales: {
                    r: {
                        min: 0,
                        max: 100,
                        angleLines: { color: "#1E293B" },
                        grid: { color: "#1E293B" },
                        pointLabels: { color: "#94A3B8", font: { size: 12 } },
                        ticks: { display: false },
                    },
                },
            },
        });
    }

    // Veredicto estadístico
    const veredictoEl = document.getElementById("comp-veredicto");
    if (veredictoEl) {
        veredictoEl.innerHTML = "";
        const diff = Math.abs(jA.performance_score - jB.performance_score).toFixed(2);
        const ganador = jA.performance_score >= jB.performance_score ? jA : jB;
        const pVer = document.createElement("p");
        pVer.textContent = jA.id_jugador === jB.id_jugador
            ? "Estás comparando al mismo jugador consigo mismo."
            : `🏆 Ventaja estadística para ${ganador.nickname} (${ganador.rol_preferido}) por +${diff} pts de Performance Score.`;
        veredictoEl.appendChild(pVer);
    }

    // Filas Head-to-Head
    const statsList = document.getElementById("comp-tabla-stats");
    if (statsList) {
        statsList.innerHTML = "";
        const metricas = [
            { label: "Performance Score", a: jA.performance_score, b: jB.performance_score, higherBetter: true, suffix: " pts" },
            { label: "MMR Base", a: jA.mmr_base, b: jB.mmr_base, higherBetter: true, suffix: "" },
            { label: "Winrate", a: Number((jA.winrate * 100).toFixed(1)), b: Number((jB.winrate * 100).toFixed(1)), higherBetter: true, suffix: "%" },
            { label: "KDA Ratio", a: jA.kda, b: jB.kda, higherBetter: true, suffix: "" },
            { label: "Latencia (Ping)", a: jA.ping_ms, b: jB.ping_ms, higherBetter: false, suffix: " ms" },
        ];

        metricas.forEach(m => {
            const row = document.createElement("div");
            row.className = "comp-stat-row";

            const aWins = m.higherBetter ? m.a > m.b : m.a < m.b;
            const bWins = m.higherBetter ? m.b > m.a : m.b < m.a;

            const spanA = document.createElement("span");
            spanA.className = `comp-stat-val-a ${aWins ? "comp-winner" : ""}`;
            spanA.textContent = `${m.a}${m.suffix}`;

            const spanLbl = document.createElement("span");
            spanLbl.className = "comp-stat-label";
            spanLbl.textContent = m.label;

            const spanB = document.createElement("span");
            spanB.className = `comp-stat-val-b ${bWins ? "comp-winner" : ""}`;
            spanB.textContent = `${m.b}${m.suffix}`;

            row.appendChild(spanA);
            row.appendChild(spanLbl);
            row.appendChild(spanB);
            statsList.appendChild(row);
        });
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
    const tabComparador = document.getElementById("tab-btn-comparador");
    const tabLab = document.getElementById("tab-btn-laboratorio");
    const tabAnalitica = document.getElementById("tab-btn-analitica");

    if (tabArena) tabArena.addEventListener("click", () => cambiarVista("arena"));
    if (tabJugadores) tabJugadores.addEventListener("click", () => cambiarVista("jugadores"));
    if (tabComparador) tabComparador.addEventListener("click", () => cambiarVista("comparador"));
    if (tabLab) tabLab.addEventListener("click", () => cambiarVista("laboratorio"));
    if (tabAnalitica) tabAnalitica.addEventListener("click", () => cambiarVista("analitica"));

    // Controles de Matchmaking
    const selectModo = document.getElementById("select-modo");
    const sliderPing = document.getElementById("slider-ping");
    const sliderScore = document.getElementById("slider-score");
    const btnBuscar = document.getElementById("btn-buscar-partida");
    const btnSimular = document.getElementById("btn-simular-partida");
    const btnExportMatch = document.getElementById("btn-exportar-match");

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
    if (btnExportMatch) btnExportMatch.addEventListener("click", exportarMatchJSON);

    // Exportación Pool
    const btnExportCsv = document.getElementById("btn-export-csv");
    const btnExportJson = document.getElementById("btn-export-json");
    if (btnExportCsv) btnExportCsv.addEventListener("click", () => exportarPool("csv"));
    if (btnExportJson) btnExportJson.addEventListener("click", () => exportarPool("json"));

    // Comparador 1v1
    const selCompA = document.getElementById("select-comp-a");
    const selCompB = document.getElementById("select-comp-b");
    if (selCompA) selCompA.addEventListener("change", renderizarComparador1v1);
    if (selCompB) selCompB.addEventListener("change", renderizarComparador1v1);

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
