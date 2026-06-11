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
    print(f"[TOOL DIPANGGIL] recommend_products | query: {query}")
    """
    🔵 Function tool yang akan dipanggil AI Agent
    untuk memberikan rekomendasi produk berdasarkan query user.

    Args:
        query: Pertanyaan atau kebutuhan user terkait produk

    Returns:
        String berisi rekomendasi produk yang relevan
    """

    # 🟠 Ambil semua produk dari MongoDB
    all_products = list(products_collection.find({}, {"_id": 0}))

    if not all_products:
        return "Maaf, data produk tidak tersedia saat ini."

    # 🟠 Filter produk berdasarkan keyword dari query
    query_lower = query.lower()
    matched_products = []

    for product in all_products:
        # Cek kecocokan di name, category, description, dan tags
        name_match = query_lower in product["name"].lower()
        category_match = query_lower in product["category"].lower()
        desc_match = query_lower in product["description"].lower()
        tags_match = any(query_lower in tag.lower() for tag in product["tags"])

        if name_match or category_match or desc_match or tags_match:
            matched_products.append(product)

    # 🟡 Jika tidak ada yang cocok, kembalikan produk populer
    if not matched_products:
        matched_products = all_products[:5]
        intro = f"Tidak ada produk spesifik untuk '{query}', berikut beberapa produk pilihan kami:\n\n"
    else:
        matched_products = matched_products[:5]  # Batasi maksimal 5 produk
        intro = f"Berikut rekomendasi produk untuk '{query}':\n\n"

    # 🔵 STANDARD — Format hasil menjadi string yang readable
    result = intro
    for i, product in enumerate(matched_products, 1):
        result += f"{i}. **{product['name']}**\n"
        result += f"   Kategori: {product['category']}\n"
        result += f"   Harga: Rp{product['price']:,}\n"
        result += f"   Deskripsi: {product['description']}\n\n"

    return result