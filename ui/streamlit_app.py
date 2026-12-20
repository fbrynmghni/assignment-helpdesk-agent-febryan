import os

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000/ask")

st.set_page_config(page_title="IT Helpdesk Assistant", page_icon="💬")
st.title("💬 IT Helpdesk Assistant")
st.caption("Tanya kebijakan HR/IT, atau cek status tiket (contoh: status TICKET-0005).")


def ask_api(query: str) -> dict:
    """Kirim query ke backend FastAPI, selalu balikin dict {status, intent, data}."""
    try:
        resp = requests.post(API_URL, json={"query": query}, timeout=120)
        return resp.json()
    except requests.exceptions.ConnectionError:
        return {"status": "error", "intent": "-",
                "data": "Tidak bisa terhubung ke API. Pastikan server di port 8000 sudah jalan."}
    except requests.exceptions.Timeout:
        return {"status": "error", "intent": "-",
                "data": "API terlalu lama merespons. Silakan coba lagi."}


# Riwayat chat disimpan di session_state supaya tidak hilang saat script di-rerun
if "messages" not in st.session_state:
    st.session_state.messages = []

# Tampilkan ulang semua pesan sebelumnya
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("intent"):
            st.caption(f"intent: {msg['intent']}")

# Kotak input di bawah layar. Isinya None sampai user menekan Enter.
if query := st.chat_input("Tulis pertanyaan..."):
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    with st.chat_message("assistant"):
        with st.spinner("Sedang memproses..."):
            result = ask_api(query)
        answer = result.get("data", "Terjadi kesalahan pada response API.")
        intent = result.get("intent", "-")
        st.markdown(answer)
        st.caption(f"intent: {intent}")

    st.session_state.messages.append({"role": "assistant", "content": answer, "intent": intent})