import os
from pymongo import MongoClient
from dotenv import load_dotenv

# 🔵 Load env variables
load_dotenv()

# 🔵 Koneksi ke MongoDB
client = MongoClient(os.getenv("MONGODB_URI"))
db = client[os.getenv("MONGODB_DB")]
products_collection = db["products"]


def recommend_products(query: str) -> str:
    """
    🔵 Function tool yang akan dipanggil AI Agent
    untuk memberikan rekomendasi produk berdasarkan query user.

    Args:
        query: Pertanyaan atau kebutuhan user terkait produk

    Returns:
        String berisi rekomendasi produk yang relevan
    """
    print(f"[TOOL DIPANGGIL] recommend_products | query: {query}")

    # 🟠 Ambil semua produk dari MongoDB
    all_products = list(products_collection.find({}, {"_id": 0}))

    if not all_products:
        return "Maaf, data produk tidak tersedia saat ini."

    # 🟠 Filter produk berdasarkan keyword dari query
    query_lower = query.lower()
    query_words = [w for w in query_lower.split() if len(w) >= 3]

    matched_products = []
    seen_ids = set()

    for product in all_products:
        name_lower = product["name"].lower()
        category_lower = product["category"].lower()
        desc_lower = product["description"].lower()
        tags_lower = [tag.lower() for tag in product["tags"]]

        # 🔵 Prioritas 1: Full query match — lebih relevan
        full_match = (
            query_lower in name_lower or
            query_lower in category_lower or
            query_lower in desc_lower or
            any(query_lower in tag for tag in tags_lower)
        )

        if full_match and product["id"] not in seen_ids:
            matched_products.insert(0, product)  # Taruh di depan karena lebih relevan
            seen_ids.add(product["id"])
            continue

        # 🟡 Prioritas 2: Word for word match — fallback
        for word in query_words:
            if product["id"] in seen_ids:
                break
            if (word in name_lower or
                word in category_lower or
                word in desc_lower or
                any(word in tag for tag in tags_lower)):
                matched_products.append(product)  # Taruh di belakang
                seen_ids.add(product["id"])
                break

    # 🟡 Jika tidak ada yang cocok, kembalikan produk populer
    if not matched_products:
        matched_products = all_products[:5]
        intro = f"Tidak ada produk spesifik untuk '{query}', berikut beberapa produk pilihan kami:\n\n"
    else:
        matched_products = matched_products[:5]
        intro = f"Berikut rekomendasi produk untuk '{query}':\n\n"

    # 🔵 Format hasil menjadi string yang readable
    result = intro
    for i, product in enumerate(matched_products, 1):
        result += f"{i}. **{product['name']}**\n"
        result += f"   Kategori: {product['category']}\n"
        result += f"   Harga: Rp{product['price']:,}\n"
        result += f"   Deskripsi: {product['description']}\n\n"

    return result