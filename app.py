import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="AirVision - Live AQI Checker",
    page_icon="🌍",
    layout="wide"
)

# --------------------------------
# CUSTOM DESIGN
# --------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #101827;
    color: white;
}

.main-title {
    font-size: 38px;
    font-weight: bold;
    color: #38BDF8;
}

.subtitle {
    color: #CBD5E1;
    font-size: 17px;
}

div[data-testid="stMetric"] {
    background-color: #1E293B;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #334155;
}

div[data-testid="stMetricValue"] {
    color: #38BDF8;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------
# HEADER
# --------------------------------

st.markdown(
    '<p class="main-title">🌍 AirVision</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Smart Live Air Quality Monitoring System</p>',
    unsafe_allow_html=True
)

st.write(
    "Search any city to explore its air quality, "
    "pollution levels and hourly AQI forecast."
)

st.divider()

# --------------------------------
# AQI CLASSIFICATION
# --------------------------------

def classify_aqi(aqi):

    if aqi <= 50:
        return "Good"
    elif aqi <= 100:
        return "Moderate"
    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups"
    elif aqi <= 200:
        return "Unhealthy"
    elif aqi <= 300:
        return "Very Unhealthy"
    else:
        return "Hazardous"


# --------------------------------
# CITY SEARCH
# --------------------------------

st.subheader("🔎 Search Your City")

with st.form("city_search"):

    city = st.text_input(
        "Enter City Name",
        placeholder="Example: Bengaluru"
    )

    country = st.text_input(
        "Country (Optional)",
        placeholder="Example: India"
    )

    search = st.form_submit_button(
        "🌍 Check Air Quality",
        use_container_width=True
    )


# --------------------------------
# FETCH DATA
# --------------------------------

if search:

    if not city.strip():

        st.warning("Please enter a city name.")

    else:

        search_name = city.strip()

        if country.strip():
            search_name += ", " + country.strip()

        try:

            # CITY COORDINATES

            with st.spinner("Finding your city..."):

                geo_url = (
                    "https://geocoding-api.open-meteo.com/v1/search"
                )

                geo_response = requests.get(
                    geo_url,
                    params={
                        "name": search_name,
                        "count": 1,
                        "language": "en",
                        "format": "json"
                    },
                    timeout=20
                )

                geo_response.raise_for_status()

                geo_data = geo_response.json()

            results = geo_data.get("results", [])

            if not results:

                st.error(
                    "City not found. Check the spelling "
                    "or enter the country name."
                )

            else:

                location = results[0]

                latitude = location["latitude"]
                longitude = location["longitude"]

                city_name = location["name"]
                country_name = location.get(
                    "country", "Unknown"
                )

                st.success(
                    f"Location found: {city_name}, {country_name}"
                )

                # --------------------------------
                # FETCH AIR QUALITY
                # --------------------------------

                with st.spinner(
                    "Fetching air quality information..."
                ):

                    air_url = (
                        "https://air-quality-api.open-meteo.com/v1/air-quality"
                    )

                    air_response = requests.get(
                        air_url,
                        params={
                            "latitude": latitude,
                            "longitude": longitude,
                            "current": (
                                "us_aqi,pm2_5,pm10,"
                                "carbon_monoxide,"
                                "nitrogen_dioxide,"
                                "sulphur_dioxide,ozone"
                            ),
                            "hourly": (
                                "us_aqi,pm2_5,pm10,"
                                "carbon_monoxide,"
                                "nitrogen_dioxide,"
                                "sulphur_dioxide,ozone"
                            ),
                            "forecast_hours": 24,
                            "timezone": "auto"
                        },
                        timeout=30
                    )

                    air_response.raise_for_status()

                    air_data = air_response.json()

                current = air_data.get("current", {})

                if current.get("us_aqi") is None:

                    st.error(
                        "Air quality information is unavailable."
                    )

                else:

                    # --------------------------------
                    # CURRENT AQI
                    # --------------------------------

                    aqi = int(current["us_aqi"])

                    category = classify_aqi(aqi)

                    st.divider()

                    st.header(
                        f"🌍 Air Quality in {city_name}"
                    )

                    st.caption(
                        f"Country: {country_name} | "
                        f"Updated: {current.get('time', 'Unavailable')}"
                    )

                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.metric(
                            "Current AQI",
                            aqi
                        )

                    with col2:
                        st.metric(
                            "Air Quality",
                            category
                        )

                    with col3:
                        st.metric(
                            "Location",
                            city_name
                        )

                    if aqi <= 50:
                        st.success("🟢 Air quality is Good.")

                    elif aqi <= 100:
                        st.info("🟡 Air quality is Moderate.")

                    elif aqi <= 150:
                        st.warning(
                            "🟠 Unhealthy for Sensitive Groups."
                        )

                    else:
                        st.error(
                            "🔴 Air pollution levels are elevated. "
                            "Follow local health guidance."
                        )

                    # --------------------------------
                    # POLLUTANT INFORMATION
                    # --------------------------------

                    st.divider()

                    st.subheader("💨 Pollutant Levels")

                    pollutants = [
                        ("PM2.5", "pm2_5"),
                        ("PM10", "pm10"),
                        ("Carbon Monoxide", "carbon_monoxide"),
                        ("Nitrogen Dioxide", "nitrogen_dioxide"),
                        ("Sulphur Dioxide", "sulphur_dioxide"),
                        ("Ozone", "ozone")
                    ]

                    columns = st.columns(3)

                    for index, (label, key) in enumerate(pollutants):

                        value = current.get(key)

                        with columns[index % 3]:

                            if value is not None:

                                st.metric(
                                    label,
                                    f"{value:.2f} µg/m³"
                                )

                            else:

                                st.metric(
                                    label,
                                    "Unavailable"
                                )

                    # --------------------------------
                    # HOURLY AQI TREND GRAPH
                    # --------------------------------

                    st.divider()

                    st.subheader(
                        "📈 Air Quality Trend Analysis"
                    )

                    st.write(
                        "Explore the expected changes in air "
                        "quality over the next 24 hours."
                    )

                    hourly = air_data.get("hourly", {})

                    if (
                        hourly.get("time")
                        and hourly.get("us_aqi")
                    ):

                        chart_data = pd.DataFrame({
                            "Time": hourly["time"],
                            "AQI": hourly["us_aqi"]
                        })

                        chart_data["Time"] = pd.to_datetime(
                            chart_data["Time"]
                        )

                        chart_data["AQI"] = pd.to_numeric(
                            chart_data["AQI"],
                            errors="coerce"
                        )

                        chart_data = chart_data.dropna()

                        if not chart_data.empty:

                            avg_aqi = round(
                                chart_data["AQI"].mean(), 1
                            )

                            max_aqi = int(
                                chart_data["AQI"].max()
                            )

                            min_aqi = int(
                                chart_data["AQI"].min()
                            )

                            c1, c2, c3 = st.columns(3)

                            c1.metric(
                                "Average AQI",
                                avg_aqi
                            )

                            c2.metric(
                                "Highest AQI",
                                max_aqi
                            )

                            c3.metric(
                                "Lowest AQI",
                                min_aqi
                            )

                            fig = px.line(
                                chart_data,
                                x="Time",
                                y="AQI",
                                markers=True,
                                template="plotly_dark",
                                title="Next 24 Hours AQI Forecast"
                            )

                            fig.update_traces(
                                line=dict(
                                    color="#38BDF8",
                                    width=3
                                ),
                                marker=dict(size=7),
                                fill="tozeroy",
                                fillcolor="rgba(56,189,248,0.12)",
                                hovertemplate=(
                                    "Time: %{x}<br>"
                                    "AQI: %{y}<extra></extra>"
                                )
                            )

                            fig.add_hline(
                                y=aqi,
                                line_dash="dash",
                                line_color="orange",
                                annotation_text=f"Current AQI: {aqi}"
                            )

                            fig.update_layout(
                                xaxis_title="Time",
                                yaxis_title="US AQI",
                                hovermode="x unified",
                                height=450
                            )

                            st.plotly_chart(
                                fig,
                                use_container_width=True
                            )

                    else:

                        st.info(
                            "Hourly AQI forecast unavailable."
                        )

                    # --------------------------------
                    # PM2.5 AND PM10 GRAPH
                    # --------------------------------

                    st.divider()

                    st.subheader(
                        "📊 PM2.5 and PM10 Forecast"
                    )

                    if (
                        hourly.get("time")
                        and hourly.get("pm2_5")
                        and hourly.get("pm10")
                    ):

                        pollution_data = pd.DataFrame({
                            "Time": hourly["time"],
                            "PM2.5": hourly["pm2_5"],
                            "PM10": hourly["pm10"]
                        })

                        pollution_data["Time"] = pd.to_datetime(
                            pollution_data["Time"]
                        )

                        pollution_data = pollution_data.dropna()

                        fig2 = px.line(
                            pollution_data,
                            x="Time",
                            y=["PM2.5", "PM10"],
                            markers=True,
                            template="plotly_dark",
                            title="Particulate Matter Forecast"
                        )

                        fig2.update_layout(
                            xaxis_title="Time",
                            yaxis_title="Concentration (µg/m³)",
                            height=400,
                            hovermode="x unified"
                        )

                        st.plotly_chart(
                            fig2,
                            use_container_width=True
                        )

                    # --------------------------------
                    # POLLUTANT COMPARISON BAR CHART
                    # --------------------------------

                    st.divider()

                    st.subheader(
                        "📊 Pollutant Comparison Analysis"
                    )

                    st.write(
                        "Compare the concentration of different "
                        "pollutants in the selected city."
                    )

                    pollutant_values = []

                    for label, key in pollutants:

                        value = current.get(key)

                        if value is not None:

                            pollutant_values.append({
                                "Pollutant": label,
                                "Concentration": value
                            })

                    if pollutant_values:

                        pollutant_df = pd.DataFrame(
                            pollutant_values
                        )

                        fig3 = px.bar(
                            pollutant_df,
                            x="Pollutant",
                            y="Concentration",
                            color="Pollutant",
                            text_auto=".2f",
                            template="plotly_dark",
                            title="Current Pollutant Concentrations"
                        )

                        fig3.update_layout(
                            xaxis_title="Pollutants",
                            yaxis_title="Concentration (µg/m³)",
                            showlegend=False,
                            height=420
                        )

                        st.plotly_chart(
                            fig3,
                            use_container_width=True
                        )

                    else:

                        st.info(
                            "Pollutant comparison data unavailable."
                        )

                    # --------------------------------
                    # HEALTH RECOMMENDATIONS
                    # --------------------------------

                    st.divider()

                    st.subheader(
                        "💡 Health Recommendations"
                    )

                    if aqi <= 50:

                        st.success(
                            "Air quality is good. Normal outdoor "
                            "activities are generally suitable."
                        )

                    elif aqi <= 100:

                        st.info(
                            "Air quality is moderate. People who "
                            "are unusually sensitive to air pollution "
                            "should pay attention to symptoms."
                        )

                    elif aqi <= 150:

                        st.warning(
                            "Sensitive groups should consider "
                            "reducing prolonged or heavy outdoor activity."
                        )

                    elif aqi <= 200:

                        st.warning(
                            "Consider reducing prolonged outdoor "
                            "activity and following local health advice."
                        )

                    else:

                        st.error(
                            "Air quality is very poor. Follow local "
                            "health advisories and reduce outdoor exposure."
                        )

                    # --------------------------------
                    # DOWNLOAD REPORT
                    # --------------------------------

                    st.divider()

                    st.subheader("⬇️ Download AQI Report")

                    report = pd.DataFrame([{
                        "City": city_name,
                        "Country": country_name,
                        "Date": current.get("time"),
                        "US AQI": aqi,
                        "Category": category,
                        "PM2.5": current.get("pm2_5"),
                        "PM10": current.get("pm10"),
                        "Carbon Monoxide": current.get(
                            "carbon_monoxide"
                        ),
                        "Nitrogen Dioxide": current.get(
                            "nitrogen_dioxide"
                        ),
                        "Sulphur Dioxide": current.get(
                            "sulphur_dioxide"
                        ),
                        "Ozone": current.get("ozone")
                    }])

                    st.download_button(
                        "📥 Download AQI Report",
                        report.to_csv(index=False),
                        file_name="AQI_Report.csv",
                        mime="text/csv"
                    )

        except requests.exceptions.RequestException as e:

            st.error(
                f"Unable to connect to the air quality service: {e}"
            )

        except Exception as e:

            st.error(
                f"Something went wrong: {e}"
            )


# --------------------------------
# FOOTER
# --------------------------------

st.divider()

st.caption(
    "Air quality data: Open-Meteo / CAMS. "
    "Location data: Open-Meteo Geocoding. "
    "AQI uses the US EPA scale. "
    "Values are model-based estimates and may not represent "
    "measurements from a nearby monitoring station."
)

st.markdown(
    "[Open-Meteo Air Quality API]"
    "(https://open-meteo.com/en/docs/air-quality-api)"
)