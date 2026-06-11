# SmartShopper Assistant

AI Agent berbasis Google ADK yang mampu menjawab pertanyaan seputar produk dan informasi umum e-commerce secara otomatis menggunakan routing tools.

---

## Deskripsi

SmartShopper Assistant adalah AI Agent yang dilengkapi dengan dua tools:
- **Product Recommendation** — merekomendasikan produk berdasarkan kebutuhan user
- **Common Information** — menjawab pertanyaan umum seputar pengiriman, pembayaran, refund, garansi, dan lainnya menggunakan strategi RAG (Retrieval-Augmented Generation)

Agent secara otomatis melakukan routing ke tools yang tepat berdasarkan jenis pertanyaan user.

---

## Arsitektur

```
User Query
│
▼
AI Agent (Google ADK + Gemini)
│
├── Pertanyaan Produk ──► Product Recommendation Tool
│                               │
│                               ▼
│                         MongoDB Atlas (products)
│
└── Pertanyaan Umum ──► Common Information Tool (RAG)
                                │
                                ├── Retrieve ──► MongoDB Atlas (common_info)
                                ├── Augment ──► Susun Konteks
                                └── Generate ──► Gemini LLM
```

---

## Struktur Project

```
smartshopper_agent/
│
├── data/
│   ├── products.json          # Dataset produk e-commerce
│   └── common_info.json       # Dataset dokumen FAQ e-commerce
│
├── tools/
│   ├── product_recommendation.py   # Tool rekomendasi produk
│   └── common_information.py       # Tool RAG common information
│
├── agent.py                   # AI Agent utama + routing
├── storing_data.py            # Script upload data ke MongoDB Atlas
├── .env                       # Environment variables
├── .gitignore
├── requirements.txt
└── README.md
```
---

## ⚙️ Tech Stack

| Komponen | Teknologi |
|---|---|
| AI Agent Framework | Google ADK |
| LLM | Gemini 3.1 Flash Lite |
| Vector Store | MongoDB Atlas |
| RAG Strategy | Keyword-based Retrieval + LLM Generation |
| Language | Python 3.11 |

---

## Cara Menjalankan

### 1. Clone repository
```bash
git clone https://github.com/hyusam/smartshopper-agent.git
cd smartshopper-agent
```

### 2. Buat virtual environment
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup environment variables
Buat file `.env` dan isi dengan:
```env
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/
MONGODB_DB=smartshopper
GOOGLE_API_KEY=your_google_api_key
```

### 5. Upload data ke MongoDB Atlas
```bash
python storing_data.py
```

### 6. Jalankan agent
```bash
python agent.py
```

---

## Struktur Data MongoDB

### Collection: `products`
```json
{
  "id": "P001",
  "name": "Samsung Galaxy A54",
  "category": "Elektronik",
  "price": 4500000,
  "description": "...",
  "tags": ["smartphone", "android"]
}
```

### Collection: `common_info`
```json
{
  "id": "CI001",
  "topic": "pengiriman",
  "question": "Berapa lama estimasi pengiriman?",
  "answer": "..."
}
```

---

## Strategi RAG

Common Information Tool menggunakan pendekatan RAG sederhana:

1. **Retrieve** — Ambil dokumen relevan dari MongoDB berdasarkan keyword matching + keyword mapping
2. **Augment** — Susun konteks dari dokumen yang ditemukan
3. **Generate** — Kirim query + konteks ke Gemini untuk menghasilkan jawaban kontekstual

---

## Contoh Pengujian

| Query User | Tools Dipanggil | 
|---|---|
| "Rekomendasi laptop untuk kerja" | `recommend_products` |
| "Cara beli gimana?" | `get_common_information` |
| "Ada earphone budget 300rb?" | `recommend_products` |
| "Pengiriman ke Kalimantan berapa lama?" | `get_common_information` |
| "Cara refund kalau barang rusak?" | `get_common_information` |
| "Cari sepatu olahraga" | `recommend_products` |