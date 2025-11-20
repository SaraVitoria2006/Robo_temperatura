import requests
from datetime import datetime

def clima(latitude, longitude):
    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={latitude}&longitude={longitude}"
        f"&hourly=temperature_2m,precipitation,weathercode&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,weathercode&current_weather=true&timezone=auto"
    )
    dados = requests.get(url).json()

    # Clima atual
    clima_atual = dados["current_weather"]
    temp = clima_atual["temperature"]
    vento = clima_atual["windspeed"]
    codigo = clima_atual["weathercode"]

    alertas = {
        0: "Céu limpo",
        1: "Parcialmente nublado",
        2: "Nublado",
        45: "Nevoeiro",
        48: "Nevoeiro depositado",
        51: "Garoa leve",
        61: "Chuva leve",
        63: "Chuva moderada",
        65: "Chuva forte",
        71: "Neve leve",
        95: "Tempestade",
    }

    descricao = alertas.get(codigo, "Clima desconhecido")

    # Previsão diária
    daily = dados.get("daily", {})
    dias = []
    for i in range(len(daily.get("time", []))):
        dia_info = {
            "data": daily["time"][i],
            "temp_max": daily["temperature_2m_max"][i],
            "temp_min": daily["temperature_2m_min"][i],
            "precip": daily["precipitation_sum"][i],
            "weather": alertas.get(daily["weathercode"][i], "Desconhecido")
        }
        dias.append(dia_info)

    # Previsão horária
    hourly = dados.get("hourly", {})
    horas = []
    for i in range(len(hourly.get("time", []))):
        hora_info = {
            "hora": hourly["time"][i],
            "temp": hourly["temperature_2m"][i],
            "precip": hourly["precipitation"][i],
            "weather": alertas.get(hourly["weathercode"][i], "Desconhecido")
        }
        horas.append(hora_info)

    return temp, vento, descricao, dias, horas
