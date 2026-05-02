import requests
import pandas as pd
import logging
from bs4 import BeautifulSoup


def extract_kurs():
    logging.info("📥 Extract Kurs started")

    url = "https://satudata.kemendag.go.id/data-informasi/perdagangan-dalam-negeri/nilai-tukar"

    response = requests.get(url, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    table = soup.find("table")
    if table is None:
        raise Exception("Table tidak ditemukan!")

    rows = table.find_all("tr")

    data = []
    current_year = None

    for i, row in enumerate(rows):
        cols = row.find_all(["td", "th"])
        cols_text = [c.get_text(strip=True) for c in cols]

        if not cols_text:
            continue

        # ambil tahun
        if cols_text[0].isdigit():
            current_year = int(cols_text[0])
            continue

        # skip header
        if "Tahun" in cols_text:
            continue

        # ambil data kurs
        if len(cols_text) > 10 and current_year is not None:
            try:
                data.append({
                    "tahun": current_year,
                    "bulan": cols_text[0],
                    "USD": cols_text[1],
                    "JPY": cols_text[2],
                    "GBP": cols_text[3],
                    "CHF": cols_text[4],
                    "SGD": cols_text[5],
                    "MYR": cols_text[6],
                    "HKD": cols_text[7],
                    "AUD": cols_text[8],
                    "CAD": cols_text[9],
                    "EUR": cols_text[10],
                })
            except Exception as e:
                logging.warning(f"Skip row {i}: {e}")

    df = pd.DataFrame(data)

    logging.info(f"Raw kurs rows: {len(df)}")

    # ======================
    # CLEANING ANGKA
    # ======================
    for col in df.columns[2:]:
        df[col] = (
            df[col]
            .astype(str)
            .str.replace(",", "", regex=False)
            .replace("-", None)
        )
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # ======================
    # MAPPING BULAN
    # ======================
    bulan_map = {
        "Januari": 1, "Februari": 2, "Maret": 3,
        "April": 4, "Mei": 5, "Juni": 6,
        "Juli": 7, "Agustus": 8, "September": 9,
        "Oktober": 10, "November": 11, "Desember": 12
    }

    df["bulan_num"] = df["bulan"].map(bulan_map)

    # drop yang gagal mapping
    df = df.dropna(subset=["bulan_num"])

    # ======================
    # FILTER PERIODE (FIX DI SINI)
    # ======================
    logging.info(f"Tahun sebelum filter: {df['tahun'].unique()}")

    df = df[
        ((df["tahun"] >= 2024) & (df["tahun"] <= 2025)) |
        ((df["tahun"] == 2026) & (df["bulan_num"] <= 4))
    ]

    logging.info(f"Tahun setelah filter: {df['tahun'].unique()}")

    # ======================
    # BUAT TANGGAL
    # ======================
    df["tanggal"] = pd.to_datetime(
        df["tahun"].astype(str) + "-" + df["bulan_num"].astype(str)
    )

    df = df.sort_values("tanggal")

    # drop helper column
    df = df.drop(columns=["bulan_num"])

    logging.info(f"Extract Kurs selesai ({len(df)} rows)")

    return df