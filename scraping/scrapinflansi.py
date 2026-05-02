import requests
import pandas as pd

api_key = "160d566baca33132d076d8cbf9643196"

def get_bps_data(domain, var, th, key):
    url = f"https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/{domain}/var/{var}/th/{th}/key/{key}"
    print("🔗 URL:", url)

    res = requests.get(url)
    res.raise_for_status()
    return res.json()


# ==============================
# PARAMETER
# ==============================
domain = "0000"
var = "1"

# tahun: 2024–2026
tahun_list = {
    "124": 2024,
    "125": 2025,
    "126": 2026
}

# mapping bulan
bulan_map = {
    1: "Januari", 2: "Februari", 3: "Maret",
    4: "April", 5: "Mei", 6: "Juni",
    7: "Juli", 8: "Agustus", 9: "September",
    10: "Oktober", 11: "November", 12: "Desember"
}

all_rows = []

# ==============================
# LOOP SEMUA TAHUN
# ==============================
for th, tahun_real in tahun_list.items():
    response = get_bps_data(domain, var, th, api_key)

    wilayah_map = {
        str(item["val"]): item["label"]
        for item in response.get("vervar", [])
    }

    datacontent = response.get("datacontent", {})

    for key_dc, value in datacontent.items():
        key_str = str(key_dc)

        kode_wilayah = key_str[:4]

        # parsing bulan
        if key_str.endswith(("10", "11", "12")):
            bulan_num = int(key_str[-2:])
        else:
            bulan_num = int(key_str[-1])

        nama_bulan = bulan_map.get(bulan_num, str(bulan_num))
        nama_wilayah = wilayah_map.get(kode_wilayah, "Tidak diketahui")

        all_rows.append({
            "tahun": tahun_real,
            "kode_wilayah": kode_wilayah,
            "wilayah": nama_wilayah,
            "bulan": nama_bulan,
            "inflasi_mtm": float(value)
        })

# ==============================
# DATAFRAME FINAL
# ==============================
df = pd.DataFrame(all_rows)

print(df.head())

# ==============================
# OPTIONAL: URUTKAN BULAN
# ==============================
urutan_bulan = [
    "Januari","Februari","Maret","April","Mei","Juni",
    "Juli","Agustus","September","Oktober","November","Desember"
]

df["bulan"] = pd.Categorical(df["bulan"], categories=urutan_bulan, ordered=True)

df = df.sort_values(["tahun", "wilayah", "bulan"])

# ==============================
# EXPORT CSV
# ==============================
output_path = r"D:\Adel\SADAT UNS\Saind Data 2024\Smt4\IPBD\tugasmid\data\inflasi_2024_2026.csv"

df.to_csv(output_path, index=False)

print(f"\n✅ Selesai! Data tersimpan")