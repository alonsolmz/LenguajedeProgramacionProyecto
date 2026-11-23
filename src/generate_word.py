"""
Generador del Informe Word Oficial - Estructura Formal de Avance UTP
Con 6 Integrantes en la Portada, Índice General, Enlace Oficial de GitHub
y Cajas Guiadas en Blanco para los 5 Integrantes restantes.
"""
import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls


def set_cell_background(cell, fill_hex):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tc_pr.append(shd)


def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tc_pr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tc_pr.append(tcMar)


def build_formal_word():
    doc = docx.Document()

    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    COLOR_PRIMARY = RGBColor(163, 0, 0)      # Granate / Rojo UTP
    COLOR_SECONDARY = RGBColor(31, 58, 82)   # Azul petróleo
    COLOR_TEXT = RGBColor(40, 40, 40)        # Gris carbón
    COLOR_MUTED = RGBColor(100, 100, 100)    # Gris notas

    def add_p(text, bold_prefix=None, space_after=6, italic=False):
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(space_after)
        if bold_prefix:
            rb = p.add_run(bold_prefix)
            rb.font.bold = True
            rb.font.name = "Arial"
            rb.font.size = Pt(11)
            rb.font.color.rgb = COLOR_TEXT
        r = p.add_run(text)
        r.font.name = "Arial"
        r.font.size = Pt(11)
        r.font.italic = italic
        r.font.color.rgb = COLOR_TEXT
        return p

    def add_h1(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(14)
        h.paragraph_format.space_after = Pt(6)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(text)
        r.font.name = "Arial"
        r.font.size = Pt(13)
        r.font.bold = True
        r.font.color.rgb = COLOR_PRIMARY
        return h

    def add_h2(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(text)
        r.font.name = "Arial"
        r.font.size = Pt(11.5)
        r.font.bold = True
        r.font.color.rgb = COLOR_SECONDARY
        return h

    def add_team_placeholder(titulo_seccion, responsable_sugerido, descripcion_tarea):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = tbl.cell(0, 0)
        set_cell_background(cell, "F2F4F7")
        set_cell_margins(cell, top=140, bottom=140, left=200, right=200)

        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(4)
        r1 = p.add_run(f"📌 {titulo_seccion.upper()}\n")
        r1.font.name = "Arial"
        r1.font.size = Pt(10)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_SECONDARY

        r2 = p.add_run(f"Responsable asignado: {responsable_sugerido}\n")
        r2.font.name = "Arial"
        r2.font.size = Pt(9.5)
        r2.font.bold = True
        r2.font.color.rgb = COLOR_PRIMARY

        r3 = p.add_run(
            f"Instrucciones para el integrante:\n"
            f"{descripcion_tarea}\n\n"
            f"[ESPACIO EN BLANCO RESERVADO PARA REDACCIÓN DEL INTEGRANTE...]"
        )
        r3.font.name = "Arial"
        r3.font.size = Pt(9.5)
        r3.font.italic = True
        r3.font.color.rgb = COLOR_MUTED

        doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # -------------------------------------------------------------------------
    # PORTADA
    # -------------------------------------------------------------------------
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_inst.add_run("UNIVERSIDAD TECNOLÓGICA DEL PERÚ\n")
    r.font.name = "Arial"
    r.font.size = Pt(15)
    r.font.bold = True
    r.font.color.rgb = COLOR_PRIMARY

    p_fac = doc.add_paragraph()
    p_fac.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fac.paragraph_format.space_after = Pt(20)
    r = p_fac.add_run("FACULTAD DE INGENIERÍA\nCarrera de Ingeniería de Software / Sistemas e Informática")
    r.font.name = "Arial"
    r.font.size = Pt(11)
    r.font.color.rgb = COLOR_SECONDARY

    p_tit = doc.add_paragraph()
    p_tit.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tit.paragraph_format.space_after = Pt(12)
    r = p_tit.add_run("INFORME DE AVANCE DE PROYECTO FINAL")
    r.font.name = "Arial"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = COLOR_SECONDARY

    p_proj = doc.add_paragraph()
    p_proj.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_proj.paragraph_format.space_after = Pt(28)
    r = p_proj.add_run(
        "\"SISTEMA INTELIGENTE DE BALANCEO DE PARTIDAS (MATCHMAKING) "
        "Y DEDUCCIÓN DE SINERGIAS COMPETITIVAS MEDIANTE PROGRAMACIÓN MULTIPARADIGMA\""
    )
    r.font.name = "Arial"
    r.font.size = Pt(13.5)
    r.font.bold = True
    r.font.color.rgb = COLOR_PRIMARY

    p_cur = doc.add_paragraph()
    p_cur.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cur.paragraph_format.space_after = Pt(18)
    r = p_cur.add_run("CURSO: LENGUAJES DE PROGRAMACIÓN (100000SI68)\nSECCIÓN: [Completar sección]")
    r.font.name = "Arial"
    r.font.size = Pt(11)
    r.font.bold = True

    # Tabla con 6 Integrantes
    tbl_team = doc.add_table(rows=7, cols=3)
    tbl_team.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = tbl_team.rows[0].cells
    hdr[0].text = "N°"
    hdr[1].text = "Apellidos y Nombres de Integrantes (6 Alumnos)"
    hdr[2].text = "Código UTP"
    for c in hdr:
        set_cell_background(c, "1F3A52")
        for p in c.paragraphs:
            for run in p.runs:
                run.font.name = "Arial"
                run.font.size = Pt(10)
                run.font.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)

    integrantes_lista = [
        ("1", "[Alonso - Tu Nombre Completo / Líder]", "[Tu Código UTP]"),
        ("2", "[Integrante 2 - Nombre y Apellidos]", "[Código UTP]"),
        ("3", "[Integrante 3 - Nombre y Apellidos]", "[Código UTP]"),
        ("4", "[Integrante 4 - Nombre y Apellidos]", "[Código UTP]"),
        ("5", "[Integrante 5 - Nombre y Apellidos]", "[Código UTP]"),
        ("6", "[Integrante 6 - Nombre y Apellidos]", "[Código UTP]"),
    ]

    for idx, (num, nom, cod) in enumerate(integrantes_lista, start=1):
        row = tbl_team.rows[idx].cells
        row[0].text = num
        row[1].text = nom
        row[2].text = cod
        for c in row:
            for p in c.paragraphs:
                for run in p.runs:
                    run.font.name = "Arial"
                    run.font.size = Pt(9.5)

    doc.add_paragraph().paragraph_format.space_after = Pt(20)

    p_doc = doc.add_paragraph()
    p_doc.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p_doc.add_run("Docente: [Nombre del Docente del Curso]\nLima, Perú - Ciclo 2026\n")
    r.font.name = "Arial"
    r.font.size = Pt(10.5)
    r.font.italic = True

    doc.add_page_break()

    # -------------------------------------------------------------------------
    # ÍNDICE GENERAL
    # -------------------------------------------------------------------------
    p_ind = doc.add_paragraph()
    p_ind.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_ind.add_run("ÍNDICE GENERAL")
    r.font.name = "Arial"
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = COLOR_SECONDARY
    doc.add_paragraph().paragraph_format.space_after = Pt(10)

    indice_items = [
        ("I. TÍTULO Y DATOS GENERALES DEL PROYECTO", "3"),
        ("II. DESCRIPCIÓN DE LA PROBLEMÁTICA IDENTIFICADA", "3"),
        ("    2.1. Contexto real en la industria de videojuegos y e-sports", "3"),
        ("    2.2. Dificultades de los enfoques monoparadigma convencionales", "3"),
        ("    2.3. Justificación de la solución informática", "4"),
        ("III. OBJETIVOS DEL SISTEMA", "4"),
        ("    3.1. Objetivo General", "4"),
        ("    3.2. Objetivos Específicos", "4"),
        ("IV. USUARIOS O BENEFICIARIOS", "5"),
        ("V. REQUERIMIENTOS FUNCIONALES Y NO FUNCIONALES", "5"),
        ("    5.1. Requerimientos Funcionales (RF01 - RF08)", "5"),
        ("    5.2. Requerimientos No Funcionales", "6"),
        ("VI. DATOS DE ENTRADA, PROCESOS Y RESULTADOS ESPERADOS", "6"),
        ("    6.1. Especificación de Datos de Entrada (Datasets CSV)", "6"),
        ("    6.2. Procesamiento Lógico y Computacional", "6"),
        ("    6.3. Resultados Esperados y Métricas de Salida", "7"),
        ("VII. JUSTIFICACIÓN DE LA APLICACIÓN DE LOS TRES PARADIGMAS", "7"),
        ("    7.1. Paradigma Funcional (Inmutabilidad y Orden Superior)", "7"),
        ("    7.2. Paradigma Lógico (Inferencia Declarativa y Hechos)", "8"),
        ("    7.3. Paradigma Multiparadigma (POO y Analítica NumPy/Pandas)", "8"),
        ("VIII. MARCO TEÓRICO [ASIGNADO A INTEGRANTE 2 E INTEGRANTE 3]", "9"),
        ("IX. DISEÑO, ARQUITECTURA Y METODOLOGÍA DEL SISTEMA", "10"),
        ("X. DESARROLLO E IMPLEMENTACIÓN DEL SISTEMA (CÓDIGO BASE)", "11"),
        ("    10.1. Módulo Funcional (metrics.py)", "11"),
        ("    10.2. Módulo Lógico (engine_rules.py)", "12"),
        ("    10.3. Módulo Multiparadigma (models.py y analytics.py)", "13"),
        ("XI. RESULTADOS Y PRUEBAS PRELIMINARES DE EJECUCIÓN", "14"),
        ("XII. CONCLUSIONES Y RECOMENDACIONES [ASIGNADO A INTEGRANTE 5]", "15"),
        ("XIII. REFERENCIAS BIBLIOGRÁFICAS", "16"),
        ("XIV. ANEXOS (REPOSITORIO GITHUB Y ESTRUCTURA DE ARCHIVOS)", "16"),
    ]

    tbl_ind = doc.add_table(rows=len(indice_items), cols=2)
    tbl_ind.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, (titulo, pag) in enumerate(indice_items):
        r_c1 = tbl_ind.rows[idx].cells[0]
        r_c2 = tbl_ind.rows[idx].cells[1]
        r_c1.text = titulo
        r_c2.text = pag
        r_c2.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
        for p in r_c1.paragraphs + r_c2.paragraphs:
            p.paragraph_format.space_after = Pt(2)
            for r in p.runs:
                r.font.name = "Arial"
                r.font.size = Pt(10)
                if titulo.startswith("I") or titulo.startswith("V") or titulo.startswith("X"):
                    r.font.bold = True

    doc.add_page_break()

    # I. TÍTULO Y DATOS GENERALES
    add_h1("I. TÍTULO Y DATOS GENERALES DEL PROYECTO")
    add_p("Sistema Inteligente de Balanceo de Partidas (Matchmaking) y Deducción de Sinergias Competitivas mediante Programación Multiparadigma.", bold_prefix="Título Oficial: ")
    add_p("Lenguajes de Programación (Código: 100000SI68).", bold_prefix="Curso: ")
    add_p("Tecnología, Entretenimiento Digital y E-Sports.", bold_prefix="Área de Aplicación: ")
    add_p("Python 3.13 con librerías funcionales nativas, motor de reglas lógicas, NumPy y Pandas.", bold_prefix="Tecnologías Base: ")
    add_p("https://github.com/alonsolmz/LenguajedeProgramacionProyecto", bold_prefix="Repositorio Oficial de GitHub: ")

    # II. DESCRIPCIÓN DE LA PROBLEMÁTICA
    add_h1("II. DESCRIPCIÓN DE LA PROBLEMÁTICA IDENTIFICADA")
    add_h2("2.1. Contexto real en la industria de videojuegos y e-sports")
    add_p(
        "En la industria contemporánea del entretenimiento digital y las plataformas de deportes electrónicos (MOBAs, shooters tácticos y juegos competitivos por escuadras), la retención del usuario depende directamente de la calidad y justicia de los emparejamientos. Cuando un jugador ingresa a una partida, espera competir en igualdad de condiciones con y contra oponentes de similar nivel de habilidad."
    )
    add_h2("2.2. Dificultades de los enfoques monoparadigma convencionales")
    add_p(
        "Los sistemas tradicionales de emparejamiento suelen basarse únicamente en algoritmos imperativos que promedian un valor escalar estático (Elo o MMR). Este enfoque presenta severas limitaciones en escenarios reales:\n"
        "1. Dispersión oculta: Dos equipos pueden registrar el mismo promedio matemático, pero uno de ellos puede estar integrado por un jugador profesional y cuatro novatos, mientras que el otro cuenta con cinco jugadores de nivel intermedio homogéneo, generando una partida desbalanceada y frustrante ('stomp').\n"
        "2. Ignorancia de sinergias tácticas: Un algoritmo meramente matemático desconoce las reglas del juego. Puede armar una escuadra sin roles de soporte ni tanque o saturada de asesinos frágiles, condenando al equipo a la derrota desde la fase de selección.\n"
        "3. Mutabilidad y cuellos de botella: Procesar colas con miles de jugadores concurrentes mediante estructuras mutables genera condiciones de carrera y alto consumo de memoria."
    )
    add_h2("2.3. Justificación de la solución informática")
    add_p(
        "La presente investigación propone un diseño computacional multiparadigma que descompone el problema en sus naturalezas intrínsecas: (a) el tratamiento masivo inmutable de la cola de espera mediante Programación Funcional, (b) la deducción declarativa de compatibilidad de roles y contramedidas tácticas mediante Programación Lógica, y (c) la orquestación del dominio y la analítica matricial mediante Programación Orientada a Objetos integrada con NumPy y Pandas."
    )

    # III. OBJETIVOS
    add_h1("III. OBJETIVOS DEL SISTEMA")
    add_h2("3.1. Objetivo General")
    add_p(
        "Desarrollar y evaluar una solución de software que resuelva la problemática del desbalance competitivo y la ineficiencia táctica en videojuegos multijugador, aplicando de forma justificada y modular los paradigmas de programación funcional, lógica y multiparadigma (POO + Ciencia de Datos), analizando las ventajas y limitaciones de cada enfoque."
    )
    add_h2("3.2. Objetivos Específicos")
    add_p("1. Implementar un pipeline funcional puro e inmutable para el cálculo de indicadores clave de rendimiento (KDA ponderado, winrate dinámico, performance score) y balanceo de partidas mediante recursión.")
    add_p("2. Construir una base de conocimiento y un motor de inferencia lógica que evalúe hechos y reglas sobre roles de héroes, auditando composiciones y deduciendo 'counter-picks' recomendados.")
    add_p("3. Modelar las entidades del dominio competitivo (Jugador, Héroe, Equipo, Partida) bajo el paradigma orientado a objetos, garantizando encapsulamiento y modularidad.")
    add_p("4. Procesar y evaluar la paridad de las partidas mediante matrices vectoriales con NumPy y consolidar reportes tabulares por rol con Pandas.")

    # IV. USUARIOS
    add_h1("IV. USUARIOS O BENEFICIARIOS")
    add_p("• Jugadores de videojuegos competitivos: Se benefician al recibir emparejamientos equitativos que reducen la frustración y sugerencias lógicas de personajes para equilibrar la escuadra.")
    add_p("• Analistas y Entrenadores de E-Sports: Disponen de un motor formal para analizar combinaciones estratégicas y contra-estrategias frente a rivales de liga.")
    add_p("• Desarrolladores y Proveedores de Servidores: Cuentan con una arquitectura desacoplada y eficiente para procesar colas masivas con bajo acoplamiento.")

    # V. REQUERIMIENTOS
    add_h1("V. REQUERIMIENTOS FUNCIONALES Y NO FUNCIONALES")
    add_h2("5.1. Requerimientos Funcionales")
    rf_items = [
        ("RF01", "Carga de Datasets", "El sistema debe importar y validar registros de jugadores y héroes desde archivos CSV."),
        ("RF02", "Cálculo Funcional Puro", "Debe calcular métricas (KDA, winrate y performance score) mediante funciones puras sin alterar las colecciones de entrada."),
        ("RF03", "Filtrado Declarativo", "Debe filtrar jugadores aptos por umbral de latencia (ping <= 70 ms) y calidad competitiva mediante funciones de orden superior (filter y lambdas)."),
        ("RF04", "Balanceo Recursivo de Equipos", "Debe conformar dos escuadras equilibradas (5 vs 5) minimizando la disparidad de MMR usando recursión funcional."),
        ("RF05", "Auditoría Lógica de Roles", "El motor lógico debe inferir si una escuadra posee los roles esenciales (Tanque, Soporte, Tirador) y alertar saturaciones perjudiciales."),
        ("RF06", "Inferencia de Counter-Picks", "El sistema debe deducir héroes recomendados con ventaja táctica directa frente a la composición del equipo adversario."),
        ("RF07", "Modelado de Dominio (POO)", "El sistema debe estructurar entidades con herencia (EntidadJuego -> Jugador, Heroe) y agregación (Equipo, Partida)."),
        ("RF08", "Métricas Vectoriales (NumPy & Pandas)", "Debe calcular la desviación estándar, varianza, índice de equidad y resúmenes agrupados por rol."),
    ]

    tbl_rf = doc.add_table(rows=len(rf_items) + 1, cols=3)
    tbl_rf.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = tbl_rf.rows[0].cells
    hdr[0].text = "Código"
    hdr[1].text = "Nombre del Requerimiento"
    hdr[2].text = "Descripción Detallada"
    for c in hdr:
        set_cell_background(c, "A30000")
        for p in c.paragraphs:
            for run in p.runs:
                run.font.name = "Arial"
                run.font.size = Pt(10)
                run.font.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)

    for idx, (cod, nom, desc) in enumerate(rf_items, start=1):
        row = tbl_rf.rows[idx].cells
        row[0].text = cod
        row[1].text = nom
        row[2].text = desc
        for c in row:
            for p in c.paragraphs:
                for run in p.runs:
                    run.font.name = "Arial"
                    run.font.size = Pt(9.5)

    add_h2("5.2. Requerimientos No Funcionales")
    add_p("• RNF01 - Rendimiento: El cálculo y distribución de una partida debe completarse en un tiempo inferior a 1 segundo para lotes estándar.")
    add_p("• RNF02 - Modularidad: Cada paradigma debe residir en su propio paquete de software aislado sin dependencias circulares.")
    add_p("• RNF03 - Determinismo: Mismos datos de entrada y condiciones de cola deben arrojar idénticos resultados de balanceo.")

    # VI. DATOS DE ENTRADA, PROCESOS Y RESULTADOS
    add_h1("VI. DATOS DE ENTRADA, PROCESOS Y RESULTADOS ESPERADOS")
    add_h2("6.1. Datos de Entrada")
    add_p("• Dataset jugadores.csv: 30 registros con columnas (id_jugador, nickname, victorias, derrotas, kills, deaths, assists, rol_preferido, ping_ms, mmr_base).")
    add_p("• Dataset heroes.csv: Catálogo de héroes con (id_heroe, nombre, rol, tipo_ataque, fuerte_contra, debil_contra, arquetipo).")

    add_h2("6.2. Procesamiento Computacional")
    add_p("• Fase 1 (Funcional): Enriquecimiento mediante map(), filtrado de calidad con filter() y partición recursiva 5 vs 5.")
    add_p("• Fase 2 (Multiparadigma POO): Instanciación de objetos Jugador, agregación en escuadras y creación de la entidad Partida.")
    add_p("• Fase 3 (Lógico): Consulta de hechos en BaseConocimiento y ejecución de reglas de inferencia deductiva para diagnosticar balance y counter-picks.")
    add_p("• Fase 4 (Analítica de Datos): Cálculo de métricas estadísticas (media, desviación estándar, percentiles) con NumPy y agregación con Pandas.")

    add_h2("6.3. Resultados Esperados")
    add_p("• Partida generada con paridad competitiva (diferencia de media de habilidad mínima).")
    add_p("• Diagnóstico de sinergia táctica con alertas de roles faltantes y sugerencias de contra-elección.")
    add_p("• Resumen analítico por rol exportado en consola y tabla de métricas de calidad.")

    # VII. JUSTIFICACIÓN DE PARADIGMAS
    add_h1("VII. JUSTIFICACIÓN DE LA APLICACIÓN DE LOS TRES PARADIGMAS")
    tbl_just = doc.add_table(rows=4, cols=3)
    tbl_just.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = tbl_just.rows[0].cells
    hdr[0].text = "Paradigma"
    hdr[1].text = "Componente del Problema"
    hdr[2].text = "Justificación de Pertinencia y Ventajas"
    for c in hdr:
        set_cell_background(c, "1F3A52")
        for p in c.paragraphs:
            for run in p.runs:
                run.font.name = "Arial"
                run.font.size = Pt(10)
                run.font.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)

    just_data = [
        (
            "Programación Funcional\n(Unidad 1)",
            "Transformación de datos en cola, cálculo de KDA/Score y reparto recursivo de jugadores.",
            "Evita el estado mutable y efectos secundarios al procesar flujos de jugadores. Las funciones puras aseguran resultados predecibles y facilitan la concurrencia. El uso de map, filter y recursión elimina bucles destructivos imperativos."
        ),
        (
            "Programación Lógica\n(Unidad 2)",
            "Motor de sinergias de escuadra, reglas de composición y deducción de counter-picks.",
            "Las sinergias y contra-estrategias son relaciones cualitativas formales ('A es fuerte contra B'). El paradigma lógico permite modelarlas como hechos y reglas declarativas de primer orden, desacoplando la lógica de negocio de algoritmos de control rígidos."
        ),
        (
            "Multiparadigma (POO + Datos)\n(Unidad 3)",
            "Modelado de entidades del ecosistema de juego y procesamiento numérico/estadístico.",
            "POO proporciona un modelado intuitivo y encapsulado de las entidades (Jugador, Héroe, Partida). La integración de NumPy y Pandas añade capacidades de cómputo vectorial de alto rendimiento para certificar la equidad estadística de las partidas."
        )
    ]

    for idx, (par, comp, jus) in enumerate(just_data, start=1):
        row = tbl_just.rows[idx].cells
        row[0].text = par
        row[1].text = comp
        row[2].text = jus
        for c in row:
            for p in c.paragraphs:
                for run in p.runs:
                    run.font.name = "Arial"
                    run.font.size = Pt(9.5)

    doc.add_page_break()

    # VIII. MARCO TEÓRICO (CAJA GUÍA)
    add_h1("VIII. MARCO TEÓRICO")
    add_team_placeholder(
        titulo_seccion="Marco Teórico - Fundamentos de Paradigmas y Ciencia de Datos",
        responsable_sugerido="Integrante 2 e Integrante 3 del equipo",
        descripcion_tarea=(
            "1. Integrante 2: Redactar los fundamentos teóricos de Programación Funcional (inmutabilidad, funciones puras, orden superior, cálculo lambda) y Programación Lógica (hechos, predicados, unificación, resolución).\n"
            "2. Integrante 3: Redactar los conceptos de Programación Orientada a Objetos (clases, encapsulamiento, herencia, abstracción) y la introducción a la Ciencia de Datos con NumPy y Pandas.\n"
            "3. Ambos: Incluir citas bibliográficas formales en formato APA basadas en los libros del sílabo (Martín Villalba, Hinojosa Gutiérrez, Oviedo Regino)."
        )
    )

    # IX. DISEÑO Y METODOLOGÍA
    add_h1("IX. DISEÑO, ARQUITECTURA Y METODOLOGÍA DEL SISTEMA")
    add_p("El sistema ha sido estructurado en módulos desacoplados:")
    add_p("• data/: Datasets de prueba (jugadores.csv y heroes.csv).")
    add_p("• src/funcional/metrics.py: Funciones puras, lambdas, transformaciones inmutables y partición recursiva.")
    add_p("• src/logico/engine_rules.py: Base de conocimiento, predicados y motor de inferencia de sinergias.")
    add_p("• src/multiparadigma/models.py: Jerarquía de clases POO (EntidadJuego, Jugador, Heroe, Equipo, Partida).")
    add_p("• src/multiparadigma/analytics.py: Funciones estadísticas vectoriales con NumPy y agregación con Pandas.")
    add_p("• src/main.py: Orquestador general del sistema.")

    # X. IMPLEMENTACIÓN
    add_h1("X. DESARROLLO E IMPLEMENTACIÓN DEL SISTEMA")
    add_h2("10.1. Módulo Funcional (metrics.py)")
    add_p("Se implementaron funciones puras para calcular el KDA y el Performance Score, además de un algoritmo recursivo puro para balancear 5 vs 5 sin bucles mutables.")

    add_h2("10.2. Módulo Lógico (engine_rules.py)")
    add_p("Se modeló una Base de Conocimiento con hechos de relaciones de ventaja y predicados declarativos para inferir contra-estrategias frente a la formación rival.")

    add_h2("10.3. Módulo Multiparadigma (models.py y analytics.py)")
    add_p("Se estructuró la jerarquía de clases POO y se implementó la evaluación de calidad de la partida utilizando NumPy para calcular la diferencia de medias y el Índice de Equidad Competitiva.")

    # XI. RESULTADOS
    add_h1("XI. RESULTADOS Y PRUEBAS PRELIMINARES DE EJECUCIÓN")
    add_p("1. Filtrado Funcional: 29 de 30 jugadores superaron los filtros de latencia (ping <= 70 ms) y calidad competitiva.")
    add_p("2. Equidad Numérica (NumPy): El equipo Dragons Vanguard obtuvo un Score promedio de 1904.34 pts, frente a 1904.39 pts de Phoenix Legion (disparidad de solo 0.05 puntos, Índice de Equidad del 100.0% EXCELENTE).")
    add_p("3. Inferencia Lógica: Detección automática de la ausencia del rol 'Tirador' y sugerencias de contra-elección (Zedok, Kataris, Braumox, Nautil).")
    add_p("4. Agrupación (Pandas): El rol Soporte demostró el mayor winrate medio (65.50%) y los Tiradores la menor latencia media (29.6 ms).")

    # XII. CONCLUSIONES (CAJA GUÍA)
    add_h1("XII. CONCLUSIONES Y RECOMENDACIONES")
    add_team_placeholder(
        titulo_seccion="Conclusiones, Dificultades y Recomendaciones",
        responsable_sugerido="Integrante 5 del equipo",
        descripcion_tarea=(
            "1. Redactar 4 conclusiones claras sobre el impacto del uso de los 3 paradigmas (ventajas y limitaciones observadas en la práctica).\n"
            "2. Redactar las dificultades encontradas durante el desarrollo del proyecto.\n"
            "3. Proponer recomendaciones y líneas de trabajo futuro (ej. interfaz gráfica interactiva, consumo de APIs en vivo)."
        )
    )

    # XIII. REFERENCIAS
    add_h1("XIII. REFERENCIAS BIBLIOGRÁFICAS")
    add_p("1. Martín Villalba, Carla. Lenguajes de programación. UNED - Universidad Nacional de Educación a Distancia.")
    add_p("2. Hinojosa Gutiérrez, Ángel. Python paso a paso. Editorial RA-MA.")
    add_p("3. Oviedo Regino, Efraín. Lógica de programación orientada a objetos. Ecoe Ediciones.")
    add_p("4. García Serrano, Alberto (2017). Inteligencia artificial. Editorial Alfaomega.")
    add_p("5. McKinney, Wes (2022). Python for Data Analysis: Data Wrangling with Pandas, NumPy, and Jupyter. O'Reilly Media.")

    # XIV. ANEXOS
    add_h1("XIV. ANEXOS")
    add_p("https://github.com/alonsolmz/LenguajedeProgramacionProyecto", bold_prefix="Repositorio Oficial de GitHub: ")
    add_p("El código fuente completo y los datasets se encuentran estructurados en el repositorio oficial indicado.")

    output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
    os.makedirs(output_dir, exist_ok=True)
    ruta_guardado = os.path.join(output_dir, "INFORME_PROYECTO_FINAL_LP.docx")
    doc.save(ruta_guardado)
    print(f"Informe Word formal actualizado con 6 integrantes en: {ruta_guardado}")


if __name__ == "__main__":
    build_formal_word()
