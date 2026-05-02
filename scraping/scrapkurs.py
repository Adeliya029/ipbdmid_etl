import requests
import pandas as pd
from bs4 import BeautifulSoup

# =========================
# URL DATA
# =========================
url = "https://satudata.kemendag.go.id/data-informasi/perdagangan-dalam-negeri/nilai-tukar"

# =========================
# REQUEST HALAMAN
# =========================
response = requests.get(url)
soup = BeautifulSoup(response.text, "html.parser")

# =========================
# AMBIL TABEL
# =========================
table = soup.find("table")
rows = table.find_all("tr")

data = []
current_year = None

for row in rows:
    cols = row.find_all(["td", "th"])
    cols_text = [c.get_text(strip=True) for c in cols]

    # DETEKSI TAHUN
    if len(cols_text) > 0 and cols_text[0].isdigit():
        current_year = cols_text[0]
        continue

    # SKIP HEADER
    if "Tahun" in cols_text:
        continue

    # AMBIL DATA BULAN
    if len(cols_text) > 2:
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

# =========================
# DATAFRAME
# =========================
df = pd.DataFrame(data)

# =========================
# CLEANING ANGKA
# =========================
for col in df.columns[2:]:
    df[col] = df[col].str.replace(",", "").astype(float)

# =========================
# KONVERSI BULAN KE ANGKA
# =========================
bulan_map = {
    "Januari": 1, "Februari": 2, "Maret": 3,
    "April": 4, "Mei": 5, "Juni": 6,
    "Juli": 7, "Agustus": 8, "September": 9,
    "Oktober": 10, "November": 11, "Desember": 12
}

df["bulan_num"] = df["bulan"].map(bulan_map)
df["tahun"] = df["tahun"].astype(int)

# =========================
# FILTER PERIODE
# Jan 2024 – Mar 2026
# =========================
df_filtered = df[
    ((df["tahun"] >= 2024) & (df["tahun"] <= 2025)) |
    ((df["tahun"] == 2026) & (df["bulan_num"] <= 3))
]

# =========================
# TAMBAH KOLOM TANGGAL
# =========================
df_filtered["tanggal"] = pd.to_datetime(
    df_filtered["tahun"].astype(str) + "-" + df_filtered["bulan_num"].astype(str)
)

# =========================
# URUTKAN DATA
# =========================
df_filtered = df_filtered.sort_values(by="tanggal")

# =========================
# HAPUS KOLOM BANTU
# =========================
df_filtered = df_filtered.drop(columns=["bulan_num"])

# =========================
# SIMPAN KE CSV
# =========================
output_path = r"D:\Adel\SADAT UNS\Saind Data 2024\Smt4\IPBD\tugasmid\data\kurs_2023_2026.csv"

df_filtered.to_csv(output_path, index=False)

print("✅ SELESAI!")
print(f"📁 File tersimpan di: {output_path}")
print(df_filtered.head())