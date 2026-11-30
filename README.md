# Sistema Inteligente de Balanceo de Partidas (Matchmaking) y Deducción de Sinergias Estratégicas

**Curso:** Lenguajes de Programación (100000SI68)  
**Institución:** Universidad Tecnológica del Perú (UTP)  
**Ciclo:** 2026 - Agosto  
**Equipo:** Alonso (Líder) y Grupo de 6 Integrantes  
**Repositorio GitHub:** [https://github.com/alonsolmz/LenguajedeProgramacionProyecto](https://github.com/alonsolmz/LenguajedeProgramacionProyecto)  

---

## 📌 Descripción General del Proyecto
Este proyecto de ingeniería de software e investigación computacional resuelve la problemática del **desbalance competitivo y la ineficiencia táctica** en videojuegos multijugador y plataformas de e-sports. 
El sistema articula e implementa de forma justificada los **tres paradigmas estudiados durante el curso**:

1. **Paradigma Funcional (Unidad 1):** Inmutabilidad referencial de colas masivas, funciones puras sin efectos secundarios, funciones de orden superior (`map`, `filter`, `reduce`), expresiones `lambda` y algoritmo recursivo de partición y balanceo 5 vs 5.
2. **Paradigma Lógico (Unidad 2):** Base de Conocimiento con hechos de relaciones de roles y ventajas, predicados declarativos de consulta, reglas de inferencia de balance y deducción de *counter-picks* estratégicos frente a la formación adversaria.
3. **Multiparadigma: POO + Ciencia de Datos (Unidad 3):** Jerarquía de clases con encapsulamiento (`EntidadJuego` $\rightarrow$ `Jugador`, `Heroe`, `Equipo`, `Partida`), cálculo matricial vectorial con **NumPy** (desviación estándar, varianza e *Índice de Equidad Competitiva* del 99.99%) y análisis tabular con **Pandas** (`groupby` y métricas por rol).
4. **Servidor Web Interactivo:** Dashboard visual desarrollado en **Flask** para auditoría y visualización del sistema en tiempo real.

---

## 📂 Estructura del Repositorio
```text
proyecto_lenguajeprogramacion/
├── data/
│   ├── jugadores.csv                    # Dataset con 50 perfiles de prueba y métricas
│   └── heroes.csv                       # Catálogo con 18 campeones, arquetipos y counters
├── docs/
│   ├── INFORME_PROYECTO_FINAL_LP.docx   # Informe Word 100% completo según rúbrica
│   ├── PRESENTACION_PROYECTO_FINAL_LP.pptx # Presentación formal PPTX de 12 diapositivas
│   └── REPARTO_TAREAS_Y_PPTX.md         # Plan de asignación de roles y estructura
├── src/
│   ├── __init__.py
│   ├── funcional/
│   │   └── metrics.py                   # Funciones puras, lambdas, map/filter, recursión
│   ├── logico/
│   │   └── engine_rules.py              # Hechos, predicados y reglas de inferencia
│   ├── multiparadigma/
│   │   ├── models.py                    # Jerarquía de clases POO
│   │   └── analytics.py                 # Analítica vectorial con NumPy y Pandas
│   ├── main.py                          # Pipeline ejecutable por consola
│   ├── server.py                        # Servidor Web y Dashboard interactivo en Flask
│   ├── generate_word.py                 # Generador del informe formal Word
│   └── generate_pptx.py                 # Generador de la presentación formal PPTX
├── requirements.txt                     # Dependencias del proyecto
└── README.md                            # Guía y documentación del proyecto
```

---

## 🛠️ Instalación y Requisitos

### Requisitos Previos
- Python 3.10 o superior (probado en Python 3.13)
- Gestor de paquetes `pip`

### 1. Clonar el repositorio
```bash
git clone https://github.com/alonsolmz/LenguajedeProgramacionProyecto.git
cd LenguajedeProgramacionProyecto
```

### 2. Instalar dependencias
```bash
pip install -r requirements.txt
```

---

## 🚀 Modos de Ejecución

### Opción A: Ejecución por Consola (CLI Pipeline)
Ejecuta secuencialmente los tres paradigmas, mostrando el filtrado funcional, la partición recursiva, el diagnóstico lógico y el reporte estadístico de NumPy y Pandas:
```bash
python src/main.py
```

### Opción B: Ejecución con Servidor Web Interactivo (Dashboard en Vivo)
Inicia el servidor local en Flask para acceder al panel visual de control:
```bash
python src/server.py
```
Luego abre tu navegador web en:  
👉 **[http://localhost:5000](http://localhost:5000)**

Desde allí podrás re-ejecutar el matchmaking en vivo, ver las escuadras balanceadas, inspeccionar el motor lógico de counter-picks y explorar las estadísticas vectoriales.

---

## 📊 Entregables del Proyecto
1. **Informe Final del Proyecto (Word):** Ubicado en `docs/INFORME_PROYECTO_FINAL_LP.docx` estructurado del punto I al XIV conforme a la rúbrica UTP.
2. **Presentación para Sustentación (PPTX):** Ubicado en `docs/PRESENTACION_PROYECTO_FINAL_LP.pptx` con 12 diapositivas estilizadas.
3. **Código Fuente y Repositorio:** Disponible en GitHub bajo control de versiones Git.

---

## 👥 Equipo de Desarrollo
- Proyecto Final de Investigación Multiparadigma - UTP 2026.
