# CST1510 Coursework 2 - COVID-19 Data Portal & Dashboard

A Python and Streamlit web application that fetches global COVID-19 statistics from an external API, stores data and user credentials in SQLite, secures logins with `bcrypt`, and provides a protected dashboard with Create, Read, Update, and Delete (CRUD) controls.

## Project Structure
- `main.py` - Landing page with Login and User Registration
- `pages/1_Data.py` - Protected COVID-19 dashboard and CRUD controls
- `fetch_data.py` - Fetches and cleans COVID-19 API data into `DATA/raw.csv`
- `load_data.py` - Populates `DATA/app.db` from `DATA/raw.csv`
- `app_model/` - Modular database package (`db.py`, `schema.py`, `users.py`, `records.py`, `manager.py`)
- `test_app.py` - 10 automated unit tests for authentication, CRUD, and SQL validation
- `requirements.txt` - Python dependencies

## Installation & Setup
1. Clone the repository and open the project folder.
2. Create and activate a virtual environment: `python -m venv .venv` then `.venv\Scripts\Activate.ps1`
3. Install dependencies: `pip install -r requirements.txt`

## Running the App & Tests
1. Fetch data and build the database: `python fetch_data.py` then `python load_data.py`
2. Start the Streamlit app: `streamlit run main.py`
3. Run the automated test suite: `python -m unittest -v test_app.py`

## Live Application
- **Streamlit Cloud URL:** https://cst1510cw2-bc3qfnfa6gpyk9pr37hnht.streamlit.app
