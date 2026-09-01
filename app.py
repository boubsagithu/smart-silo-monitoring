# ==============================================================
# 🌾 SMART SILO MONITORING PLATFORM
# Version Streamlit Community Cloud
# ==============================================================

from pathlib import Path
from datetime import datetime

import random
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import requests
from streamlit_autorefresh import st_autorefresh


# ==============================================================
# CONFIGURATION
# ==============================================================

st.set_page_config(
    page_title="Smart Silo Monitoring",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Chemin de l'image dans le dépôt GitHub
BASE_DIR = Path(__file__).resolve().parent
IMAGE_PATH = BASE_DIR / "silo.png"

# Actualisation automatique toutes les 2 secondes
st_autorefresh(
    interval=5000,
    key="smart_silo_refresh"
)


# ==============================================================
# STYLE
# ==============================================================

st.html("""
<style>

.stApp {
    background-color: #f5f7f8;
}

.block-container {
    max-width: 1450px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}


/* HEADER */

.smart-header {
    background: white;
    padding: 25px 30px;
    border-radius: 18px;
    border: 1px solid #e3e8e5;
    box-shadow: 0px 4px 16px rgba(0,0,0,0.045);
    margin-bottom: 25px;
}

.smart-title {
    font-size: 31px;
    font-weight: 750;
    color: #25372e;
}

.smart-subtitle {
    color: #6b7770;
    font-size: 14px;
    margin-top: 7px;
}

.online-badge {
    display: inline-block;
    background: #e7f6ed;
    color: #16834a;
    padding: 7px 14px;
    border-radius: 25px;
    font-size: 12px;
    font-weight: 750;
    margin-top: 13px;
}


/* SECTIONS */

.section-title {
    font-size: 21px;
    font-weight: 750;
    color: #293a32;
    margin-top: 10px;
    margin-bottom: 14px;
}


/* CARTES */

.metric-card {
    background: white;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #e1e7e4;
    min-height: 165px;
    box-shadow: 0px 4px 14px rgba(0,0,0,0.04);
}

.metric-name {
    font-size: 14px;
    color: #6e7a73;
    margin-bottom: 16px;
}

.metric-value {
    font-size: 38px;
    line-height: 1;
    font-weight: 750;
    color: #26382f;
}

.metric-unit {
    font-size: 14px;
    font-weight: 400;
    color: #7b8780;
    margin-left: 4px;
}

.status-normal {
    color: #148347;
    font-size: 11px;
    font-weight: 750;
    margin-top: 18px;
}

.status-warning {
    color: #c28100;
    font-size: 11px;
    font-weight: 750;
    margin-top: 18px;
}

.status-danger {
    color: #cf3c45;
    font-size: 11px;
    font-weight: 750;
    margin-top: 18px;
}


/* ALERTES */

.alert-normal {
    background: #edf8f2;
    color: #257249;
    padding: 21px;
    border-radius: 12px;
    border-left: 4px solid #2ca568;
    min-height: 110px;
}

.alert-warning {
    background: #fff5eb;
    color: #875125;
    padding: 21px;
    border-radius: 12px;
    border-left: 4px solid #df8b46;
}

.alert-title {
    font-size: 15px;
    font-weight: 750;
    margin-bottom: 8px;
}

.last-update {
    color: #7a867f;
    font-size: 12px;
    text-align: right;
    margin-top: 10px;
}

.sensor-note {
    font-size: 12px;
    color: #7a867f;
    margin-top: 5px;
}

</style>
""")


# ==============================================================
# HISTORIQUE
# ==============================================================

MAX_POINTS = 30

if "history" not in st.session_state:
    st.session_state.history = pd.DataFrame(
        columns=[
            "Time",
            "Noise activity",
            "CO₂ (ppm)",
            "Stock level (%)"
        ]
    )


# ==============================================================
# LECTURE DES CAPTEURS
# ==============================================================

def read_sensors():
    try:
        channel_id = st.secrets["3475786"]
        read_api_key = st.secrets["ACFVJZHFKEU9AW5S"]

        url = f"https://api.thingspeak.com/channels/{channel_id}/feeds/last.json"

        response = requests.get(
            url,
            params={"api_key": read_api_key},
            timeout=10
        )

        response.raise_for_status()
        data = response.json()

        # ThingSpeak
        # Field 1 = CO2 concentration
        # Field 2 = Noise activity
        co2 = float(data["field1"]) if data.get("field1") else 0
        noise = float(data["field2"]) if data.get("field2") else 0

        # Niveau de remplissage encore simulé
        stock = random.randint(60, 90)

        return noise, co2, stock

    except Exception:
        st.warning("ThingSpeak data temporarily unavailable.")
        return 0, 0, random.randint(60, 90)


noise, co2, stock = read_sensors()
current_time = datetime.now().strftime("%H:%M:%S")


noise, co2, stock = read_sensors()
current_time = datetime.now().strftime("%H:%M:%S")


# ==============================================================
# HISTORIQUE DES MESURES
# ==============================================================

new_row = pd.DataFrame({
    "Time": [current_time],
    "Noise activity": [noise],
    "CO₂ (ppm)": [co2],
    "Stock level (%)": [stock]
})

st.session_state.history = pd.concat(
    [st.session_state.history, new_row],
    ignore_index=True
)

st.session_state.history = (
    st.session_state.history
    .tail(MAX_POINTS)
    .reset_index(drop=True)
)

data = st.session_state.history


# ==============================================================
# STATUT DU BRUIT
# Seuils provisoires de démonstration
# ==============================================================

if noise < 45:
    noise_status = "● NORMAL"
    noise_class = "status-normal"

elif noise < 55:
    noise_status = "● WARNING"
    noise_class = "status-warning"

else:
    noise_status = "● ALERT"
    noise_class = "status-danger"


# ==============================================================
# STATUT DU CO2
# Seuils provisoires de démonstration
# ==============================================================

if co2 < 1000:
    co2_status = "● NORMAL"
    co2_class = "status-normal"

elif co2 < 1300:
    co2_status = "● WARNING"
    co2_class = "status-warning"

else:
    co2_status = "● ALERT"
    co2_class = "status-danger"


# ==============================================================
# STATUT DU STOCK
# ==============================================================

if stock > 30:
    stock_status = "● NORMAL"
    stock_class = "status-normal"

elif stock > 15:
    stock_status = "● LOW"
    stock_class = "status-warning"

else:
    stock_status = "● CRITICAL"
    stock_class = "status-danger"


# ==============================================================
# HEADER
# ==============================================================

st.html("""
<div class="smart-header">

    <div class="smart-title">
        🌾 Smart Silo Monitoring Platform
    </div>

    <div class="smart-subtitle">
        IoT-based seed/grain storage monitoring and
        real-time sensor visualization
    </div>

    <div class="online-badge">
        ● SILO 01 — ONLINE
    </div>

</div>
""")


# ==============================================================
# IMAGE DU SILO + MESURES
# ==============================================================

left, right = st.columns(
    [1.35, 2.65],
    gap="large"
)


# IMAGE DU SILO

with left:

    if IMAGE_PATH.exists():

        st.image(
            str(IMAGE_PATH),
            caption="Silo 01 — Sensor configuration",
            use_container_width=True
        )

    else:

        st.error(
            "silo.png was not found in the application repository."
        )


# ==============================================================
# MESURES ACTUELLES
# ==============================================================

with right:

    st.html(
        '<div class="section-title">Current measurements</div>'
    )

    c1, c2, c3 = st.columns(
        3,
        gap="medium"
    )


    # BRUIT

    with c1:

        st.html(
            f"""
<div class="metric-card">

    <div class="metric-name">
        🔊 Noise activity
    </div>

    <div class="metric-value">
        {noise}
    </div>

    <div class="{noise_class}">
        {noise_status}
    </div>

</div>
"""
        )


    # CO2

    with c2:

        st.html(
            f"""
<div class="metric-card">

    <div class="metric-name">
        🌫️ CO₂ concentration
    </div>

    <div class="metric-value">
        {co2}
        <span class="metric-unit">ppm</span>
    </div>

    <div class="{co2_class}">
        {co2_status}
    </div>

</div>
"""
        )


    # STOCK

    with c3:

        st.html(
            f"""
<div class="metric-card">

    <div class="metric-name">
        📦 Stock level
    </div>

    <div class="metric-value">
        {stock}
        <span class="metric-unit">%</span>
    </div>

    <div class="{stock_class}">
        {stock_status}
    </div>

</div>
"""
        )


    st.html(
        f"""
<div class="last-update">
    Last update:
    <strong>{current_time}</strong>
</div>
"""
    )


    st.html(
        """
<div class="sensor-note">
    Noise activity is currently displayed as a relative sensor
    value, not as a calibrated sound-pressure level in dB.
</div>
"""
    )


# ==============================================================
# GRAPHIQUES TEMPS REEL
# ==============================================================

st.html(
    '<div class="section-title">'
    'Real-time sensor monitoring'
    '</div>'
)

graph1, graph2 = st.columns(
    2,
    gap="large"
)


# ==============================================================
# GRAPHIQUE DU BRUIT
# ==============================================================

fig_noise = go.Figure()

fig_noise.add_trace(
    go.Scatter(
        x=data["Time"],
        y=data["Noise activity"],
        mode="lines+markers",
        name="Noise activity",
        line=dict(width=2.5),
        marker=dict(size=6)
    )
)

fig_noise.update_layout(
    title="Noise activity over time",

    xaxis=dict(
        title="Time",
        nticks=6
    ),

    yaxis=dict(
        title="Acoustic activity"
    ),

    height=360,

    margin=dict(
        l=55,
        r=20,
        t=60,
        b=50
    ),

    template="plotly_white",
    showlegend=False
)

with graph1:

    st.plotly_chart(
        fig_noise,
        use_container_width=True
    )


# ==============================================================
# GRAPHIQUE CO2
# ==============================================================

fig_co2 = go.Figure()

fig_co2.add_trace(
    go.Scatter(
        x=data["Time"],
        y=data["CO₂ (ppm)"],
        mode="lines+markers",
        name="CO₂",
        line=dict(width=2.5),
        marker=dict(size=6)
    )
)

fig_co2.update_layout(
    title="CO₂ concentration over time",

    xaxis=dict(
        title="Time",
        nticks=6
    ),

    yaxis=dict(
        title="CO₂ (ppm)"
    ),

    height=360,

    margin=dict(
        l=55,
        r=20,
        t=60,
        b=50
    ),

    template="plotly_white",
    showlegend=False
)

with graph2:

    st.plotly_chart(
        fig_co2,
        use_container_width=True
    )


# ==============================================================
# STOCK + ALERTES
# ==============================================================

stock_col, alert_col = st.columns(
    2,
    gap="large"
)


# ==============================================================
# JAUGE DU STOCK
# ==============================================================

with stock_col:

    st.html(
        '<div class="section-title">Storage level</div>'
    )

    fig_stock = go.Figure(
        go.Indicator(
            mode="gauge+number",

            value=stock,

            number={
                "suffix": " %"
            },

            title={
                "text": "Silo filling level"
            },

            gauge={
                "axis": {
                    "range": [0, 100]
                },

                "bar": {
                    "thickness": 0.35
                }
            }
        )
    )

    fig_stock.update_layout(
        height=310,

        margin=dict(
            l=30,
            r=30,
            t=60,
            b=20
        )
    )

    st.plotly_chart(
        fig_stock,
        use_container_width=True
    )


# ==============================================================
# ALERTES
# ==============================================================

with alert_col:

    st.html(
        '<div class="section-title">System alerts</div>'
    )

    alerts = []


    # Bruit

    if noise >= 55:

        alerts.append(
            "🔴 High acoustic activity detected inside the silo."
        )

    elif noise >= 45:

        alerts.append(
            "🟠 Increased acoustic activity detected."
        )


    # CO2

    if co2 >= 1300:

        alerts.append(
            "🔴 High CO₂ concentration detected."
        )

    elif co2 >= 1000:

        alerts.append(
            "🟠 CO₂ concentration requires attention."
        )


    # Stock

    if stock <= 15:

        alerts.append(
            "🔴 Silo stock level is critically low."
        )

    elif stock <= 30:

        alerts.append(
            "🟠 Low silo stock level."
        )


    # Affichage

    if not alerts:

        st.html(
            """
<div class="alert-normal">

    <div class="alert-title">
        ✓ Normal operation
    </div>

    All monitored parameters are currently within
    the demonstration operating range.

</div>
"""
        )

    else:

        alerts_html = "<br><br>".join(alerts)

        st.html(
            f"""
<div class="alert-warning">

    <div class="alert-title">
        ⚠ Monitoring alert
    </div>

    {alerts_html}

</div>
"""
        )


# ==============================================================
# HISTORIQUE
# ==============================================================

st.html(
    '<div class="section-title">'
    'Recent measurements'
    '</div>'
)

st.dataframe(
    data.iloc[::-1],
    use_container_width=True,
    hide_index=True
)
