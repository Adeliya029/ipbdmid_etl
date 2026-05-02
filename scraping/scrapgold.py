import requests
import re
from datetime import datetime, timedelta
import pandas as pd
import time
from bs4 import BeautifulSoup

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
    print("Scraping:", url)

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


# ======================
# RANGE TANGGAL
# ======================
start = datetime(2024, 1, 1)
end   = datetime(2026, 12, 31)

data = []
current = start

while current <= end:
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
    time.sleep(0.3)  # biar aman dari blok


# ======================
# SAVE CSV
# ======================
df = pd.DataFrame(data)

output_path = "harga_emas_2024_2026.csv"
df.to_csv(output_path, index=False)

print("\nData berhasil disimpan ke:", output_path)
print(df.head())
print("Total data:", len(df))