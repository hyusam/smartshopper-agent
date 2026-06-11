import os
from google import genai
from google.genai import types
from pymongo import MongoClient
from dotenv import load_dotenv

# 🔵 Load env variables
load_dotenv()

# 🔵 Konfigurasi Gemini (google.genai — versi terbaru)
client_genai = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

# 🔵 Koneksi MongoDB
client = MongoClient(os.getenv("MONGODB_URI"))
db = client[os.getenv("MONGODB_DB")]
common_info_collection = db["common_info"]


def retrieve_common_info(query: str) -> list:
    """
    🔵 Tahap Retrieval dalam RAG.
    """
    query_lower = query.lower()
    query_words = [w for w in query_lower.split() if len(w) >= 3]
    all_docs = list(common_info_collection.find({}, {"_id": 0}))

    # 🟠 keyword mapping untuk handle variasi bahasa user
    keyword_map = {
        "beli": ["cara_beli", "pembelian", "beli", "order", "pesan"],
        "refund": ["refund", "pengembalian", "kembalikan", "retur"],
        "kirim": ["pengiriman", "kirim", "ongkir", "ekspedisi"],
        "bayar": ["pembayaran", "bayar", "payment", "transfer"],
        "garansi": ["garansi", "warranty", "rusak"],
        "akun": ["akun", "password", "login", "daftar"],
        "promo": ["promo", "diskon", "voucher", "coupon"],
        "seller": ["seller", "jual", "toko", "buka toko"],
    }

    # Expand query dengan keyword mapping
    expanded_keywords = [query_lower]
    for key, values in keyword_map.items():
        if any(k in query_lower for k in values):
            expanded_keywords.extend(values)

    matched = []
    seen_ids = set()

    for doc in all_docs:
        topic_lower = doc["topic"].lower()
        question_lower = doc["question"].lower()
        answer_lower = doc["answer"].lower()

        # 🔵 Prioritas 1: Full query / expanded keyword match
        full_match = any(
            kw in topic_lower or
            kw in question_lower or
            kw in answer_lower
            for kw in expanded_keywords
        )

        if full_match and doc["id"] not in seen_ids:
            matched.insert(0, doc)
            seen_ids.add(doc["id"])
            continue

        # 🟡 Prioritas 2: Word for word match
        for word in query_words:
            if doc["id"] in seen_ids:
                break
            if (word in topic_lower or
                word in question_lower or
                word in answer_lower):
                matched.append(doc)
                seen_ids.add(doc["id"])
                break

    if not matched:
        matched = all_docs

    return matched[:5]


def get_common_information(query: str) -> str:
    print(f"[TOOL DIPANGGIL] get_common_information | query: {query}")
    """
    🔵 Function tool utama. Full RAG: Retrieve → Augment → Generate.
    """

    # Step 1: RETRIEVE
    relevant_docs = retrieve_common_info(query)

    # Step 2: AUGMENT
    context = ""
    for doc in relevant_docs:
        context += f"Topik: {doc['topic']}\n"
        context += f"Pertanyaan: {doc['question']}\n"
        context += f"Jawaban: {doc['answer']}\n\n"

    # Step 3: GENERATE
    prompt = f"""Kamu adalah customer service assistant untuk platform e-commerce.
Gunakan informasi berikut sebagai konteks untuk menjawab pertanyaan user.
Jawab dengan ramah, jelas, dan ringkas dalam Bahasa Indonesia.

Aturan format jawaban:
- Jika jawaban berisi langkah-langkah atau tahapan, SELALU gunakan format numbered list (1. 2. 3.)
- Jika jawaban berisi beberapa opsi atau pilihan, gunakan bullet list (-)
- Jika jawaban singkat dan tidak memerlukan list, cukup jawab dalam satu paragraf

Konteks:
{context}

Pertanyaan user: {query}

Jawaban:"""

    response = client_genai.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=prompt,
    )

    return response.text