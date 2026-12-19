import datetime
import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Prediksi Hujan Australia", page_icon="🌧️")

@st.cache_resource
def load_model():
    return joblib.load("model_hujan.joblib")

model = load_model()

LOCATIONS = ['Adelaide','Albany','Albury','AliceSprings','BadgerysCreek','Ballarat','Bendigo','Brisbane','Cairns',
 'Canberra','Cobar','CoffsHarbour','Dartmoor','Darwin','GoldCoast','Hobart','Katherine','Launceston','Melbourne',
 'MelbourneAirport','Mildura','Moree','MountGambier','MountGinini','Newcastle','Nhil','NorahHead','NorfolkIsland',
 'Nuriootpa','PearceRAAF','Penrith','Perth','PerthAirport','Portland','Richmond','Sale','SalmonGums','Sydney',
 'SydneyAirport','Townsville','Tuggeranong','Uluru','WaggaWagga','Walpole','Watsonia','Williamtown','Witchcliffe',
 'Wollongong','Woomera']
WIND = ['E','ENE','ESE','N','NE','NNE','NNW','NW','S','SE','SSE','SSW','SW','W','WNW','WSW']

def season(m):
    return ('Summer' if m in (12, 1, 2) else 'Autumn' if m in (3, 4, 5)
            else 'Winter' if m in (6, 7, 8) else 'Spring')

st.title("🌧️ Prediksi Hujan Esok Hari")
st.write("Masukkan data cuaca **hari ini**, lalu model akan memprediksi apakah **besok hujan**.")

with st.form("form_cuaca"):
    st.subheader("Lokasi dan tanggal")
    c1, c2 = st.columns(2)
    location = c1.selectbox("Lokasi", LOCATIONS, index=LOCATIONS.index("Sydney"))
    tanggal = c2.date_input("Tanggal", datetime.date.today())

    st.subheader("Suhu dan hujan")
    c1, c2, c3 = st.columns(3)
    min_temp = c1.number_input("Suhu minimum (°C)", -10.0, 40.0, 12.0)
    max_temp = c2.number_input("Suhu maksimum (°C)", -10.0, 50.0, 23.0)
    rainfall = c3.number_input("Curah hujan hari ini (mm)", 0.0, 400.0, 0.0)
    c1, c2, c3 = st.columns(3)
    temp9 = c1.number_input("Suhu jam 9 pagi (°C)", -10.0, 45.0, 17.0)
    temp3 = c2.number_input("Suhu jam 3 sore (°C)", -10.0, 50.0, 21.0)
    rain_today = c3.selectbox("Hujan hari ini?", ["No", "Yes"])

    st.subheader("Angin")
    c1, c2, c3 = st.columns(3)
    gust_dir = c1.selectbox("Arah angin kencang", WIND, index=WIND.index("W"))
    dir9 = c2.selectbox("Arah angin jam 9 pagi", WIND, index=WIND.index("N"))
    dir3 = c3.selectbox("Arah angin jam 3 sore", WIND, index=WIND.index("WSW"))
    c1, c2, c3 = st.columns(3)
    gust_speed = c1.number_input("Kecepatan angin kencang (km/jam)", 0.0, 140.0, 39.0)
    ws9 = c2.number_input("Kecepatan angin jam 9 pagi", 0.0, 130.0, 13.0)
    ws3 = c3.number_input("Kecepatan angin jam 3 sore", 0.0, 90.0, 19.0)

    st.subheader("Kelembapan dan tekanan udara")
    c1, c2 = st.columns(2)
    hum9 = c1.number_input("Kelembapan jam 9 pagi (%)", 0.0, 100.0, 70.0)
    hum3 = c2.number_input("Kelembapan jam 3 sore (%)", 0.0, 100.0, 52.0)
    c1, c2 = st.columns(2)
    pres9 = c1.number_input("Tekanan jam 9 pagi (hPa)", 970.0, 1050.0, 1017.0)
    pres3 = c2.number_input("Tekanan jam 3 sore (hPa)", 970.0, 1050.0, 1015.0)

    st.subheader("Data opsional")
    st.caption("Jika tidak punya datanya, centang 'tidak tersedia'. Model akan mengisinya secara otomatis.")
    opt = {}
    for key, label, lo, hi, default in [
        ("Evaporation", "Penguapan (mm)", 0.0, 150.0, 5.0),
        ("Sunshine", "Lama sinar matahari (jam)", 0.0, 15.0, 8.0),
        ("Cloud9am", "Awan jam 9 pagi (0-9 oktas)", 0.0, 9.0, 5.0),
        ("Cloud3pm", "Awan jam 3 sore (0-9 oktas)", 0.0, 9.0, 5.0),
    ]:
        c1, c2 = st.columns([3, 1])
        val = c1.number_input(label, lo, hi, default, key=key)
        na = c2.checkbox("tidak tersedia", value=True, key=key + "_na")
        opt[key] = None if na else val

    submit = st.form_submit_button("Prediksi")

if submit:
    row = {
        "Location": location, "MinTemp": min_temp, "MaxTemp": max_temp, "Rainfall": rainfall,
        "Evaporation": opt["Evaporation"], "Sunshine": opt["Sunshine"],
        "WindGustDir": gust_dir, "WindGustSpeed": gust_speed,
        "WindDir9am": dir9, "WindDir3pm": dir3, "WindSpeed9am": ws9, "WindSpeed3pm": ws3,
        "Humidity9am": hum9, "Humidity3pm": hum3, "Pressure9am": pres9, "Pressure3pm": pres3,
        "Cloud9am": opt["Cloud9am"], "Cloud3pm": opt["Cloud3pm"],
        "Temp9am": temp9, "Temp3pm": temp3, "RainToday": rain_today,
        "Month": tanggal.month, "Season": season(tanggal.month),
    }
    X_new = pd.DataFrame([row]).astype({k: float for k in
            ["Evaporation", "Sunshine", "Cloud9am", "Cloud3pm"]})
    proba = float(model.predict_proba(X_new)[0, 1])
    pred = int(model.predict(X_new)[0])

    st.divider()
    if pred == 1:
        st.error("☔ Prediksi: **BESOK HUJAN**")
    else:
        st.success("☀️ Prediksi: **BESOK TIDAK HUJAN**")
    st.metric("Peluang hujan besok", f"{proba*100:.1f}%")
    st.progress(proba)
    with st.expander("Lihat data yang dikirim ke model"):
        st.dataframe(X_new.T.astype(str).rename(columns={0: "nilai"}))