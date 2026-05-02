import requests
import re
from datetime import datetime, timedelta
import pandas as pd
import time
from bs4 import BeautifulSoup
import logging

headers = {
    "User-Agent": "Mozilla/5.0"
}

bulan_map = {
    1: "Januari", 2: "Februari", 3: "Maret",
    4: "April", 5: "Mei", 6: "Juni",
    7: "Juli", 8: "Agustus", 9: "September",
    10: "Oktober", 11: "November", 12: "Desember"
}


def get_price(date):
    url = f"https://harga-emas.org/history-harga/{date.year}/{bulan_map[date.month]}/{date.day:02d}"

    logging.info(f"🌐 GET {url}")
    
    try:
        res = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        h1 = soup.find("h1")
        if not h1:
            return None

        text = h1.get_text()

        if "Tidak Tersedia" in text:
            return None

        match = re.search(r'Rp\s*([\d\.]+)', text)

        if match:
            return int(match.group(1).replace(".", ""))

    except Exception as e:
        print("Error:", e)

    return None


def extract_gold(start_date="2024-01-01", end_date="2026-04-30"):
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")

    data = []
    current = start
    total_days = (end - start).days + 1

    i = 0

    while current <= end:
        i += 1
        logging.info(f"Processing {current.date()} ({i}/{total_days})")

        harga = get_price(current)

        if harga:
            data.append({
                "tanggal": current.strftime("%Y-%m-%d"),
                "tahun": current.year,
                "bulan": current.month,
                "hari": current.day,
                "satuan": "gram",
                "harga": harga
            })

        current += timedelta(days=1)
        time.sleep(0.3)

    df = pd.DataFrame(data)
    logging.info(f"Extract Gold selesai ({len(df)} rows)")
    return df