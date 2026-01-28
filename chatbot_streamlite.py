import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
import os
import json

# Load API Key
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

st.set_page_config(page_title="Chatbot", page_icon="")
st.title("Chatbot")

HISTORY_FILE = "chat_history.json"

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            # Hapus pesan system
            for chat in data:
                data[chat] = [
                    msg for msg in data[chat]
                    if msg.get("role") != "system"
                ]
            return data
    return {}

def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=4, ensure_ascii=False)

if "history" not in st.session_state:
    st.session_state["history"] = load_history()

if "current_chat_id" not in st.session_state:
    st.session_state["current_chat_id"] = "Chat 1"


if st.session_state["current_chat_id"] not in st.session_state["history"]:
    st.session_state["history"][st.session_state["current_chat_id"]] = []
    save_history(st.session_state["history"])


st.sidebar.header("Menu")
menu = st.sidebar.radio("Navigasi", ["Chat", "About"])


if menu == "About":
    st.header("Tentang Aplikasi Chatbot Ini")

    st.markdown("""
## Cara Kerja Sistem
Aplikasi ini merupakan chatbot berbasis **OpenAI API**.  
Alurnya:

1. User mengirim pesan.
2. Pesan dikirim ke model AI (`gpt-4.1-mini`).
3. Model memproses dan mengembalikan jawaban.
4. Jawaban ditampilkan di halaman.
5. Semua riwayat chat **otomatis disimpan** dalam file `chat_history.json` secara lokal.


---

## Fitur Utama
- **Multi Chat**: Bisa membuat banyak percakapan.
- **History Permanen**: Tersimpan dalam file lokal JSON.
- **Hapus Chat**: Bisa hapus session tertentu.
- **Auto Save**: Chat tersimpan setiap kali ada pesan baru.
- **UI Mode ChatGPT**: Menggunakan `st.chat_message`.

---

## Teknologi yang Digunakan
- Python  
- Streamlit  
- OpenAI API  
- JSON (local storage)  
- dotenv untuk API Key  

---

    """)

    st.info("Gunakan menu **Chat** di sidebar untuk kembali ke tampilan utama.")
    st.stop()


st.sidebar.header("Riwayat Chat")

chat_list = list(st.session_state["history"].keys())
selected_chat = st.sidebar.selectbox("Pilih Riwayat:", chat_list)

if selected_chat != st.session_state["current_chat_id"]:
    st.session_state["current_chat_id"] = selected_chat
    save_history(st.session_state["history"])
    st.rerun()


if st.sidebar.button("Chat Baru"):
    new_chat = f"Chat {len(st.session_state['history']) + 1}"
    st.session_state["history"][new_chat] = []
    st.session_state["current_chat_id"] = new_chat
    save_history(st.session_state["history"])
    st.rerun()


if st.sidebar.button("Hapus Chat Ini"):
    current = st.session_state["current_chat_id"]
    if len(st.session_state["history"]) > 1:
        del st.session_state["history"][current]
        save_history(st.session_state["history"])
        st.session_state["current_chat_id"] = list(st.session_state["history"].keys())[0]
        st.rerun()
    else:
        st.sidebar.warning("Minimal harus ada 1 chat")


messages = st.session_state["history"][st.session_state["current_chat_id"]]

for msg in messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


user_input = st.chat_input("Ketik pesan...")

if user_input:
    messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(user_input)

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=messages
    )

    ai_reply = response.choices[0].message.content

    with st.chat_message("assistant"):
        st.markdown(ai_reply)

    messages.append({"role": "assistant", "content": ai_reply})
    save_history(st.session_state["history"])
