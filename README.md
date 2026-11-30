# NEXUS ARENA — Competitive Matchmaking & Tactical Synergy Engine

## 📌 ¿Qué es este proyecto?
**NEXUS ARENA** es una plataforma inteligente de emparejamiento competitivo (*matchmaking*) y análisis táctico en tiempo real diseñada para videojuegos multijugador 5 vs 5 y entornos de e-sports.

A diferencia de los sistemas convencionales que solo promedian un puntaje estático (MMR/Elo), este proyecto combina **tres paradigmas de programación** (Funcional, Lógico y Multiparadigma POO + Ciencia de Datos) para:
- **Filtrar y equilibrar colas de jugadores** garantizando inmutabilidad, baja latencia y paridad matemática extrema (Índice de Equidad superior al 99%).
- **Auditar composiciones de equipo en vivo** mediante un motor de inferencia lógica que detecta roles críticos ausentes, evalúa sinergias y recomienda *counter-picks* estratégicos frente al equipo rival.
- **Analizar métricas globales** con procesamiento vectorial (`NumPy` y `Pandas`) e interactuar mediante un **Dashboard Web en tiempo real** construido con Flask y Chart.js.

---

## ✨ Funcionalidades Principales
- **Arena Matchmaker Interactivo:** Configura filtros de latencia máxima (ping) y score mínimo en vivo, alterna entre modos de emparejamiento (*Role Queue*, *Top 10*, *Aleatorio*), modifica los héroes de cada jugador en el draft y simula el desenlace de la partida con cálculo probabilístico de victoria y MVP.
- **Pool de Jugadores y Registro:** Busca jugadores por nickname, filtra por rol y registra nuevos jugadores directamente desde la interfaz web.
- **Laboratorio Táctico & Catálogo de Héroes:** Arma composiciones rivales de hasta 5 roles para deducir en tiempo real sus debilidades y los mejores *counter-picks* disponibles.
- **Analítica Global:** Visualiza estadísticas descriptivas (media, mediana, desviación estándar, percentiles), tablas por rol e histogramas de distribución de habilidad.

---

## 📂 Estructura del Proyecto
```text
LenguajedeProgramacionProyecto/
├── data/
│   ├── jugadores.csv           # Dataset inicial de jugadores (50+ perfiles)
│   └── heroes.csv              # Catálogo de campeones, roles y counters
├── src/
│   ├── funcional/
│   │   └── metrics.py          # Funciones puras, map/filter/reduce, recursión
│   ├── logico/
│   │   └── engine_rules.py     # Base de conocimiento, predicados e inferencia
│   ├── multiparadigma/
│   │   ├── models.py           # Clases POO (Jugador, Heroe, Equipo, Partida)
│   │   └── analytics.py        # Analítica estadística con NumPy y Pandas
│   ├── static/
│   │   ├── style.css           # Estilos del dashboard web
│   │   └── app.js              # Lógica interactiva SPA y gráficos Chart.js
│   ├── templates/
│   │   └── index.html          # Interfaz web principal
│   ├── main.py                 # Ejecución directa en consola (CLI)
│   └── server.py               # Servidor web y API REST en Flask
├── requirements.txt            # Dependencias del proyecto
└── README.md                   # Documentación del repositorio
```

---

## 🚀 Cómo Instalar y Ejecutar el Proyecto

### Requisitos previos
- **Python 3.10 o superior** instalado en tu sistema.
- **Git** (opcional, para clonar el repositorio).

### 1. Clonar el repositorio
```bash
git clone https://github.com/alonsolmz/LenguajedeProgramacionProyecto.git
cd LenguajedeProgramacionProyecto
```

### 2. Instalar las dependencias
```bash
pip install -r requirements.txt
```

### 3. Ejecutar la aplicación web (Recomendado)
Inicia el servidor local ejecutando:
```bash
python src/server.py
```
Luego abre tu navegador web e ingresa a:  
👉 **[http://localhost:5000](http://localhost:5000)**

### 4. Ejecutar en modo consola (Opcional)
Si deseas ver la salida del pipeline directamente en la terminal:
```bash
python src/main.py
```
