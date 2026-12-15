import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records

st.set_page_config(page_title="COVID-19 Dashboard", page_icon="📊", layout="wide")

# Block access if the user has not logged in yet
if not st.session_state.get("logged_in", False):
    st.warning("Please log in on the main page to view the data.")
    st.stop()

st.title("📊 COVID-19 Global Dashboard")

# Load records from DATA/app.db
conn = connect_database()
df = get_all_records(conn)
conn.close()

# Remove rows with missing continent values
df = df.dropna(subset=["continent"])

# Sidebar filter
st.sidebar.header("Filter by Continent")
continents = sorted(df["continent"].unique())
selected_continents = st.sidebar.multiselect(
    "Select continent(s)",
    options=continents,
    default=continents,
)

filtered_df = df[df["continent"].isin(selected_continents)]

# Top KPI summary metrics
c1, c2, c3 = st.columns(3)
c1.metric("Total Countries", len(filtered_df))
c2.metric("Total Cases", f"{int(filtered_df['cases'].sum()):,}")
c3.metric("Total Deaths", f"{int(filtered_df['deaths'].sum()):,}")

# Collapsible data table
with st.expander("View Data Table"):
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

# Two-column bar charts
left, right = st.columns(2)

with left:
    st.subheader("Total Cases by Continent")
    cases_by_continent = filtered_df.groupby("continent")["cases"].sum().sort_values(ascending=False)
    st.bar_chart(cases_by_continent, x_label="Continent", y_label="Cases", color="#1f77b4")

with right:
    st.subheader("Total Deaths by Continent")
    deaths_by_continent = filtered_df.groupby("continent")["deaths"].sum().sort_values(ascending=False)
    st.bar_chart(deaths_by_continent, x_label="Continent", y_label="Deaths", color="#d62728")