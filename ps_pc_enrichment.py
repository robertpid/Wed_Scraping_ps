import logging
import pandas as pd
import numpy as np

# Configuración de Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def enrich_data(file_path: str):
    """
    Lee el archivo Excel, rellena valores nulos basándose en estimaciones
    confiables recopiladas y sobreescribe el archivo.
    """
    logging.info(f"Cargando {file_path} para enriquecimiento...")
    df = pd.read_excel(file_path, engine='openpyxl')
    
    # Datos de enriquecimiento (fuentes documentadas en el plan de implementación)
    enrichment_data = {
        "Days Gone": {"Presupuesto_Estimado": 250000000.0},
        "Marvel's Spider-Man: Miles Morales": {"Presupuesto_Estimado": 81700000.0},
        "Ratchet & Clank: Rift Apart": {"Presupuesto_Estimado": 81000000.0},
        "Concord": {"Presupuesto_Estimado": 400000000.0},
        "The Last of Us Part I": {"Unidades_Vendidas_Estimadas": 368000.0},
        "Predator: Hunting Grounds": {"Unidades_Vendidas_Estimadas": 210000.0},
        "Until Dawn": {"Unidades_Vendidas_Estimadas": 165000.0}
    }
    
    # Validar qué tan llenos están los datos antes
    missing_budget_before = df['Presupuesto_Estimado'].isna().sum()
    missing_sales_before = df['Unidades_Vendidas_Estimadas'].isna().sum()
    
    logging.info(f"Nulos ANTES - Presupuesto: {missing_budget_before}, Ventas: {missing_sales_before}")
    
    # Enriquecimiento de forma vectorizada
    for title, data in enrichment_data.items():
        mask = df['Titulo'] == title
        if 'Presupuesto_Estimado' in data:
            df.loc[mask & df['Presupuesto_Estimado'].isna(), 'Presupuesto_Estimado'] = data['Presupuesto_Estimado']
        if 'Unidades_Vendidas_Estimadas' in data:
            df.loc[mask & df['Unidades_Vendidas_Estimadas'].isna(), 'Unidades_Vendidas_Estimadas'] = data['Unidades_Vendidas_Estimadas']
            
    # Validar después del enriquecimiento
    missing_budget_after = df['Presupuesto_Estimado'].isna().sum()
    missing_sales_after = df['Unidades_Vendidas_Estimadas'].isna().sum()
    
    logging.info(f"Nulos DESPUÉS - Presupuesto: {missing_budget_after}, Ventas: {missing_sales_after}")
    
    # Sobreescribir el archivo original
    logging.info(f"Sobreescribiendo {file_path}...")
    df.to_excel(file_path, index=False, engine='openpyxl')
    logging.info("Archivo actualizado exitosamente.")
    
    print("\n--- INFO DEL DATAFRAME ENRIQUECIDO ---")
    df.info()

if __name__ == "__main__":
    try:
        enrich_data("catalogo_completo_playstation.xlsx")
    except Exception as e:
        logging.error(f"Fallo durante el enriquecimiento: {e}")
