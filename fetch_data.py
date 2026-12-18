import requests
import pandas as pd
from pathlib import Path

DATA_PATH = Path(__file__).parent/"DATA"/"raw.csv"
DATA_PATH.parent.mkdir(parents=True, exist_ok=True)



URL = "https://disease.sh/v3/covid-19/countries"
PARAMS = {}
RECORDS_KEY = None

RENAME = {}
KEEP = ["country", "continent", "cases", "deaths", "population"]
MUST_HAVE = ["cases", "continent"]

def get_data(url, params):
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()
    

def make_table(data, records_key):
    if records_key:
        data = data[records_key]
    return pd.DataFrame(data)
    
def tidy_table(df):
    df = df[KEEP]
    df = df.rename(columns=RENAME)
    df = df.dropna(subset=MUST_HAVE)
    return df

def save_table(df, path):
    df.to_csv(path, index=False)
    print(f"Data saved to {path}")
    print(f"{len(df)} records saved.")

if __name__ == "__main__":
    data = get_data(URL, PARAMS)
    print(type(data))
    df = make_table(data, RECORDS_KEY)
    df = tidy_table(df)
    save_table(df, DATA_PATH)
    print(df.head())