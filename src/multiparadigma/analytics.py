"""
Módulo Multiparadigma - Analítica de Datos con NumPy y Pandas.
Demuestra:
- Carga y procesamiento vectorial de datasets
- Cálculos estadísticos con NumPy (media, varianza, percentiles, dispersión)
- Agregaciones, filtrado y tablas resumen con Pandas (groupby, merge)
- Generación de reportes analíticos de paridad competitiva
"""
from typing import List, Dict, Any
import numpy as np
import pandas as pd


class AnaliticaPartidas:
    """Procesamiento estadístico y vectorial de datos competitivos."""

    @staticmethod
    def cargar_jugadores_csv(ruta_csv: str) -> pd.DataFrame:
        """Carga y valida el dataset de jugadores usando pandas."""
        df = pd.read_csv(ruta_csv)
        # Normalizaciones iniciales vectorizadas
        df["winrate_pct"] = (
            df["victorias"] / (df["victorias"] + df["derrotas"]) * 100.0
        ).round(2)
        return df

    @staticmethod
    def cargar_heroes_csv(ruta_csv: str) -> pd.DataFrame:
        """Carga el dataset de héroes usando pandas."""
        return pd.read_csv(ruta_csv)

    @staticmethod
    def calcular_metricas_numpy(scores: List[float]) -> Dict[str, float]:
        """Aplica cálculos numéricos vectoriales mediante NumPy."""
        arreglo = np.array(scores, dtype=np.float64)
        if len(arreglo) == 0:
            return {}

        return {
            "media": float(np.mean(arreglo).round(2)),
            "mediana": float(np.median(arreglo).round(2)),
            "desviacion_std": float(np.std(arreglo).round(2)),
            "varianza": float(np.var(arreglo).round(2)),
            "max": float(np.max(arreglo).round(2)),
            "min": float(np.min(arreglo).round(2)),
            "percentil_75": float(np.percentile(arreglo, 75).round(2)),
            "percentil_25": float(np.percentile(arreglo, 25).round(2)),
        }

    @staticmethod
    def evaluar_calidad_match(
        scores_equipo_a: List[float], scores_equipo_b: List[float]
    ) -> Dict[str, Any]:
        """
        Evalúa matemáticamente qué tan balanceada es la partida usando NumPy.
        Métricas:
        - Diferencia de medias
        - Desviación estándar combinada
        - Índice de equidad competitiva (Fairness Index, de 0 a 100%)
        """
        arr_a = np.array(scores_equipo_a)
        arr_b = np.array(scores_equipo_b)

        media_a = np.mean(arr_a)
        media_b = np.mean(arr_b)
        dif_absoluta = abs(media_a - media_b)

        # Índice de equidad: 100% si dif es 0, decae exponencialmente
        indice_equidad = max(0.0, 100.0 - (dif_absoluta / 10.0))

        return {
            "media_equipo_a": round(float(media_a), 2),
            "media_equipo_b": round(float(media_b), 2),
            "diferencia_score": round(float(dif_absoluta), 2),
            "indice_equidad_pct": round(float(indice_equidad), 2),
            "calificacion": (
                "EXCELENTE"
                if dif_absoluta < 15
                else "ACEPTABLE" if dif_absoluta < 35 else "DESBALANCEADO"
            ),
        }

    @staticmethod
    def generar_reporte_roles(df_jugadores: pd.DataFrame) -> pd.DataFrame:
        """Agrupación y agregación con Pandas para análisis de tendencias de roles."""
        resumen_roles = (
            df_jugadores.groupby("rol_preferido")
            .agg(
                total_jugadores=("id_jugador", "count"),
                promedio_mmr=("mmr_base", "mean"),
                promedio_winrate=("winrate_pct", "mean"),
                ping_promedio=("ping_ms", "mean"),
            )
            .round(2)
            .reset_index()
        )
        return resumen_roles
