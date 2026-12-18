# CST1510 CW2 - COVID-19 Dashboard

A Python app that loads COVID-19 data for countries, stores it in a SQLite
database, and shows it in a Streamlit dashboard behind a login page.

## Features
- Fetches country data from the disease.sh API and cleans it with pandas
- Register and login with bcrypt-hashed and salted passwords
- SQLite database with create, read, update and delete for country data
- Streamlit dashboard with metrics, a chart and a continent filter
- A protected page that logged-out users cannot open
- 18 automated tests

## Requirements
- Python 3.14 (change this to the version you use)
- The libraries in `requirements.txt`

## Installation
1. Clone the repository and open the folder:
   `git clone https://github.com/OnesineM/CST1510_CW2.git`
2. Create and activate a virtual environment:
   `python -m venv .venv`
   `.venv\Scripts\activate`
3. Install the libraries:
   `python -m pip install -r requirements.txt`

## Running the app
1. (Optional) Refresh the data from the API: `python fetch_data.py`
   A copy of the data is already included in `DATA/raw.csv`.
2. Start the dashboard: `python -m streamlit run app.py`
3. Open the address shown in the terminal (usually http://localhost:8501).
4. Register a new user (password of at least 8 characters), then log in.

The database (`DATA/app.db`) is created automatically the first time the app
runs, so there is nothing else to set up.

## Running the tests
`python -m pytest -v`

## Project structure
- `fetch_data.py` - downloads and cleans the data into `DATA/raw.csv`
- `load_data.py` - password hashing and checking with bcrypt
- `database.py` - SQLite connection and the users table
- `country_data.py` - the countries table and create/read/update/delete functions
- `models.py` - the `CountryData` class
- `app.py` - the Streamlit app (login page and dashboard)
- `tests/test_app.py` - automated tests
- `DATA/` - the CSV data file (the database is created here when the app runs)

## Author
Your name, student ID, CST1510
