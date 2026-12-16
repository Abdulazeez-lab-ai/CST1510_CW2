import streamlit as st

from app_model.manager import DatabaseManager

st.set_page_config(page_title="COVID-19 Dashboard", page_icon="📊", layout="wide")

# Block access if the user has not logged in yet
if not st.session_state.get("logged_in", False):
    st.warning("Please log in on the main page to view the data.")
    st.stop()

st.title("📊 COVID-19 Global Dashboard")

db = DatabaseManager()

try:
    df = db.get_records()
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

    # Collapsible data table (shows row id for Update/Delete)
    with st.expander("View Data Table", expanded=True):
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

    # CRUD controls for live demo (Create, Update, Delete)
    st.divider()
    st.subheader("Manage Country Records")
    tab_add, tab_update, tab_delete = st.tabs(["Add Record", "Update Record", "Delete Record"])

    with tab_add:
        with st.form("add_record_form"):
            col_a, col_b = st.columns(2)
            country = col_a.text_input("Country")
            continent = col_b.selectbox("Continent", ["Africa", "Asia", "Europe", "North America", "Oceania", "South America"])
            cases = col_a.number_input("Cases", min_value=0, step=1)
            deaths = col_b.number_input("Deaths", min_value=0, step=1)
            recovered = col_a.number_input("Recovered", min_value=0, step=1)
            active = col_b.number_input("Active", min_value=0, step=1)
            population = st.number_input("Population", min_value=0, step=1000)
            submitted_add = st.form_submit_button("Add Country")

        if submitted_add:
            if not country.strip():
                st.error("Country name is required.")
            else:
                db.add({
                    "country": country.strip(),
                    "continent": continent,
                    "cases": int(cases),
                    "deaths": int(deaths),
                    "recovered": int(recovered),
                    "active": int(active),
                    "population": int(population),
                })
                st.success(f"Added {country.strip()}.")
                st.rerun()

    with tab_update:
        with st.form("update_record_form"):
            upd_id = st.number_input("Record ID to update", min_value=1, step=1)
            upd_col = st.selectbox("Column to update", ["cases", "deaths", "recovered", "active", "population"])
            upd_val = st.number_input("New value", min_value=0, step=1)
            submitted_upd = st.form_submit_button("Update Record")

        if submitted_upd:
            db.update(int(upd_id), upd_col, int(upd_val))
            st.success(f"Updated record ID {int(upd_id)}.")
            st.rerun()

    with tab_delete:
        with st.form("delete_record_form"):
            del_id = st.number_input("Record ID to delete", min_value=1, step=1)
            submitted_del = st.form_submit_button("Delete Record")

        if submitted_del:
            db.delete(int(del_id))
            st.success(f"Deleted record ID {int(del_id)}.")
            st.rerun()
finally:
    db.close()
