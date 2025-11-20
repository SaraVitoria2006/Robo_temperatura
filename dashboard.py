import streamlit as st
import requests
from clima import clima
from voz import falar
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import threading
import pytz
import folium
from streamlit_folium import st_folium


st.set_page_config(page_title="🌦 Robo do Clima Portfolio", layout="wide")
st.markdown("""
<h1 style='text-align:center;color:#0f4c75; font-family:Arial;'>🌦 Robo do Clima Portfolio Showcase</h1>
<p style='text-align:center;color:#3282b8; font-family:Arial;'>Dashboard elegante, interativo e pronto para apresentação de portfólio!</p>
""", unsafe_allow_html=True)


ICONE_CLIMA = {
    "céu limpo": "☀️",
    "nublado": "🌥",
    "chuva": "🌧",
    "tempestade": "⛈"
}


def falar_thread(texto):
    threading.Thread(target=falar, args=(texto,), daemon=True).start()

def conforto_termico(temp, vento):
    if temp <= 10:
        return "Frio ❄️"
    elif temp <= 25:
        return "Agradável 🙂"
    else:
        return "Quente 🔥"

def obter_coordenadas(cidade_nome):
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={cidade_nome}&count=1"
    resp = requests.get(url).json()
    if "results" in resp and len(resp["results"]) > 0:
        lat = resp["results"][0]["latitude"]
        lon = resp["results"][0]["longitude"]
        cidade_real = resp["results"][0]["name"]
        timezone = resp["results"][0].get("timezone", "UTC")
        return lat, lon, cidade_real, timezone
    else:
        st.warning("Cidade não encontrada.")
        return None, None, None, None


cidade_input = st.text_input("Digite uma cidade (ou deixe vazio para usar localização automática):")
auto_refresh = st.checkbox("Atualizar automaticamente a cada 30 minutos", value=False)

if auto_refresh:
    from streamlit_autorefresh import st_autorefresh
    st_autorefresh(interval=1800*1000, key="auto_refresh")  # 30 minutos


def atualizar_clima(cidade_input):
    
    if cidade_input:
        lat, lon, cidade_real, timezone = obter_coordenadas(cidade_input)
    else:
        import geocoder
        g = geocoder.ip('me')
        lat, lon = g.latlng if g.ok else (-23.55052, -46.633308)
        cidade_real = g.city if g.city else "São Paulo (fallback)"
        timezone = "America/Sao_Paulo"

    if not lat or not lon:
        st.error("Não foi possível obter a cidade.")
        return

    
    temp, vento, descricao, dias, horas = clima(lat, lon)
    conforto = conforto_termico(temp, vento)

   
    try:
        tz = pytz.timezone(timezone)
    except:
        tz = pytz.utc
    hora_local = datetime.now(tz).strftime("%H:%M:%S")

    
    alerta = ""
    cor_alerta = "#0f4c75"
    if "chuva" in descricao:
        alerta = "Leve um guarda-chuva! ☔"
        cor_alerta = "#1e90ff"
    elif "tempestade" in descricao:
        alerta = "Tempestade prevista! ⛈"
        cor_alerta = "#ff4c4c"
    elif "nublado" in descricao:
        alerta = "Dia nublado 🌥"
        cor_alerta = "#a0a0a0"
    else:
        alerta = "Dia ensolarado! ☀️"
        cor_alerta = "#ffb347"

    st.markdown(f"""
    <div style='background: linear-gradient(90deg,{cor_alerta}, #ffffff); border-radius:15px; padding:25px; text-align:center; font-size:24px; font-weight:bold; color:white;'>
    {ICONE_CLIMA.get(descricao,"☀️")} {alerta} - {cidade_real} ⏰ {hora_local}
    </div>
    """, unsafe_allow_html=True)

    
    falar_thread(f"Alerta: {alerta}. O clima em {cidade_real} agora é {descricao}, temperatura {temp}°C, vento {vento} km/h. Conforto: {conforto}")

    
    gauge_col1, gauge_col2, gauge_col3 = st.columns(3)
    fig_temp = go.Figure(go.Indicator(
        mode="gauge+number",
        value=temp,
        title={'text': "🌡 Temperatura (°C)"},
        gauge={'axis': {'range': [-10,50]},
               'bar': {'color': "#ff7f50"},
               'steps':[{'range':[ -10,0],'color':'#00f'}, {'range':[0,25],'color':'#0f0'}, {'range':[25,50],'color':'#f00'}]}))
    gauge_col1.plotly_chart(fig_temp, use_container_width=True)

    fig_vento = go.Figure(go.Indicator(
        mode="gauge+number",
        value=vento,
        title={'text': "💨 Vento (km/h)"},
        gauge={'axis': {'range': [0,150]},
               'bar': {'color': "#20b2aa"},
               'steps':[{'range':[0,30],'color':'#0f0'}, {'range':[30,70],'color':'#ff0'}, {'range':[70,150],'color':'#f00'}]}))
    gauge_col2.plotly_chart(fig_vento, use_container_width=True)

    fig_conforto = go.Figure(go.Indicator(
        mode="gauge+number",
        value=temp,
        title={'text': f"Índice de Conforto: {conforto}"},
        gauge={'axis': {'range': [-10,50]},
               'bar': {'color': "#ffb347"}}))
    gauge_col3.plotly_chart(fig_conforto, use_container_width=True)

  
    st.markdown("### 🗺 Localização da Cidade")
    mapa = folium.Map(location=[lat, lon], zoom_start=10)
    folium.Marker([lat, lon], tooltip=cidade_real, popup=f"{descricao} {temp}°C - Conforto: {conforto}").add_to(mapa)
    st_folium(mapa, width=700, height=400)

    
    st.markdown("### ⏱ Previsão Horária (24h)")
    horas_df = {
        "Hora": [datetime.fromisoformat(h["hora"]) for h in horas[:24]],
        "Temperatura (°C)": [h["temp"] for h in horas[:24]],
        "Precipitação (mm)": [h["precip"] for h in horas[:24]],
    }
    fig_horas = px.line(horas_df, x="Hora", y=["Temperatura (°C)", "Precipitação (mm)"],
                        labels={"value":"Medida","variable":"Parâmetro"},
                        markers=True,
                        color_discrete_map={"Temperatura (°C)":"#ff7f50", "Precipitação (mm)":"#1e90ff"},
                        template="plotly_white")
    st.plotly_chart(fig_horas, use_container_width=True)

    st.markdown("### 📅 Previsão 3 Dias")
    dias_df = {
        "Data": [datetime.fromisoformat(d["data"]).date() for d in dias[:3]],
        "Temp Max (°C)": [d["temp_max"] for d in dias[:3]],
        "Temp Min (°C)": [d["temp_min"] for d in dias[:3]],
        "Precipitação (mm)": [d["precip"] for d in dias[:3]],
    }
    fig_dias = px.bar(dias_df, x="Data", y=["Temp Max (°C)", "Temp Min (°C)", "Precipitação (mm)"],
                      barmode="group", text_auto=True,
                      template="plotly_white", color_discrete_sequence=["#ff7f50","#20b2aa","#1e90ff"])
    st.plotly_chart(fig_dias, use_container_width=True)


atualizar_clima(cidade_input)

if st.button("Atualizar Clima"):
    atualizar_clima(cidade_input)
