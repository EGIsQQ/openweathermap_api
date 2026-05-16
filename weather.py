import requests
from datetime import datetime


API_KEY = 'YOUR_API_KEY_HERE'  # Замените на ваш реальный API-ключ от OpenWeatherMap
BASE_URL = "https://api.openweathermap.org/data/2.5"

 
UNITS = "metric"        
LANG  = "ru"              
FORECAST_DAYS = 5 

def get(endpoint: str, params: dict) -> dict:
    params = {"appid": API_KEY, "units": UNITS, "lang": LANG, **params}
    response = requests.get(f"{BASE_URL}/{endpoint}", params=params, timeout=10)
 
    if response.status_code == 401:
        raise RuntimeError("Неверный API-ключ. Проверьте переменную OWM_API_KEY.")
    if response.status_code == 404:
        raise RuntimeError("Город не найден. Проверьте написание.")
    response.raise_for_status()
    return response.json()

def unit_label() -> str:
    return {"metric": "°C", "imperial": "°F", "standard": "K"}.get(UNITS, "")
 
def wind_direction(deg: float) -> str:
    directions = ["С", "СВ", "В", "ЮВ", "Ю", "ЮЗ", "З", "СЗ"]
    return directions[round(deg / 45) % 8]

def get_current_weather(city: str) -> dict:
    return get("weather", {"q": city})
 
 
def get_forecast(city: str) -> dict:
    return get("forecast", {"q": city, "cnt": FORECAST_DAYS * 8})


def print_current(data: dict) -> None:
    u = unit_label()
    city    = data["name"]
    country = data["sys"]["country"]
    desc    = data["weather"][0]["description"].capitalize()
    temp    = data["main"]["temp"]
    feels   = data["main"]["feels_like"]
    humidity= data["main"]["humidity"]
    pressure= data["main"]["pressure"]
    wind_sp = data["wind"]["speed"]
    wind_dir= wind_direction(data["wind"].get("deg", 0))
    vis     = data.get("visibility", 0) / 1000
    sunrise = datetime.fromtimestamp(data["sys"]["sunrise"]).strftime("%H:%M")
    sunset  = datetime.fromtimestamp(data["sys"]["sunset"]).strftime("%H:%M")
    updated = datetime.fromtimestamp(data["dt"]).strftime("%d.%m.%Y %H:%M")
 
    print(f"\n{'─'*45}")
    print(f"  🌍  {city}, {country}  |  Обновлено: {updated}")
    print(f"{'─'*45}")
    print(f"  {desc}")
    print(f"  🌡  Температура : {temp}{u}  (ощущается {feels}{u})")
    print(f"  💧  Влажность   : {humidity}%")
    print(f"  🔵  Давление    : {pressure} гПа")
    print(f"  💨  Ветер       : {wind_sp} м/с, {wind_dir}")
    print(f"  👁  Видимость   : {vis:.1f} км")
    print(f"  🌅  Восход      : {sunrise}   🌇  Закат : {sunset}")
    print(f"{'─'*45}\n")
 
 
def print_forecast(data: dict) -> None:
    u = unit_label()
    city    = data["city"]["name"]
    country = data["city"]["country"]
    items   = data["list"]
 
    print(f"\n  📅  5-дневный прогноз для {city}, {country}\n")
    current_date = None
 
    for item in items:
        dt   = datetime.fromtimestamp(item["dt"])
        date = dt.strftime("%d.%m (%a)")
        time = dt.strftime("%H:%M")
        temp = item["main"]["temp"]
        desc = item["weather"][0]["description"]
        wind = item["wind"]["speed"]
        pop  = int(item.get("pop", 0) * 100) 
 
        if date != current_date:
            print(f"  ── {date} {'─'*34}")
            current_date = date
 
        print(f"    {time}  {temp:+5.1f}{u}  {desc:<25}  💨{wind:.1f} м/с  🌧{pop}%")
 
    print()

def main():
    
 
    # Город можно передать аргументом командной строки или использовать дефолтный
    city = "Moscow"
 
    print(f"\n🔍  Запрашиваю погоду для: {city}")
 
    # Текущая погода
    current = get_current_weather(city)
    print_current(current)
 
    # Прогноз на 5 дней
    forecast = get_forecast(city)
    print_forecast(forecast)
 
 
if __name__ == "__main__":
    main()