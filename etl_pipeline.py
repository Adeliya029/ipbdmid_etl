from sqlalchemy import create_engine
import logging
import pandas as pd
from datetime import datetime

# import extract
from scraping.extract_inflasi import extract_inflasi
from scraping.extract_kurs import extract_kurs
from scraping.extract_gold import extract_gold


# =========================
# LOGGING CONFIG
# =========================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


# =========================
# CONFIG DATABASE
# =========================
DB_USER = "postgres"
DB_PASSWORD = "postgres"
DB_HOST = "postgres"
DB_PORT = "5432"
DB_NAME = "etl_db"

engine = create_engine(
    f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)


# =========================
# TRANSFORM FUNCTIONS
# =========================
def transform_kurs(df):
    logging.info("🔧 Transform Kurs started")

    numeric_cols = df.columns.difference(["tahun", "bulan", "tanggal"])

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna()

    logging.info(f"Transform Kurs selesai ({len(df)} rows)")
    return df


def transform_inflasi(df):
    logging.info("Transform Inflasi started")

    df["wilayah"] = df["wilayah"].str.strip().str.upper()

    df = df.dropna()
    df = df.drop_duplicates()

    logging.info(f"Transform Inflasi selesai ({len(df)} rows)")
    return df


def transform_gold(df):
    logging.info("Transform Gold started")

    df["tanggal"] = pd.to_datetime(df["tanggal"], errors="coerce")

    # filter sampai 31 Maret 2026
    df = df[df["tanggal"] <= "2026-03-31"]

    # mapping bulan
    bulan_map = {
        1: "Januari", 2: "Februari", 3: "Maret",
        4: "April", 5: "Mei", 6: "Juni",
        7: "Juli", 8: "Agustus", 9: "September",
        10: "Oktober", 11: "November", 12: "Desember"
    }

    df["bulan"] = df["bulan"].map(bulan_map)

    # agregasi
    df = (
        df.groupby(["tahun", "bulan"])
        .agg(avg_harga=("harga", "mean"))
        .reset_index()
    )

    logging.info(f"Transform Gold selesai ({len(df)} rows)")
    return df


# =========================
# EXTRACT (→ STAGING DB)
# =========================
def extract_data():
    logging.info("EXTRACT STARTED")

    df_inflasi = extract_inflasi()
    df_kurs = extract_kurs()
    df_gold = extract_gold()

    # validasi
    if df_gold.empty:
        raise ValueError("Gold data kosong!")
    if df_inflasi.empty:
        raise ValueError("Inflasi data kosong!")
    if df_kurs.empty:
        raise ValueError("Kurs data kosong!")

    logging.info("Saving to staging tables...")

    df_inflasi.to_sql("stg_inflasi", engine, if_exists="replace", index=False)
    df_kurs.to_sql("stg_kurs", engine, if_exists="replace", index=False)
    df_gold.to_sql("stg_gold", engine, if_exists="replace", index=False)

    logging.info("EXTRACT SELESAI")


# =========================
# TRANSFORM (→ CSV)
# =========================
def transform_data():
    logging.info("🔧 TRANSFORM STARTED")

    df_gold = pd.read_sql("SELECT * FROM stg_gold", engine)
    df_inflasi = pd.read_sql("SELECT * FROM stg_inflasi", engine)
    df_kurs = pd.read_sql("SELECT * FROM stg_kurs", engine)

    # transform
    df_gold = transform_gold(df_gold)
    df_inflasi = transform_inflasi(df_inflasi)
    df_kurs = transform_kurs(df_kurs)

    logging.info("Saving transformed data to CSV...")

    # juga simpan versi latest 
    df_gold.to_csv("/opt/airflow/project/output/gold_latest.csv", index=False)
    df_inflasi.to_csv("/opt/airflow/project/output/inflasi_latest.csv", index=False)
    df_kurs.to_csv("/opt/airflow/project/output/kurs_latest.csv", index=False)

    logging.info("TRANSFORM SELESAI (CSV READY)")


# =========================
# LOAD (CSV → FINAL DB)
# =========================
def load_data():
    logging.info("LOAD STARTED")

    df_gold = pd.read_csv("/opt/airflow/project/output/gold_latest.csv")
    df_inflasi = pd.read_csv("/opt/airflow/project/output/inflasi_latest.csv")
    df_kurs = pd.read_csv("/opt/airflow/project/output/kurs_latest.csv")

    df_gold.to_sql("gold", engine, if_exists="replace", index=False)
    df_inflasi.to_sql("inflasi", engine, if_exists="replace", index=False)
    df_kurs.to_sql("kurs", engine, if_exists="replace", index=False)

    logging.info("LOAD SELESAI (DATA MASUK DB FINAL)")