# Sistema Inteligente de Balanceo de Partidas (Matchmaking) y Deducción de Sinergias Estratégicas

**Curso:** Lenguajes de Programación (100000SI68)  
**Institución:** Universidad Tecnológica del Perú (UTP)  
**Proyecto:** Proyecto Final de Investigación Multiparadigma  

---

## 📌 Descripción del Proyecto
Este proyecto desarrolla un motor computacional integral para resolver la problemática del desbalance competitivo y la ineficiencia táctica en videojuegos multijugador y plataformas de e-sports. 
El software demuestra de forma práctica y rigurosa la aplicación de los **tres paradigmas estudiados**:
1. **Paradigma Funcional:** Pipeline de cálculo inmutable, funciones puras, lambdas, `map`/`filter`/`reduce` y algoritmo recursivo de partición de colas.
2. **Paradigma Lógico:** Base de conocimiento declarativa, predicados, unificación y motor de reglas para diagnóstico de composición y deducción de *counter-picks*.
3. **Multiparadigma (POO + Ciencia de Datos):** Modelado de entidades del dominio (`Jugador`, `Heroe`, `Equipo`, `Partida`) y procesamiento estadístico vectorial con **NumPy** y **Pandas**.

---

## 🚀 Estructura del Repositorio
```text
proyecto_lenguajeprogramacion/
├── data/
│   ├── jugadores.csv            # Dataset con métricas de 30 jugadores
│   └── heroes.csv               # Dataset de campeones, arquetipos y counters
├── docs/
│   └── INFORME_PROYECTO_FINAL_LP.docx  # Documento formal Word según rúbrica
├── src/
│   ├── __init__.py
│   ├── funcional/
│   │   └── metrics.py           # Funciones puras, lambdas, map/filter/reduce, recursión
│   ├── logico/
│   │   └── engine_rules.py      # Hechos, predicados y reglas de inferencia
│   ├── multiparadigma/
│   │   ├── models.py            # Clases y objetos (POO)
│   │   └── analytics.py         # Análisis numérico con NumPy y DataFrames con Pandas
│   └── main.py                  # Orquestador del pipeline completo
├── requirements.txt             # Dependencias del proyecto
└── README.md                    # Documentación del repositorio
```

---

## 🛠️ Instalación y Ejecución

### 1. Clonar el repositorio
```bash
git clone <URL_DE_TU_REPOSITORIO>
cd proyecto_lenguajeprogramacion
```

### 2. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 3. Ejecutar el proyecto
```bash
python src/main.py
```

---

## 📊 Demostración de los Tres Paradigmas

### 1. Paradigma Funcional (`src/funcional/metrics.py`)
- **Inmutabilidad:** Ninguna función modifica los diccionarios o listas recibidos.
- **Funciones puras:** `calcular_kda`, `calcular_winrate`, `calcular_performance_score`.
- **Funciones de Orden Superior:** `map()` para enriquecer el dataset, `filter()` para descartar jugadores con ping alto o score deficiente, y `reduce()` para sumatorias de métricas.
- **Recursión:** `balancear_equipos_recursivo()` divide jugadores sin bucles imperativos destructivos.

### 2. Paradigma Lógico (`src/logico/engine_rules.py`)
- **Base de Conocimiento:** Conjunto de hechos sobre roles esenciales (`Tanque`, `Soporte`, `Tirador`), sinergias y ventajas de combate.
- **Predicados:** `tiene_rol(Equipo, Rol)`, `contar_rol(Equipo, Rol)`.
- **Reglas de Inferencia:** 
  - Regla de Composición Balanceada (identifica carencias y sobresaturaciones).
  - Regla de Contra-Estrategia / *Counter-pick* (deduce contramedidas óptimas frente a la formación enemiga).

### 3. Paradigma Multiparadigma (POO + Pandas/NumPy)
- **POO (`src/multiparadigma/models.py`):** Jerarquía de clases (`EntidadJuego` $\rightarrow$ `Jugador`, `Heroe`), encapsulamiento de atributos con properties, y agregación en `Equipo` y `Partida`.
- **NumPy (`src/multiparadigma/analytics.py`):** Cálculo de desviación estándar, varianza, percentiles y el *Índice de Equidad Competitiva* (Fairness Index).
- **Pandas (`src/multiparadigma/analytics.py`):** Agrupación (`groupby`), agregaciones vectorizadas y generación de reportes tabulares por rol.

---

## 👥 Autores
- Proyecto Académico UTP - Curso de Lenguajes de Programación (100000SI68).
