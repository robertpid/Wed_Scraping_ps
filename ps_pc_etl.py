import logging
import time
import random
import re
import json
import pandas as pd
import numpy as np
import requests
from bs4 import BeautifulSoup

# --- Configuración de Logging ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# --- Configuración Anti-Ban ---
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9"
}

# --- Catálogo Maestro ---
GAMES_CATALOG = [
    {
        "title": "Horizon Zero Dawn Complete Edition",
        "app_id": "1151640",
        "metacritic_slug": "horizon-zero-dawn-complete-edition",
        "category": "Single-Player",
        "console_release_date": "2017-02-28",
        "budget_estimate": 45000000.0,
        "sales_estimate": 24300000.0 
    },
    {
        "title": "Days Gone",
        "app_id": "1259420",
        "metacritic_slug": "days-gone",
        "category": "Single-Player",
        "console_release_date": "2019-04-26",
        "budget_estimate": np.nan,
        "sales_estimate": 9000000.0
    },
    {
        "title": "God of War",
        "app_id": "1593500",
        "metacritic_slug": "god-of-war",
        "category": "Single-Player",
        "console_release_date": "2018-04-20",
        "budget_estimate": 44000000.0,
        "sales_estimate": 23000000.0
    },
    {
        "title": "Marvel's Spider-Man Remastered",
        "app_id": "1817070",
        "metacritic_slug": "marvels-spider-man-remastered",
        "category": "Single-Player",
        "console_release_date": "2018-09-07",
        "budget_estimate": 90000000.0,
        "sales_estimate": 33000000.0
    },
    {
        "title": "Marvel's Spider-Man: Miles Morales",
        "app_id": "1817190",
        "metacritic_slug": "marvels-spider-man-miles-morales",
        "category": "Single-Player",
        "console_release_date": "2020-11-12",
        "budget_estimate": np.nan,
        "sales_estimate": 14400000.0
    },
    {
        "title": "Returnal",
        "app_id": "1649240",
        "metacritic_slug": "returnal",
        "category": "Single-Player",
        "console_release_date": "2021-04-30",
        "budget_estimate": np.nan,
        "sales_estimate": 1000000.0
    },
    {
        "title": "The Last of Us Part I",
        "app_id": "1888930",
        "metacritic_slug": "the-last-of-us-part-i",
        "category": "Single-Player",
        "console_release_date": "2022-09-02",
        "budget_estimate": np.nan,
        "sales_estimate": np.nan
    },
    {
        "title": "Ratchet & Clank: Rift Apart",
        "app_id": "1895880",
        "metacritic_slug": "ratchet-clank-rift-apart",
        "category": "Single-Player",
        "console_release_date": "2021-06-11",
        "budget_estimate": np.nan,
        "sales_estimate": 2720000.0
    },
    {
        "title": "Horizon Forbidden West Complete Edition",
        "app_id": "2420110",
        "metacritic_slug": "horizon-forbidden-west-complete-edition",
        "category": "Single-Player",
        "console_release_date": "2022-02-18",
        "budget_estimate": 212000000.0,
        "sales_estimate": 8400000.0
    },
    {
        "title": "Ghost of Tsushima DIRECTOR'S CUT",
        "app_id": "2215430",
        "metacritic_slug": "ghost-of-tsushima-directors-cut",
        "category": "Single-Player",
        "console_release_date": "2020-07-17",
        "budget_estimate": 60000000.0,
        "sales_estimate": 9730000.0
    },
    {
        "title": "HELLDIVERS 2",
        "app_id": "553850",
        "metacritic_slug": "helldivers-2",
        "category": "Multiplayer",
        "console_release_date": "2024-02-08",
        "budget_estimate": np.nan,
        "sales_estimate": 12000000.0
    },
    {
        "title": "Concord",
        "app_id": "2443720",
        "metacritic_slug": "concord",
        "category": "Multiplayer",
        "console_release_date": "2024-08-23",
        "budget_estimate": np.nan,
        "sales_estimate": 25000.0
    },
    {
        "title": "Predator: Hunting Grounds",
        "app_id": "1556200",
        "metacritic_slug": "predator-hunting-grounds",
        "category": "Multiplayer",
        "console_release_date": "2020-04-24",
        "budget_estimate": np.nan,
        "sales_estimate": np.nan
    },
    {
        "title": "Until Dawn",
        "app_id": "2172010",
        "metacritic_slug": "until-dawn-2024",
        "category": "Single-Player",
        "console_release_date": "2015-08-26",
        "budget_estimate": np.nan,
        "sales_estimate": np.nan
    }
]

