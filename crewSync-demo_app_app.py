import streamlit as st
import pandas as pd
import numpy as np
from datetime import date, timedelta
import plotly.express as px
from sklearn.linear_model import LinearRegression
import requests

# ---- PAGE CONFIG ----
st.set_page_config(page_title="CrewSync Dashboard", page_icon="🕐", layout="wide")

st.title("🕐 CrewSync – Smart Manpower Tracker")
st.markdown("#### AI-powered manpower tracking, forecasting, and safety insights for construction sites")

# ---- GENERATE MOCK DATA ----
np.random.seed(42)
today = date.today()
zones = ['Zone A', 'Zone B', 'Zone C', 'Zone D']
crews = ['Concrete', 'Electrical', 'HVAC', 'Finishing']

data = []
for d in range(5):  # 5 days of history
    for z, c in zip(zones, crews):
        workers = np.random.randint(3, 10)
        hours = workers * np.random.uniform(7, 9)
        productivity = np.random.uniform(0.6, 0.95)
        data.append({
            "Date": today - timedelta(days=d),
            "Zone": z,
            "Crew": c,
            "Workers": workers,
            "HoursWorked": round(hours, 1),
            "Productivity": round(productivity, 2),
            "Latitude": 33.45 + np.random.uniform(0.0, 0.03),
            "Longitude": -112.07 + np.random.uniform(0.0, 0.03)
        })

df = pd.DataFrame(data)

# ---- CREW ACTIVITY SNAPSHOT ----
st.subheader("📋 Crew Activity Snapshot")
st.dataframe(df.head(12), width="stretch")

# ---- HEATMAP ----
st.subheader("🌡️ Efficiency Heatmap")
fig = px.density_mapbox(
    df,
    lat="Latitude",
    lon="Longitude",
    z="Workers",
    radius=40,
    center=dict(lat=33.46, lon=-112.08),
    zoom=12,
    mapbox_style="open-street-map",
    title="Worker Density per Zone"
)
st.plotly_chart(fig, use_container_width=True)

# ---- METRICS ----
col1, col2, col3 = st.columns(3)
col1.metric("Total Workers", int(df['Workers'].sum()))
col2.metric("Average Productivity", f"{df['Productivity'].mean()*100:.1f}%")
col3.metric("Active Zones", df['Zone'].nunique())

# ---- AI PREDICTION ----
st.divider()
st.subheader("🧠 AI Manpower Prediction")

X = df[['Workers']]
y = df['Productivity']
model = LinearRegression()
model.fit(X, y)

pred_workers = np.arange(3, 11).reshape(-1, 1)
predicted_productivity = model.predict(pred_workers)
pred_df = pd.DataFrame({
    "Workers": pred_workers.flatten(),
    "Predicted Productivity": np.round(predicted_productivity * 100, 2)
})
st.line_chart(pred_df.set_index("Workers"))

low_zone = df.loc[df['Productivity'].idxmin(), 'Zone']
low_prod = df['Productivity'].min() * 100
st.warning(f"⚠️ Zone {low_zone} shows lower productivity ({low_prod:.1f}%). Suggest crew reallocation.")

# ---- MVP ----
st.divider()
st.subheader("🏅 Crew MVP of the Day")

top_row = df.loc[df['Productivity'].idxmax()]
mvp_zone = top_row['Zone']
mvp_crew = top_row['Crew']
mvp_score = top_row['Productivity'] * 100
mvp_workers = top_row['Workers']
mvp_hours = top_row['HoursWorked']

st.success(f"🎖️ **{mvp_crew} Crew** in **{mvp_zone}** is today’s MVP with {mvp_score:.1f}% productivity!")

# MVP Breakdown
st.write("**🏗️ Why this crew is MVP:**")
st.markdown(f"""
- Highest productivity score across all zones (**{mvp_score:.1f}%**)
- Worked {mvp_hours} total hours with {mvp_workers} workers  
- Outperformed average site productivity by **{mvp_score - df['Productivity'].mean()*100:.1f}%**
""")

