# PlayStation PC ETL & Enrichment Pipeline

Este proyecto es un sistema de extracción, transformación y carga (ETL) desarrollado en Python para analizar datos sobre los juegos de PlayStation Studios lanzados en PC. Recopila información clave sobre ventas, presupuesto, base de jugadores y recepción crítica.

## Funcionalidad del Sistema

El sistema se divide en dos scripts principales:

### 1. Extracción, Transformación y Carga (ETL) - `ps_pc_etl.py`
Este script actúa como el flujo de trabajo principal:
- **Extracción (Extract):** Recopila datos en tiempo real de múltiples fuentes de forma automatizada.
  - **Steam API:** Obtiene el precio actual y la fecha de lanzamiento en PC de cada título.
  - **Steam Web:** Extrae el porcentaje de reseñas positivas de los usuarios.
  - **SteamCharts (Web Scraping):** Extrae el pico histórico de jugadores concurrentes (*All-time peak*).
  - **Metacritic (Web Scraping):** Recupera el *Metascore* extrayendo información estructurada (JSON-LD) para medir la recepción crítica.
- **Transformación (Transform):** Limpia y consolida los datos extraídos mediante operaciones nativas.
  - Limpieza y estandarización de campos de fechas a formato `datetime`.
  - Cálculo vectorizado para determinar los **Meses de Exclusividad** (tiempo entre el lanzamiento en consola y su llegada a PC).
  - Control de calidad y tipado dinámico manejando eficazmente valores faltantes (`NaN`).
- **Carga (Load):** Persiste el DataFrame final consolidado en un archivo de salida en formato Excel (`catalogo_completo_playstation.xlsx`).

### 2. Enriquecimiento de Datos - `ps_pc_enrichment.py`
Dado que ciertas métricas comerciales no están publicadas en tiendas ni APIs, este script complementa la información del archivo base:
- Lee el archivo Excel generado por el proceso ETL.
- Busca y rellena los valores nulos (`NaN`) en campos estratégicos (`Presupuesto_Estimado` y `Unidades_Vendidas_Estimadas`).
- Se apoya en datos internos predefinidos provenientes de fuentes confiables de la industria.
- Sobrescribe el archivo Excel, garantizando que el catálogo se encuentre completo para posteriores fases de análisis.

## Requisitos y Configuración

El proyecto requiere Python 3.x y depende de varias librerías de terceros (listadas en `requirements.txt`). Para instalar las dependencias:

```bash
pip install -r requirements.txt
```

**Dependencias principales:**
- `pandas` y `numpy`: Manipulación eficiente, operaciones vectorizadas y manejo de datos tabulares.
- `requests` y `beautifulsoup4`: Realización de peticiones HTTP, manejo de sesiones y web scraping estructural.
- `openpyxl`: Motor requerido por Pandas para la escritura de datos en formato `.xlsx`.

## Instrucciones de Ejecución

1. Ejecuta el pipeline ETL para recolectar datos en vivo y construir el archivo base:
   ```bash
   python ps_pc_etl.py
   ```
2. Ejecuta el script de enriquecimiento para completar métricas de negocio vacías:
   ```bash
   python ps_pc_enrichment.py
   ```

## Arquitectura y Buenas Prácticas (Clean Code)
El desarrollo de este sistema está alineado con prácticas rigurosas de Ingeniería de Software:
- **Estructura Modular (SRP):** Cada fase de extracción, transformación y carga está desacoplada en funciones puras y autónomas.
- **Eficiencia en Pandas:** Se prohíbe explícitamente el uso de `iterrows()`. Todas las transformaciones (ej. cálculo de meses) se ejecutan mediante operaciones nativas vectorizadas.
- **Trazabilidad Continua:** No se emplean simples `print()`. Se utiliza la librería `logging` de Python a lo largo de toda la ejecución para monitorizar el progreso (INFO) y diagnosticar problemas estructurales o bloqueos por servidor (ERROR).
- **Tipado Estricto (Type Hinting):** Todos los métodos documentan rigurosamente el tipo de argumentos esperados y su tipo de retorno.
- **Nomenclatura PEP 8:** Uso consistente de `snake_case` garantizando nombres descriptivos (ej. `fetch_metacritic_score`, `raw_steam_data`).
