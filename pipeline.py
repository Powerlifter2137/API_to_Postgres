import pandas as pd
import requests
import configparser
import psycopg2

# raw_data = requests.get("https://storage.googleapis.com/generall-shared-data/startups_demo.json")

# with open("raw_files/raw_data.json", "w") as f:
#     f.write(raw_data.text)

raw_df = pd.read_json("raw_files/raw_data.json", lines=True)
only_secure_df = raw_df[(raw_df['link'].str.startswith('https://')) & (raw_df['city'] == "New York")].sort_values(by='name').reset_index(drop=True) # keep only secure links with https
print(only_secure_df)

config = configparser.ConfigParser()
config.read('connection.ini')

db = config["database"]
pg_conn = psycopg2.connect(
    host=db["host"],
    port=db["port"],
    dbname=db["dbname"],
    user=db["user"],
    password=db["password"]
)
cur = pg_conn.cursor()

cur.execute("CREATE TABLE IF NOT EXISTS SECURE_STARTUPS (id bigserial PRIMARY KEY, name varchar(400), images varchar(400), alt varchar(1000), description varchar(4000), link varchar(400), city varchar(100))")

for row in only_secure_df.itertuples():
    cur.execute("INSERT INTO SECURE_STARTUPS (NAME, IMAGES, ALT, DESCRIPTION, LINK, CITY) VALUES ('{}', '{}', '{}', '{}', '{}', '{}')".format(row.name.replace("'","''"), row.images, row.alt.replace("'","''"), row.description.replace("'","''"), row.link, row.city))

pg_conn.commit()
cur.close()
pg_conn.close()