def check_response_status(response: requests.Response, url: str) -> None:
    """Verifica si la respuesta HTTP es exitosa o si hay bloqueos."""
    if response.status_code in [403, 429]:
        error_msg = f"Bloqueo detectado (HTTP {response.status_code}) al acceder a {url}. Deteniendo ejecución."
        logging.error(error_msg)
        raise requests.exceptions.RequestException(error_msg)
    response.raise_for_status()

def fetch_steam_appdetails(app_id: str) -> tuple:
    """Extrae precio actual y fecha de lanzamiento en PC de la API de Steam."""
    url = f"https://store.steampowered.com/api/appdetails?appids={app_id}"
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        check_response_status(response, url)
        data = response.json()
        if data and str(app_id) in data and data[str(app_id)].get("success"):
            app_data = data[str(app_id)]["data"]
            price_info = app_data.get("price_overview", {})
            # El precio viene en centavos (ej. 4999 para $49.99). Extraer final.
            price = price_info.get("final", np.nan)
            if pd.notna(price):
                price = float(price) / 100.0
            
            release_date_str = app_data.get("release_date", {}).get("date", np.nan)
            return price, release_date_str
        return np.nan, np.nan
    except Exception as e:
        logging.warning(f"Error al obtener appdetails para Steam App {app_id}: {e}")
        return np.nan, np.nan

def fetch_steam_reviews(app_id: str) -> float:
    """Extrae el porcentaje de reseñas positivas de Steam."""
    url = f"https://store.steampowered.com/appreviews/{app_id}?json=1&language=all"
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        check_response_status(response, url)
        data = response.json()
        query_summary = data.get("query_summary", {})
        total_positive = query_summary.get("total_positive", 0)
        total_reviews = query_summary.get("total_reviews", 0)
        
        if total_reviews > 0:
            return round((total_positive / total_reviews) * 100, 2)
        return np.nan
    except Exception as e:
        logging.warning(f"Error al obtener reviews para Steam App {app_id}: {e}")
        return np.nan

def fetch_steamcharts_peak(app_id: str) -> float:
    """Raspa steamcharts.com para extraer el All-time peak players."""
    url = f"https://steamcharts.com/app/{app_id}"
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        check_response_status(response, url)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # En steamcharts, las estadisticas estan en <div class="app-stat">
        app_stats = soup.find_all('div', class_='app-stat')
        for stat in app_stats:
            text_content = stat.get_text().lower()
            if 'all-time peak' in text_content:
                num_span = stat.find('span', class_='num')
                if num_span:
                    peak_str = num_span.text.replace(',', '').strip()
                    return float(peak_str)
        return np.nan
    except Exception as e:
        logging.warning(f"Error al raspar SteamCharts para App {app_id}: {e}")
        return np.nan

def fetch_metacritic_score(slug: str) -> float:
    """Raspa metacritic.com para extraer el Metascore.
    Debido a su estructura web moderna, utilizamos extracción del ld+json si existe."""
    # Nota: Metacritic usa URLs como https://www.metacritic.com/game/horizon-zero-dawn-complete-edition/
    url = f"https://www.metacritic.com/game/{slug}/"
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        check_response_status(response, url)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Buscar en el JSON-LD
        scripts = soup.find_all('script', type='application/ld+json')
        for script in scripts:
            if not script.string:
                continue
            try:
                json_data = json.loads(script.string)
                if isinstance(json_data, dict) and json_data.get('@type') == 'VideoGame':
                    agg_rating = json_data.get('aggregateRating', {})
                    score = agg_rating.get('ratingValue')
                    if score:
                        return float(score)
            except json.JSONDecodeError:
                pass
                
        # Método alternativo: buscar en la clase c-productScoreInfo
        score_div = soup.find('div', class_=re.compile(r'c-productScoreInfo_scoreNumber'))
        if score_div:
            score_span = score_div.find('span')
            if score_span:
                return float(score_span.text.strip())
        
        return np.nan
    except Exception as e:
        logging.warning(f"Error al raspar Metacritic para slug {slug}: {e}")
        return np.nan

