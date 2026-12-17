from contextlib import closing
import sqlite3
import os
import pandas as pd
from dotenv import load_dotenv

load_dotenv()


def connect():
    url = os.getenv("DATABASE_URL")
    if url:
        from sqlalchemy import create_engine

        return create_engine(url)
    return sqlite3.connect("data/complaints.db")


def load():
    d = pd.read_csv("data/clean.csv", parse_dates=["date_received"])
    db = connect()
    if isinstance(db, sqlite3.Connection):
        with closing(db):
            d.to_sql("complaints", db, index=False, if_exists="replace", chunksize=2000)
            db.execute("CREATE INDEX idx_date ON complaints(date_received)")
            db.commit()
    else:
        with db.begin() as conn:
            d.to_sql(
                "complaints", conn, index=False, if_exists="replace", chunksize=2000
            )
            conn.exec_driver_sql("CREATE INDEX idx_date ON complaints(date_received)")
    print("Loaded", len(d))


def analytics():
    db = connect()
    try:
        return pd.read_sql(
            "SELECT date_received,product,issue,company,state,timely FROM complaints",
            db,
            parse_dates=["date_received"],
        )
    finally:
        if isinstance(db, sqlite3.Connection):
            db.close()
        else:
            db.dispose()


if __name__ == "__main__":
    load()
