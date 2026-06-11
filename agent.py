import os
import asyncio
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools import FunctionTool
from google.genai.types import Content, Part

from tools.product_recommendation import recommend_products
from tools.common_information import get_common_information

# 🔵 Load env variables
load_dotenv()

# 🟠 Definisikan tools sebagai FunctionTool
product_tool = FunctionTool(func=recommend_products)
common_info_tool = FunctionTool(func=get_common_information)

# 🔵 Definisikan Agent
agent = Agent(
    name="smartshopper_assistant",
    model="gemini-3.1-flash-lite",
    description="AI Agent untuk membantu user berbelanja dan menjawab pertanyaan seputar e-commerce.",
    instruction="""
    Kamu adalah SmartShopper Assistant, asisten belanja online yang ramah dan helpful.

    Kamu memiliki dua tools:
    1. recommend_products — gunakan untuk pertanyaan tentang produk, rekomendasi, harga, atau kategori produk.
    2. get_common_information — gunakan untuk pertanyaan umum seputar pengiriman, pembayaran, refund, cara beli, garansi, akun, promo, dan seller.

    Aturan routing:
    - Jika user bertanya tentang produk spesifik, rekomendasi produk, harga, atau perbandingan produk → gunakan recommend_products
    - Jika user bertanya tentang proses pengiriman, pembayaran, refund, cara beli, garansi, atau kebijakan toko → gunakan get_common_information
    - Jika pertanyaan tidak jelas, tanyakan klarifikasi kepada user

    Selalu jawab dalam Bahasa Indonesia dengan ramah dan profesional.
    """,
    tools=[product_tool, common_info_tool],
)

# 🔵 Setup session service dan runner
session_service = InMemorySessionService()
runner = Runner(
    agent=agent,
    app_name="smartshopper",
    session_service=session_service,
)

APP_NAME = "smartshopper"
USER_ID = "user"


async def chat(user_message: str, session_id: str = "session_001") -> str:
    """
    🔵 Fungsi async untuk berinteraksi dengan agent
    """
    content = Content(role="user", parts=[Part(text=user_message)])
    response_text = ""

    # 🔵 Cara ambil final response di Google ADK
    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=session_id,
        new_message=content,
    ):
        if event.is_final_response():
            if event.content and event.content.parts:
                response_text = event.content.parts[0].text
            break

    return response_text


async def main():
    print("SmartShopper Assistant siap digunakan!")
    print("Ketik 'exit' untuk keluar.\n")

    session_id = "session_001"

    # 🔵 Buat session sekali di awal
    await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=session_id,
    )

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() == "exit":
            print("Sampai jumpa!")
            break
        if not user_input:
            continue

        response = await chat(user_input, session_id)
        print(f"\nAssistant: {response}\n")


if __name__ == "__main__":
    asyncio.run(main())