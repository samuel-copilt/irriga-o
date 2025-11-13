import requests
import os

API_KEY = os.getenv("OPENWEATHER_API_KEY")
LAT = os.getenv("LAT") # SUA LATITUDE
LON = os.getenv("LON") # SUA LONGITUDE

def get_weather_forecast():
    if not API_KEY:
        return None
        
    url = f"http://api.openweathermap.org/data/2.5/forecast?lat={LAT}&lon={LON}&appid={API_KEY}&units=metric&lang=pt_br"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Erro ao buscar previsão do tempo: {e}")
        return None

def will_rain_soon():
    forecast = get_weather_forecast()
    if not forecast:
        return False # Se não conseguir a previsão, assume que não vai chover

    # Verifica as próximas 12 horas (4 previsões de 3h)
    for item in forecast['list'][:4]:
        if 'rain' in item and item['rain']['3h'] > 2.5: # Se chance de chuva > 2.5mm
            return True
    return False