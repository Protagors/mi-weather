"""
Laika ziņu aplikācija ar Streamlit.

Dati: Open-Meteo (https://open-meteo.com) - bezmaksas, API atslēga nav vajadzīga.

Palaišana:
    pip install streamlit requests pandas
    streamlit run weather_streamlit.py
"""

import pandas as pd
import requests
import streamlit as st

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# WMO laika apstākļu kodi -> (apraksts, ikona)
WEATHER_CODES = {
    0: ("Skaidrs", "☀️"),
    1: ("Pārsvarā skaidrs", "🌤️"),
    2: ("Daļēji mākoņains", "⛅"),
    3: ("Apmācies", "☁️"),
    45: ("Migla", "🌫️"),
    48: ("Sarmas migla", "🌫️"),
    51: ("Viegla smidzināšana", "🌦️"),
    53: ("Smidzināšana", "🌦️"),
    55: ("Stipra smidzināšana", "🌧️"),
    56: ("Salstoša smidzināšana", "🌧️"),
    57: ("Stipra salstoša smidzināšana", "🌧️"),
    61: ("Neliels lietus", "🌦️"),
    63: ("Lietus", "🌧️"),
    65: ("Stiprs lietus", "🌧️"),
    66: ("Salstošs lietus", "🌧️"),
    67: ("Stiprs salstošs lietus", "🌧️"),
    71: ("Neliels sniegs", "🌨️"),
    73: ("Sniegs", "🌨️"),
    75: ("Stiprs sniegs", "❄️"),
    77: ("Sniega graudi", "🌨️"),
    80: ("Nelielas lietusgāzes", "🌦️"),
    81: ("Lietusgāzes", "🌧️"),
    82: ("Spēcīgas lietusgāzes", "⛈️"),
    85: ("Nelielas sniegputeņa gāzes", "🌨️"),
    86: ("Stipras sniegputeņa gāzes", "❄️"),
    95: ("Pērkona negaiss", "⛈️"),
    96: ("Negaiss ar krusu", "⛈️"),
    99: ("Spēcīgs negaiss ar krusu", "⛈️"),
}

WEEKDAYS_LV = ["Pirmdiena", "Otrdiena", "Trešdiena", "Ceturtdiena",
               "Piektdiena", "Sestdiena", "Svētdiena"]


def describe(code):
    return WEATHER_CODES.get(int(code), ("Nezināms", "❓"))


def wind_direction(degrees):
    dirs = ["Z", "ZA", "A", "DA", "D", "DR", "R", "ZR"]
    return dirs[round(degrees / 45) % 8]


@st.cache_data(ttl=3600, show_spinner=False)
def search_city(name):
    """Atrod pilsētas pēc nosaukuma, atgriež sarakstu ar koordinātām."""
    resp = requests.get(
        GEOCODING_URL,
        params={"name": name, "count": 10, "language": "lv", "format": "json"},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json().get("results", [])


@st.cache_data(ttl=600, show_spinner=False)
def get_forecast(lat, lon, days):
    """Iegūst pašreizējos laika apstākļus, stundu un dienu prognozi."""
    resp = requests.get(
        FORECAST_URL,
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,apparent_temperature,relative_humidity_2m,"
                       "precipitation,weather_code,wind_speed_10m,wind_direction_10m,"
                       "pressure_msl,cloud_cover,is_day",
            "hourly": "temperature_2m,precipitation_probability,precipitation",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,"
                     "precipitation_sum,precipitation_probability_max,"
                     "wind_speed_10m_max,sunrise,sunset",
            "timezone": "auto",
            "forecast_days": days,
            "wind_speed_unit": "ms",
        },
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


def city_label(c):
    parts = [c.get("name"), c.get("admin1"), c.get("country")]
    return ", ".join(p for p in parts if p)


# ---------------------------------------------------------------- UI
st.set_page_config(page_title="Laika ziņas", page_icon="🌦️", layout="wide")
st.title("🌦️ Laika ziņas")
st.caption("Ievadi pilsētas nosaukumu un uzzini laika apstākļus un prognozi.")

with st.sidebar:
    st.header("Iestatījumi")
    city_query = st.text_input("Pilsēta", value="Rīga")
    days = st.slider("Prognozes dienu skaits", min_value=1, max_value=14, value=7)
    st.markdown("---")
    st.caption("Dati: [Open-Meteo](https://open-meteo.com)")

if not city_query.strip():
    st.info("Ievadi pilsētas nosaukumu sānjoslā.")
    st.stop()

try:
    with st.spinner("Meklēju pilsētu..."):
        cities = search_city(city_query.strip())
except requests.RequestException as e:
    st.error(f"Neizdevās sazināties ar ģeokodēšanas servisu: {e}")
    st.stop()

if not cities:
    st.warning(f"Pilsēta “{city_query}” netika atrasta. Pamēģini citu nosaukumu.")
    st.stop()

# Ja atrastas vairākas pilsētas ar vienādu nosaukumu - ļauj izvēlēties
if len(cities) > 1:
    idx = st.selectbox(
        "Atrastas vairākas vietas - izvēlies vajadzīgo:",
        options=range(len(cities)),
        format_func=lambda i: city_label(cities[i]),
    )
    city = cities[idx]
else:
    city = cities[0]

try:
    with st.spinner("Ielādēju laika prognozi..."):
        data = get_forecast(city["latitude"], city["longitude"], days)
except requests.RequestException as e:
    st.error(f"Neizdevās iegūt laika prognozi: {e}")
    st.stop()

# ---------------------------------------------------------------- Pašreizējie apstākļi
cur = data["current"]
desc, icon = describe(cur["weather_code"])
if cur["weather_code"] in (0, 1) and not cur.get("is_day", 1):
    icon = "🌙"

st.subheader(f"📍 {city_label(city)}")
st.caption(
    f"Koordinātas: {city['latitude']:.2f}, {city['longitude']:.2f} · "
    f"Laika josla: {data.get('timezone', '')} · "
    f"Atjaunots: {cur['time'].replace('T', ' ')}"
)

left, right = st.columns([1, 3])
with left:
    st.markdown(
        f"<div style='font-size:80px;line-height:1'>{icon}</div>"
        f"<div style='font-size:20px'>{desc}</div>",
        unsafe_allow_html=True,
    )
with right:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Temperatūra", f"{cur['temperature_2m']:.1f} °C",
              f"jūtas kā {cur['apparent_temperature']:.1f} °C", delta_color="off")
    c2.metric("Mitrums", f"{cur['relative_humidity_2m']} %")
    c3.metric("Vējš", f"{cur['wind_speed_10m']:.1f} m/s",
              wind_direction(cur["wind_direction_10m"]), delta_color="off")
    c4.metric("Spiediens", f"{cur['pressure_msl']:.0f} hPa")
    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Nokrišņi", f"{cur['precipitation']:.1f} mm")
    c6.metric("Mākoņainība", f"{cur['cloud_cover']} %")
    daily = data["daily"]
    c7.metric("Saullēkts", daily["sunrise"][0][-5:])
    c8.metric("Saulriets", daily["sunset"][0][-5:])

