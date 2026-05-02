import requests
import pandas as pd


def extract_inflasi():
    api_key = "160d566baca33132d076d8cbf9643196"

    domain = "0000"
    var = "1"

    tahun_list = {
        "124": 2024,
        "125": 2025,
        "126": 2026
    }

    bulan_map = {
        1: "Januari", 2: "Februari", 3: "Maret",
        4: "April", 5: "Mei", 6: "Juni",
        7: "Juli", 8: "Agustus", 9: "September",
        10: "Oktober", 11: "November", 12: "Desember"
    }

    all_rows = []

    for th, tahun_real in tahun_list.items():
        url = f"https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/{domain}/var/{var}/th/{th}/key/{api_key}"

        res = requests.get(url).json()

        wilayah_map = {
            str(item["val"]): item["label"]
            for item in res.get("vervar", [])
        }

        for key_dc, value in res.get("datacontent", {}).items():
            key_str = str(key_dc)

            kode_wilayah = key_str[:4]

            # parsing bulan (ini yang penting!)
            if key_str.endswith(("10", "11", "12")):
                bulan_num = int(key_str[-2:])
            else:
                bulan_num = int(key_str[-1])

            all_rows.append({
                "tahun": tahun_real,
                "kode_wilayah": kode_wilayah,
                "wilayah": wilayah_map.get(kode_wilayah, "Unknown"),
                "bulan": bulan_map.get(bulan_num),
                "inflasi_mtm": float(value)
            })

    df = pd.DataFrame(all_rows)

    # urutin bulan
    urutan_bulan = list(bulan_map.values())
    df["bulan"] = pd.Categorical(df["bulan"], categories=urutan_bulan, ordered=True)

    df = df.sort_values(["tahun", "wilayah", "bulan"])

    return df