# ---- AI DAILY SUMMARY ----
st.divider()
st.subheader("📋 AI Daily Summary Report")

avg_prod = df['Productivity'].mean() * 100
best_zone = df.loc[df['Productivity'].idxmax(), 'Zone']
best_crew = df.loc[df['Productivity'].idxmax(), 'Crew']
best_score = df['Productivity'].max() * 100
low_zone = df.loc[df['Productivity'].idxmin(), 'Zone']
low_score = df['Productivity'].min() * 100
avg_workers = df['Workers'].mean()

summary = f"""
Today’s average productivity across all zones is **{avg_prod:.1f}%**.

🏅 The **{best_crew} Crew** in **{best_zone}** led with {best_score:.1f}% productivity.  
⚠️ However, **{low_zone}** underperformed at {low_score:.1f}%.

AI Suggestion: Shift 1–2 workers from high-performing zones to {low_zone} to balance workload.  
Average crew size today: **{avg_workers:.0f} workers per zone.**
"""
st.markdown(summary)

# ---- WORKER SCHEDULE UPLOAD ----
st.divider()
st.subheader("📅 Worker Schedule Upload & AI Allocation Suggestions")

uploaded_file = st.file_uploader("Upload Worker Schedule (.csv)", type="csv")
if uploaded_file is not None:
    sched_df = pd.read_csv(uploaded_file)
    st.dataframe(sched_df, use_container_width=True)

    zone_counts = sched_df['Zone'].value_counts()
    st.write("### 🧩 Current Worker Distribution by Zone:")
    st.bar_chart(zone_counts)

    zone_perf = df.groupby('Zone')['Productivity'].mean()
    combined = pd.DataFrame({'Workers': zone_counts, 'Productivity': zone_perf}).fillna(0)
    st.write("### ⚙️ Combined Worker vs Productivity Overview")
    st.dataframe(combined)

    under_zone = combined['Productivity'].idxmin()
    over_zone = combined['Productivity'].idxmax()
    st.warning(f"⚠️ AI Suggestion: Move 1–2 workers from {over_zone} to {under_zone} to improve balance.")
else:
    st.info("⬆️ Upload a schedule file to see AI allocation recommendations.")

# ---- LIVE WEATHER ----
st.divider()
st.subheader("🌤️ Site Weather & Safety Context")

city = st.text_input("Enter your project location (e.g., Phoenix,US):", "Phoenix,US")
condition, temp, humidity = None, None, None

if city:
    try:
        api_key = "36046071fbba3d9bd6b91710972f75c3"  # Replace with your OpenWeather API key
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city.replace(' ', '')}&appid={api_key}&units=metric"
        weather_data = requests.get(url).json()

        if weather_data.get("main"):
            temp = weather_data["main"]["temp"]
            humidity = weather_data["main"]["humidity"]
            condition = weather_data["weather"][0]["main"]

            st.write(f"**Current Temperature:** {temp}°C")
            st.write(f"**Humidity:** {humidity}%")
            st.write(f"**Condition:** {condition}")

            if temp > 35:
                st.error("🥵 High heat detected — reduce outdoor labor or adjust working hours.")
            elif "Rain" in condition:
                st.warning("🌧️ Rain may affect concrete or electrical work — plan accordingly.")
            elif temp < 5:
                st.warning("❄️ Low temperature — monitor materials and worker comfort.")
            else:
                st.success("✅ Weather conditions are favorable for normal site operations.")
        else:
            st.error(f"City not found or API issue: {weather_data.get('message', 'No data returned')}")
    except Exception as e:
        st.error(f"Weather API error: {e}")

# ---- WEATHER FORECAST ----
st.divider()
st.subheader("🌀 AI Site Forecast & Weather-Based Worker Adjustments")

