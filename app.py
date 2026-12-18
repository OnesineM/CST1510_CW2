import pandas as pd
import streamlit as st

from country_data import CSV_PATH, create_countries_table, load_countries_from_csv
from database import (
    create_tables,
    get_connection,
    login_user_db,
    register_user_db,
)
from models import CountryData

COLUMNS = ["country", "continent", "cases", "deaths", "population"]


def init_state():
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
        st.session_state.username = ""


def login_page(conn):
    st.title("COVID-19 Dashboard")
    tab_login, tab_register = st.tabs(["Login", "Register"])

    with tab_login:
        username = st.text_input("Username", key="login_user")
        password = st.text_input("Password", type="password", key="login_pass")
        if st.button("Log in"):
            if login_user_db(conn, username, password):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.rerun()
            else:
                st.error("Invalid username or password.")

    with tab_register:
        new_user = st.text_input("Choose a username", key="reg_user")
        new_pass = st.text_input("Choose a password", type="password", key="reg_pass")
        if st.button("Register"):
            if len(new_pass) < 8:
                st.error("Password must be at least 8 characters.")
            elif register_user_db(conn, new_user, new_pass):
                st.success("Account created. You can now log in.")
            else:
                st.error("That username is taken or invalid.")


def dashboard_page(conn):
    data = CountryData(conn)

    st.sidebar.write(f"Logged in as **{st.session_state.username}**")
    if st.sidebar.button("Log out"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()

    st.title("COVID-19 Dashboard")

    choice = st.sidebar.selectbox("Continent", ["All"] + data.continents())
    rows = data.all(None if choice == "All" else choice)
    df = pd.DataFrame(rows, columns=COLUMNS)

    if df.empty:
        st.warning("No data to show.")
        return

    col1, col2, col3 = st.columns(3)
    col1.metric("Countries", len(df))
    col2.metric("Total cases", f"{int(df['cases'].sum()):,}")
    col3.metric("Total deaths", f"{int(df['deaths'].sum()):,}")

    st.subheader("Top 10 countries by cases")
    st.bar_chart(df.head(10).set_index("country")["cases"])
    st.dataframe(df, use_container_width=True)

    with st.expander("Manage data"):
        st.write("**Update cases**")
        target = st.selectbox("Country", df["country"], key="update_country")
        new_cases = st.number_input("New case count", min_value=0, step=1, key="new_cases")
        if st.button("Update"):
            if data.update_cases(target, int(new_cases)):
                st.success(f"Updated {target}.")
                st.rerun()

        st.write("**Add a country**")
        name = st.text_input("Country name", key="add_name")
        continent = st.text_input("Continent", key="add_continent")
        cases = st.number_input("Cases", min_value=0, step=1, key="add_cases")
        if st.button("Add"):
            if name and continent and data.add(name, continent, int(cases)):
                st.success(f"Added {name}.")
                st.rerun()
            else:
                st.error("Could not add: check the details, or it already exists.")

        st.write("**Delete a country**")
        victim = st.selectbox("Country to delete", df["country"], key="delete_country")
        if st.button("Delete"):
            if data.delete(victim):
                st.success(f"Deleted {victim}.")
                st.rerun()


def main():
    conn = get_connection()
    try:
        create_tables(conn)
        create_countries_table(conn)
        if CountryData(conn).count() == 0 and CSV_PATH.exists():
            load_countries_from_csv(conn)

        init_state()
        if st.session_state.logged_in:
            dashboard_page(conn)
        else:
            login_page(conn)
    finally:
        conn.close()


main()
