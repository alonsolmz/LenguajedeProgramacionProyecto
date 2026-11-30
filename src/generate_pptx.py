"""
Generador Automatizado de la Presentación Formal PowerPoint (PPTX).
Genera 12 diapositivas con diseño moderno para la sustentación del proyecto final.
Paleta: Azul tecnológico (#0F172A, #1E293B), Acento Rojo UTP (#DC2626), Blanco y Cyan (#38BDF8).
"""
import os
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE


def build_presentation():
    prs = pptx.Presentation()
    # Formato panorámico 16:9
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Colores temáticos
    BG_DARK = RGBColor(15, 23, 42)      # #0F172A
    CARD_BG = RGBColor(30, 41, 59)      # #1E293B
    COLOR_RED = RGBColor(220, 38, 38)    # Rojo UTP
    COLOR_CYAN = RGBColor(56, 189, 248)  # Cyan moderno
    COLOR_WHITE = RGBColor(248, 250, 252)
    COLOR_MUTED = RGBColor(148, 163, 184)

    blank_layout = prs.slide_layouts[6]

    def create_slide(title_text=None, category_text=None):
        slide = prs.slides.add_slide(blank_layout)
        # Fondo oscuro
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = BG_DARK
        bg.line.fill.background()

        if title_text:
            # Cabecera
            header_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.7), Inches(1.2))
            tf = header_box.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

            if category_text:
                p_cat = tf.paragraphs[0]
                p_cat.text = category_text.upper()
                p_cat.font.size = Pt(11)
                p_cat.font.bold = True
                p_cat.font.color.rgb = COLOR_CYAN
                p_cat.space_after = Pt(4)

            p_tit = tf.add_paragraph() if category_text else tf.paragraphs[0]
            p_tit.text = title_text
            p_tit.font.size = Pt(24)
            p_tit.font.bold = True
            p_tit.font.color.rgb = COLOR_WHITE

        return slide

    def add_card(slide, left, top, width, height, title, items, badge=None, border_color=None):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        if border_color:
            card.line.color.rgb = border_color
            card.line.width = Pt(1.5)
        else:
            card.line.fill.background()

        tb = slide.shapes.add_textbox(left + Inches(0.25), top + Inches(0.2), width - Inches(0.5), height - Inches(0.4))
        tf = tb.text_frame
        tf.word_wrap = True

        p_t = tf.paragraphs[0]
        p_t.text = (f"[{badge}] " if badge else "") + title
        p_t.font.size = Pt(14)
        p_t.font.bold = True
        p_t.font.color.rgb = COLOR_CYAN if not badge else COLOR_WHITE
        p_t.space_after = Pt(10)

        for item in items:
            p = tf.add_paragraph()
            p.text = f"• {item}"
            p.font.size = Pt(11)
            p.font.color.rgb = COLOR_WHITE
            p.space_after = Pt(6)

    # -------------------------------------------------------------------------
    # SLIDE 1: PORTADA
    # -------------------------------------------------------------------------
    s1 = create_slide()
    # Decoración geométrica
    dec = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.2), Inches(0.15), Inches(4.8))
    dec.fill.solid()
    dec.fill.fore_color.rgb = COLOR_RED
    dec.line.fill.background()

    tb1 = s1.shapes.add_textbox(Inches(1.2), Inches(1.1), Inches(11.0), Inches(5.0))
    tf1 = tb1.text_frame
    tf1.word_wrap = True

    p0 = tf1.paragraphs[0]
    p0.text = "UNIVERSIDAD TECNOLÓGICA DEL PERÚ | FACULTAD DE INGENIERÍA"
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = COLOR_CYAN
    p0.space_after = Pt(12)

    p1 = tf1.add_paragraph()
    p1.text = "SISTEMA INTELIGENTE DE MATCHMAKING Y SINERGIAS COMPETITIVAS"
    p1.font.size = Pt(28)
    p1.font.bold = True
    p1.font.color.rgb = COLOR_WHITE
    p1.space_after = Pt(8)

    p2 = tf1.add_paragraph()
    p2.text = "Desarrollo y Evaluación de una Solución Multiparadigma (Funcional, Lógica y POO + Datos)"
    p2.font.size = Pt(16)
    p2.font.color.rgb = COLOR_MUTED
    p2.space_after = Pt(24)

    p3 = tf1.add_paragraph()
    p3.text = "Curso: Lenguajes de Programación (100000SI68)  |  Ciclo 2026\nIntegrantes: Alonso (Líder) + Equipo de 6 Estudiantes\nDocente: Coordinador del Curso"
    p3.font.size = Pt(12)
    p3.font.color.rgb = COLOR_WHITE

    # -------------------------------------------------------------------------
    # SLIDE 2: PROBLEMÁTICA
    # -------------------------------------------------------------------------
    s2 = create_slide("Problemática: El Desafío del Emparejamiento en Videojuegos", "Contexto de la Industria")
    add_card(
        s2, Inches(0.8), Inches(1.8), Inches(3.6), Inches(5.0),
        "Fallas del MMR Tradicional",
        [
            "Promediar un escalar (Elo/MMR) oculta la dispersión real de habilidad.",
            "Partidas unilaterales ('stomps') que generan frustración y toxicidad.",
            "Deserción de usuarios (churn rate) en juegos multijugador y e-sports."
        ],
        border_color=COLOR_RED
    )
    add_card(
        s2, Inches(4.8), Inches(1.8), Inches(3.6), Inches(5.0),
        "Ceguera Táctica y de Roles",
        [
            "Los algoritmos matemáticos no entienden reglas de composición de juego.",
            "Equipos armados sin soporte ni tanque o con 4 asesinos frágiles.",
            "Pérdida de la partida desde la fase de selección de personajes."
        ]
    )
    add_card(
        s2, Inches(8.8), Inches(1.8), Inches(3.6), Inches(5.0),
        "Limitación Monoparadigma",
        [
            "Enfoques imperativos sufren por mutabilidad de colas y efectos colaterales.",
            "Complejidad excesiva de if-else anidados para modelar reglas cualitativas.",
            "Se requiere descomponer el problema en múltiples paradigmas."
        ],
        border_color=COLOR_CYAN
    )

    # -------------------------------------------------------------------------
    # SLIDE 3: OBJETIVOS
    # -------------------------------------------------------------------------
    s3 = create_slide("Objetivos del Proyecto de Investigación", "Propósito del Sistema")
    add_card(
        s3, Inches(0.8), Inches(1.8), Inches(11.7), Inches(1.8),
        "Objetivo General",
        [
            "Desarrollar y evaluar un sistema de software modular que resuelva el desbalance competitivo y la ineficiencia táctica, aplicando e integrando de forma justificada los paradigmas de programación funcional, lógica y multiparadigma (POO + Ciencia de Datos)."
        ]
    )
    add_card(
        s3, Inches(0.8), Inches(3.9), Inches(5.7), Inches(2.9),
        "Objetivos Específicos (Técnicos)",
        [
            "Diseñar un pipeline funcional puro e inmutable para métricas (KDA, Score) y partición recursiva 5 vs 5.",
            "Construir un motor lógico declarativo de sinergias y deducción de counter-picks frente al rival.",
        ]
    )
    add_card(
        s3, Inches(6.8), Inches(3.9), Inches(5.7), Inches(2.9),
        "Objetivos Específicos (Analíticos)",
        [
            "Modelar entidades en POO con herencia, encapsulamiento y cohesión modular.",
            "Analizar matemáticamente la equidad competitiva con NumPy y generar reportería tabular con Pandas.",
        ]
    )

    # -------------------------------------------------------------------------
    # SLIDE 4: ARQUITECTURA GENERAL
    # -------------------------------------------------------------------------
    s4 = create_slide("Arquitectura Multiparadigma de la Solución", "Diseño Modular")
    add_card(
        s4, Inches(0.8), Inches(1.8), Inches(3.6), Inches(5.0),
        "Módulo Funcional",
        [
            "Archivo: src/funcional/metrics.py",
            "Inmutabilidad absoluta.",
            "Funciones puras (sin side-effects).",
            "Operadores: map(), filter(), lambdas.",
            "Balanceo recursivo voraz 5 vs 5.",
            "Filtrado estricto por latencia/ping."
        ],
        badge="U1: FUNCIONAL"
    )
    add_card(
        s4, Inches(4.8), Inches(1.8), Inches(3.6), Inches(5.0),
        "Módulo Lógico",
        [
            "Archivo: src/logico/engine_rules.py",
            "Base de Conocimiento declarativa.",
            "Hechos de sinergias y ventajas.",
            "Predicados de consulta de estado.",
            "Reglas de balance de escuadra.",
            "Inferencia de counter-picks óptimos."
        ],
        badge="U2: LÓGICO"
    )
    add_card(
        s4, Inches(8.8), Inches(1.8), Inches(3.6), Inches(5.0),
        "POO + Ciencia de Datos",
        [
            "src/multiparadigma/models.py",
            "src/multiparadigma/analytics.py",
            "Clases Jugador, Heroe, Equipo, Partida.",
            "NumPy: Cálculo vectorial de paridad.",
            "Pandas: DataFrames y agregación por rol.",
            "Flask: Servidor y Dashboard Web."
        ],
        badge="U3: MULTIPARADIGMA"
    )

    # -------------------------------------------------------------------------
    # SLIDE 5: PARADIGMA FUNCIONAL
    # -------------------------------------------------------------------------
    s5 = create_slide("Paradigma Funcional: Procesamiento Inmutable de Colas", "Unidad 1 del Sílabo")
    add_card(
        s5, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.0),
        "Conceptos Aplicados",
        [
            "Funciones Puras: calcular_kda, calcular_winrate, calcular_performance_score deterministas.",
            "Inmutabilidad: Los datos de los 50 jugadores nunca se modifican; se generan nuevas tuplas/diccionarios.",
            "Higher-Order Functions: Uso de map() para proyecciones y filter() con lambdas para descartar latencias altas (>70ms).",
            "Recursión Funcional: Algoritmo recursivo que distribuye a los jugadores minimizando la varianza de score entre escuadras."
        ]
    )
    add_card(
        s5, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0),
        "Beneficios Obtenidos",
        [
            "Cero Efectos Secundarios: Evita condiciones de carrera en colas masivas concurrentes.",
            "Simplicidad Matemática: Código conciso, comprobable mediante pruebas unitarias puras.",
            "Alta Modularidad: Fácil sustitución de fórmulas de ponderación sin afectar el resto del sistema.",
            "Filtrado Rápido: Descarte inmediato de jugadores con lag antes de formar salas de juego."
        ]
    )

    # -------------------------------------------------------------------------
    # SLIDE 6: PARADIGMA LÓGICO
    # -------------------------------------------------------------------------
    s6 = create_slide("Paradigma Lógico: Motor Declarativo de Sinergias", "Unidad 2 del Sílabo")
    add_card(
        s6, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.0),
        "Componentes Lógicos",
        [
            "Base de Conocimiento (Hechos): Define qué roles son obligatorios (Tanque, Soporte, Tirador) y relaciones tácticas.",
            "Predicados Declarativos: tiene_rol(Equipo, Rol), contar_rol(Equipo, Rol).",
            "Reglas de Inferencia: Una escuadra es balanceada sii cuenta con línea frontal, daño sostenido y soporte curativo.",
            "Resolución de Counter-Picks: Si rival posee amenaza R_rival y ventaja(R_counter, R_rival) -> sugerir héroes de R_counter."
        ]
    )
    add_card(
        s6, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0),
        "Por qué el Enfoque Lógico es Superior",
        [
            "Desacoplamiento Total: Agregar nuevas reglas de juego no altera el motor de inferencia.",
            "Legibilidad Formal: Las relaciones de combate se expresan como axiomas naturales, no como código espagueti.",
            "Explicabilidad: El sistema no solo sugiere un personaje, sino que justifica la razón lógica de su recomendación."
        ]
    )

    # -------------------------------------------------------------------------
    # SLIDE 7: MULTIPARADIGMA (POO + DATOS)
    # -------------------------------------------------------------------------
    s7 = create_slide("Paradigma Multiparadigma: POO, NumPy y Pandas", "Unidad 3 del Sílabo")
    add_card(
        s7, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.0),
        "Programación Orientada a Objetos",
        [
            "Jerarquía de Clases: EntidadJuego -> Jugador, Heroe.",
            "Encapsulamiento: Uso de decorators @property para atributos protegidos (id, score, miembros).",
            "Composición de Dominio: Equipo y Partida modelan el ciclo de vida del match competitivo.",
            "Separación Limpia de Responsabilidades en módulos independientes."
        ]
    )
    add_card(
        s7, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0),
        "Ciencia de Datos con NumPy & Pandas",
        [
            "NumPy ndarray: Computación vectorial de varianza, desviación estándar y percentiles.",
            "Índice de Equidad (Fairness Index): Métrica matemática que cuantifica la paridad de la partida (0 a 100%).",
            "Pandas DataFrame: Limpieza, cálculo de winrate vectorizado y reporte agregado por roles (groupby)."
        ]
    )

    # -------------------------------------------------------------------------
    # SLIDE 8: RESULTADOS CUANTITATIVOS
    # -------------------------------------------------------------------------
    s8 = create_slide("Resultados Experimentales y Métricas de Rendimiento", "Validación Experimental")
    add_card(
        s8, Inches(0.8), Inches(1.8), Inches(3.6), Inches(5.0),
        "Filtrado Funcional",
        [
            "Lote inicial: 50 jugadores.",
            "Elegibles: 47 jugadores.",
            "3 jugadores descartados por alta latencia (pings de 125ms, 180ms y 210ms).",
            "Cero partidas afectadas por desconexiones."
        ]
    )
    add_card(
        s8, Inches(4.8), Inches(1.8), Inches(3.6), Inches(5.0),
        "Equidad Numérica (NumPy)",
        [
            "Equipo Azul: 1950.99 pts.",
            "Equipo Rojo: 1951.08 pts.",
            "Disparidad: 0.09 puntos.",
            "Índice de Equidad: 99.99%.",
            "Calificación: EXCELENTE."
        ],
        border_color=COLOR_CYAN
    )
    add_card(
        s8, Inches(8.8), Inches(1.8), Inches(3.6), Inches(5.0),
        "Análisis por Rol (Pandas)",
        [
            "Soporte: Mayor winrate promedio del ecosistema (65.54%).",
            "Tanque: Menor latencia media de red (32.62 ms).",
            "Tiradores y Asesinos: Mayor dispersión de KDA individual."
        ]
    )

    # -------------------------------------------------------------------------
    # SLIDE 9: SERVIDOR WEB INTERACTIVO
    # -------------------------------------------------------------------------
    s9 = create_slide("Servidor Web Interactivo y Panel de Control", "Presentación en Vivo")
    add_card(
        s9, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.0),
        "Arquitectura del Servidor Web",
        [
            "Tecnología: Python Flask con endpoints REST y frontend integrado.",
            "Rutas API: /api/matchmaking, /api/jugadores, /api/estadisticas.",
            "Interfaz Gráfica: Dashboard Dark Gaming interactivo en tiempo real.",
            "Permite ejecutar el pipeline con un solo clic y ver los 3 paradigmas en acción."
        ]
    )
    add_card(
        s9, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0),
        "Funcionalidades en Pantalla",
        [
            "Visualización de la cola de 50 jugadores cargada desde CSV.",
            "Visualización de las 2 escuadras 5 vs 5 con sus scores y métricas.",
            "Panel de auditoría lógica con alertas de sinergia y counter-picks deducidos.",
            "Tarjetas de analítica con NumPy y tabla resumen de Pandas."
        ]
    )

    # -------------------------------------------------------------------------
    # SLIDE 10: CONCLUSIONES
    # -------------------------------------------------------------------------
    s10 = create_slide("Conclusiones y Lecciones Aprendidas", "Cierre Académico")
    add_card(
        s10, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.0),
        "Conclusiones del Proyecto",
        [
            "Superioridad Multiparadigma: Cada paradigma resolvió de manera natural una arista específica de la problemática sin forzar arquitecturas monolíticas.",
            "Inmutabilidad Garantizada: La Programación Funcional eliminó errores por mutabilidad en el manejo de colas de espera.",
            "Expresividad Declarativa: La Programación Lógica modeló sinergias complejas sin incurrir en código espagueti de condicionales.",
            "Capacidad Analítica: NumPy y Pandas permitieron certificar matemáticamente la equidad competitiva en milisegundos."
        ]
    )
    add_card(
        s10, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0),
        "Líneas de Trabajo Futuro",
        [
            "Conexión con APIs en vivo (Riot Games API / Valve Steam API) para consumir datos reales de partidas en curso.",
            "Incorporación de algoritmos de Machine Learning para predecir comportamientos tóxicos o rachas negativas.",
            "Escalabilidad en microservicios utilizando Prolog o Kanren vía gRPC para colas de millones de usuarios."
        ]
    )

    # -------------------------------------------------------------------------
    # SLIDE 11: PREGUNTAS Y ENLACES
    # -------------------------------------------------------------------------
    s11 = create_slide()
    tb11 = s11.shapes.add_textbox(Inches(1.5), Inches(2.0), Inches(10.3), Inches(3.5))
    tf11 = tb11.text_frame
    tf11.word_wrap = True

    p_c1 = tf11.paragraphs[0]
    p_c1.text = "¡MUCHAS GRACIAS POR SU ATENCIÓN!"
    p_c1.font.size = Pt(32)
    p_c1.font.bold = True
    p_c1.font.color.rgb = COLOR_WHITE
    p_c1.alignment = PP_ALIGN.CENTER
    p_c1.space_after = Pt(16)

    p_c2 = tf11.add_paragraph()
    p_c2.text = "¿Preguntas o Comentarios de la Comisión Evaluadora?"
    p_c2.font.size = Pt(20)
    p_c2.font.color.rgb = COLOR_CYAN
    p_c2.alignment = PP_ALIGN.CENTER
    p_c2.space_after = Pt(24)

    p_c3 = tf11.add_paragraph()
    p_c3.text = "Repositorio Oficial del Proyecto:\nhttps://github.com/alonsolmz/LenguajedeProgramacionProyecto"
    p_c3.font.size = Pt(14)
    p_c3.font.color.rgb = COLOR_MUTED
    p_c3.alignment = PP_ALIGN.CENTER

    # Guardar presentación
    output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
    os.makedirs(output_dir, exist_ok=True)
    ruta_guardado = os.path.join(output_dir, "PRESENTACION_PROYECTO_FINAL_LP.pptx")
    prs.save(ruta_guardado)
    print(f"Presentación formal PPTX generada exitosamente en: {ruta_guardado}")


if __name__ == "__main__":
    build_presentation()