forecast_file = st.file_uploader("Upload 3–5 Day Weather Forecast (.csv)", type="csv")
if forecast_file is not None:
    forecast_df = pd.read_csv(forecast_file)
    st.dataframe(forecast_df, use_container_width=True)

    today = pd.Timestamp.today().normalize()
    tomorrow = today + pd.Timedelta(days=1)

    next_day = forecast_df.loc[
        (pd.to_datetime(forecast_df["Date"]) == tomorrow) | 
        (forecast_df["Severity"].isin(["High", "Severe"]))
    ].head(1)

    if not next_day.empty:
        condition = next_day.iloc[0]["Condition"]
        rain_prob = next_day.iloc[0]["Precipitation"]
        wind = next_day.iloc[0]["WindSpeed"]
        temp = next_day.iloc[0]["Temperature"]
        severity = next_day.iloc[0]["Severity"]

        st.warning(f"🌦️ **Tomorrow's Forecast:** {condition} | {temp}°C | Wind: {wind} km/h | Rain Chance: {rain_prob}%")

        # AI Suggestions + Attire
        if "Cyclone" in condition or severity == "Severe":
            st.error("🌀 Cyclone warning detected — suspend all outdoor work and secure materials.")
            st.info("👷‍♂️ Recommended: Waterproof gear, safety helmets, avoid cranes or elevated work.")
        elif "Rain" in condition and rain_prob >= 80:
            st.warning("🌧️ Heavy rain expected tomorrow — high risk of delays.")
            st.info("👕 Recommended attire: Raincoat, non-slip boots, waterproof gloves.")
        elif temp > 35:
            st.warning("🔥 Hot conditions tomorrow — dehydration risk.")
            st.info("👕 Recommended attire: Breathable light clothing, hydration packs, sun hats.")
        elif temp < 5:
            st.warning("❄️ Cold weather approaching — worker comfort risk.")
            st.info("👕 Recommended attire: Thermal wear, insulated gloves, layered PPE.")
        else:
            st.success("✅ Mild conditions — standard PPE recommended.")

        st.markdown(f"""
        **AI Site Planner Summary:**
        - Forecast: {condition}, {temp}°C, {rain_prob}% chance of rain
        - Severity: {severity}
        - AI recommends adjusting shifts, reviewing safety plans, and ensuring proper attire for tomorrow.
        """)
    else:
        st.info("✅ No severe weather forecasted for the next few days.")

# ---- SAFETY INDEX + RISK BREAKDOWN ----
st.divider()
st.subheader("🦺 AI Safety Index & Risk Breakdown")

base_score = 80
temp_penalty = 0
weather_penalty = 0
crew_penalty = 0

if temp is not None:
    if temp > 35: temp_penalty = 15
    elif temp < 5: temp_penalty = 10
if condition:
    if "Rain" in condition: weather_penalty = 20
    elif "Cyclone" in condition: weather_penalty = 40

productivity_diff = df['Productivity'].max() - df['Productivity'].min()
crew_penalty = min(20, productivity_diff * 100 / 5)

safety_index = max(0, base_score - temp_penalty - weather_penalty - crew_penalty)
safety_status = "🟢 Stable" if safety_index >= 75 else ("🟠 Moderate Risk" if safety_index >= 50 else "🔴 High Risk")

col1, col2 = st.columns(2)
col1.metric("Safety Index", f"{safety_index:.1f}/100", safety_status)
col2.write(f"**Temp Penalty:** {temp_penalty} | **Weather Penalty:** {weather_penalty} | **Crew Penalty:** {crew_penalty:.1f}")

st.write("### 🔍 Risk Breakdown")
st.markdown(f"""
- 🌡️ **Temperature Risk:** {'High' if temp_penalty>0 else 'Low'} ({temp_penalty} points)
- 🌧️ **Weather Risk:** {'High' if weather_penalty>0 else 'Low'} ({weather_penalty} points)
- 👷‍♂️ **Crew Imbalance Risk:** {'Noticeable' if crew_penalty>5 else 'Minimal'} ({crew_penalty:.1f} points)
- 🧮 **Overall Stability:** {safety_status}
""")

if safety_index >= 80:
    st.success("✅ Excellent stability. Maintain current operations.")
elif safety_index >= 60:
    st.warning("⚠️ Moderate risk detected. Adjust crew based on forecast.")
else:
    st.error("🚨 High site risk! Suspend high-risk operations and reassess readiness.")