def extract_all_data(catalog: list) -> pd.DataFrame:
    """Orquesta la extracción de datos de todas las fuentes y consolida en un DataFrame."""
    raw_data = []
    total_games = len(catalog)
    
    for idx, game in enumerate(catalog, 1):
        logging.info(f"Procesando juego {idx}/{total_games}: {game['title']}")
        
        # Extraer Steam Data
        price, pc_release_date = fetch_steam_appdetails(game['app_id'])
        positive_reviews_pct = fetch_steam_reviews(game['app_id'])
        
        # Extraer SteamCharts Peak
        peak_players = fetch_steamcharts_peak(game['app_id'])
        
        # Extraer Metacritic Score
        metascore = fetch_metacritic_score(game['metacritic_slug'])
        
        # Consolidar fila
        row = {
            "Titulo": game['title'],
            "Estudio_Desarrollador": "PlayStation Studios", # Simplificado por catalog
            "Fecha_Lanzamiento_Consola": game['console_release_date'],
            "Fecha_Lanzamiento_PC": pc_release_date,
            "Precio_Actual": price,
            "Porcentaje_Resenas_Positivas_Steam": positive_reviews_pct,
            "Pico_Historico_Jugadores": peak_players,
            "Metascore": metascore,
            "Unidades_Vendidas_Estimadas": game['sales_estimate'],
            "Presupuesto_Estimado": game['budget_estimate'],
            "Categoria": game['category']
        }
        raw_data.append(row)
        
        # Pausa anti-baneo aleatoria (2 a 6 segundos)
        if idx < total_games:
            sleep_time = random.uniform(2.0, 6.0)
            logging.info(f"Esperando {sleep_time:.2f} segundos para evitar baneos...")
            time.sleep(sleep_time)
            
    return pd.DataFrame(raw_data)

def transform_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Realiza la limpieza, conversión de tipos y cálculos lógicos."""
    logging.info("Iniciando transformación de datos...")
    
    # 1. Limpieza de fechas a datetime (manejando errores como NaT)
    # Steam API a veces devuelve "Aug 7, 2020", vamos a asegurarnos que Pandas lo entienda.
    df['Fecha_Lanzamiento_Consola'] = pd.to_datetime(df['Fecha_Lanzamiento_Consola'], errors='coerce')
    df['Fecha_Lanzamiento_PC'] = pd.to_datetime(df['Fecha_Lanzamiento_PC'], errors='coerce')
    
    # 2. Cálculo Vectorizado: Meses de Exclusividad
    # Se calcula la diferencia en días y se divide por un aproximado de días en un mes (30.44)
    # y se redondea para tener meses enteros u homogeneos.
    dias_diferencia = (df['Fecha_Lanzamiento_PC'] - df['Fecha_Lanzamiento_Consola']).dt.days
    df['Meses_Exclusividad'] = round(dias_diferencia / 30.44, 1)
    
    # 3. Tipado y sustitución de nulos
    # Aseguramos que los números sean float y manejamos NaNs (ya manejados en extracción en su mayoría).
    num_cols = [
        'Precio_Actual', 'Porcentaje_Resenas_Positivas_Steam', 'Pico_Historico_Jugadores', 
        'Metascore', 'Unidades_Vendidas_Estimadas', 'Presupuesto_Estimado', 'Meses_Exclusividad'
    ]
    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Rellenar strings vacios si hubiese
    df.replace({"": np.nan}, inplace=True)
    
    logging.info("Transformación finalizada.")
    return df

def load_data(df: pd.DataFrame, filename: str) -> None:
    """Exporta el DataFrame a un archivo Excel."""
    logging.info(f"Guardando datos en {filename}...")
    try:
        # Exportar sin index, utilizando engine openpyxl
        df.to_excel(filename, index=False, engine='openpyxl')
        logging.info("Archivo guardado exitosamente.")
    except Exception as e:
        logging.error(f"Error al guardar el archivo Excel: {e}")
        raise

if __name__ == "__main__":
    try:
        logging.info("Iniciando Pipeline ETL para PlayStation Studios en PC...")
        raw_df = extract_all_data(GAMES_CATALOG)
        clean_df = transform_dataframe(raw_df)
        
        output_filename = "catalogo_completo_playstation.xlsx"
        load_data(clean_df, output_filename)
        
        # Imprimir resumen de los datos
        print("\n--- INFO DEL DATAFRAME ---")
        clean_df.info()
        print("\n--- ESTADÍSTICAS DESCRIPTIVAS ---")
        print(clean_df.describe())
        
        logging.info("Pipeline completado exitosamente.")
        
    except Exception as global_e:
        logging.error(f"El pipeline falló y se detuvo inesperadamente: {global_e}")
