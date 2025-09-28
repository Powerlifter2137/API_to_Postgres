import pandas as pd
import requests
import configparser
import psycopg2


# with open("raw_files/raw_data.json", "w") as f:
#     f.write(raw_data.text)

def load_data(filepath: str) -> pd.DataFrame:
    return pd.read_json(filepath, lines=True)

def filter_data(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df[df['link'].str.startswith('https://') & (df['city'] == "New York")]
        .sort_values(by='name')
        .reset_index(drop=True)
    )

def connect_db(config_path: str):
    config = configparser.ConfigParser()
    config.read(config_path)
    db = config["database"]
    return psycopg2.connect(**db)

def create_table(cur):
    cur.execute("""
        CREATE TABLE IF NOT EXISTS SECURE_STARTUPS (
            id bigserial PRIMARY KEY,
            name varchar(400),
            images varchar(400),
            alt varchar(1000),
            description varchar(4000),
            link varchar(400),
            city varchar(100)
        )
    """)

def insert_data(cur, df: pd.DataFrame):
    query = """INSERT INTO SECURE_STARTUPS (name, images, alt, description, link, city)
               VALUES (%s, %s, %s, %s, %s, %s)"""
    for _, row in df.iterrows():
        cur.execute(query, (row.name, row.images, row.alt, row.description, row.link, row.city))

def main():
    df = load_data("raw_files/raw_data.json")
    filtered = filter_data(df)
    conn = connect_db("connection.ini")
    cur = conn.cursor()
    create_table(cur)
    insert_data(cur, filtered)
    conn.commit()
    cur.close()
    conn.close()

if __name__ == "__main__":
    main()
#   raw_data = requests.get("https://storage.googleapis.com/generall-shared-data/startups_demo.json")