st.markdown("---")

# ---------------------------------------------------------------- Dienu prognoze
st.subheader(f"📅 Prognoze {days} dienām")

daily_df = pd.DataFrame(daily)
daily_df["time"] = pd.to_datetime(daily_df["time"])

cols_per_row = 7
for start in range(0, len(daily_df), cols_per_row):
    row = daily_df.iloc[start:start + cols_per_row]
    cols = st.columns(cols_per_row)
    for col, (_, d) in zip(cols, row.iterrows()):
        d_desc, d_icon = describe(d["weather_code"])
        prob = d["precipitation_probability_max"]
        prob_txt = f"{prob:.0f}%" if pd.notna(prob) else "-"
        with col.container(border=True):
            st.markdown(f"**{WEEKDAYS_LV[d['time'].weekday()]}**  \n"
                        f"{d['time'].strftime('%d.%m.')}")
            st.markdown(f"<div style='font-size:36px'>{d_icon}</div>",
                        unsafe_allow_html=True)
            st.caption(d_desc)
            st.markdown(f"🔺 **{d['temperature_2m_max']:.0f}°**  "
                        f"🔻 {d['temperature_2m_min']:.0f}°")
            st.caption(f"💧 {d['precipitation_sum']:.1f} mm ({prob_txt})  \n"
                       f"💨 {d['wind_speed_10m_max']:.0f} m/s")

# ---------------------------------------------------------------- Grafiki
st.markdown("---")
tab1, tab2, tab3 = st.tabs(["🌡️ Temperatūra pa stundām",
                            "🌧️ Nokrišņi pa dienām",
                            "📋 Tabula"])

hourly_df = pd.DataFrame(data["hourly"])
hourly_df["time"] = pd.to_datetime(hourly_df["time"])
hourly_df = hourly_df.set_index("time")

with tab1:
    st.line_chart(hourly_df[["temperature_2m"]].rename(
        columns={"temperature_2m": "Temperatūra (°C)"}))
    st.area_chart(hourly_df[["precipitation_probability"]].rename(
        columns={"precipitation_probability": "Nokrišņu varbūtība (%)"}))

with tab2:
    st.bar_chart(daily_df.set_index("time")[["precipitation_sum"]].rename(
        columns={"precipitation_sum": "Nokrišņi (mm)"}))

with tab3:
    table = pd.DataFrame({
        "Datums": daily_df["time"].dt.strftime("%d.%m.%Y"),
        "Diena": daily_df["time"].dt.day_of_week.map(lambda i: WEEKDAYS_LV[i]),
        "Laiks": daily_df["weather_code"].map(lambda c: " ".join(describe(c)[::-1])),
        "Max °C": daily_df["temperature_2m_max"],
        "Min °C": daily_df["temperature_2m_min"],
        "Nokrišņi mm": daily_df["precipitation_sum"],
        "Vējš m/s": daily_df["wind_speed_10m_max"],
        "Saullēkts": daily_df["sunrise"].str[-5:],
        "Saulriets": daily_df["sunset"].str[-5:],
    })
    st.dataframe(table, hide_index=True, width="stretch")
