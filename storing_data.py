import json
import os
from pymongo import MongoClient
from dotenv import load_dotenv

# 🔵 STANDARD
load_dotenv()

# 🔵 STANDARD — Koneksi ke MongoDB
client = MongoClient(os.getenv("MONGODB_URI"))
db = client[os.getenv("MONGODB_DB")]

# 🟠 PROJECT-SPECIFIC — Nama collection
products_collection = db["products"]
common_info_collection = db["common_info"]


def load_json(filepath):
    # 🔵 STANDARD — Load JSON dari file lokal
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def store_products():
    # 🔵 STANDARD — Insert data ke collection, cek duplikat dulu
    data = load_json("data/products.json")

    products_collection.drop()  # Reset collection agar tidak duplikat saat re-run
    result = products_collection.insert_many(data)

    print(f"✅ {len(result.inserted_ids)} produk berhasil disimpan ke MongoDB")


def store_common_info():
    # 🔵 STANDARD — Sama seperti products, insert ke collection berbeda
    data = load_json("data/common_info.json")

    common_info_collection.drop()  # Reset collection
    result = common_info_collection.insert_many(data)

    print(f"✅ {len(result.inserted_ids)} dokumen common info berhasil disimpan ke MongoDB")


if __name__ == "__main__":
    print("Menyimpan data ke MongoDB Atlas...")
    store_products()
    store_common_info()
    print("Semua data berhasil disimpan!")
    client.close()