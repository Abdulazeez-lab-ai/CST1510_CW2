import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.users import login_user, register_user

st.set_page_config(page_title="User Auth", page_icon="🔐", layout="centered")

# Connect to DATA/app.db and ensure the users table exists
conn = connect_database()
create_user_table(conn)

# Track login state across page reruns
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
if "username" not in st.session_state:
    st.session_state["username"] = ""

st.title("Coursework 2 — User Portal")

if st.session_state["logged_in"]:
    st.success(f"Logged in as **{st.session_state['username']}**. Click **Data** in the left sidebar to open the dashboard.")
    if st.button("Log out"):
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.rerun()
else:
    tab1, tab2 = st.tabs(["Login", "User Registration"])

    with tab1:
        with st.form("login_form"):
            login_user_input = st.text_input("Username")
            login_pass_input = st.text_input("Password", type="password")
            login_submitted = st.form_submit_button("Log in")

        if login_submitted:
            ok, message = login_user(conn, login_user_input, login_pass_input)
            if ok:
                st.session_state["logged_in"] = True
                st.session_state["username"] = login_user_input.strip()
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    with tab2:
        with st.form("register_form"):
            reg_user_input = st.text_input("Choose a username")
            reg_pass_input = st.text_input("Choose a password (min 8 chars)", type="password")
            reg_submitted = st.form_submit_button("Register")

        if reg_submitted:
            ok, message = register_user(conn, reg_user_input, reg_pass_input)
            if ok:
                st.success(message)
            else:
                st.error(message)

conn.close()