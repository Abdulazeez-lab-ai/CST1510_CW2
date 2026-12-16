import streamlit as st
from groq import Groq

st.set_page_config(page_title="AI Assistant", page_icon="🤖")

if not st.session_state.get("logged_in"):
    st.warning("Please log in on the main page first.")
    st.stop()

api_key = st.secrets.get("AI_API_KEY")
if api_key is None:
    st.error("No API key set - the AI feature will be skipped, not crash.")
    st.stop()

st.title("COVID-19 AI Assistant")
st.caption("Ask questions about the COVID-19 dataset or analytics.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ask a question about the COVID-19 data...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    client = Groq(api_key=api_key)
    with st.spinner("Thinking..."):
        completion = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=st.session_state.messages,
        )
    reply = completion.choices[0].message.content
    st.session_state.messages.append({"role": "assistant", "content": reply})
    with st.chat_message("assistant"):
        st.markdown(reply)
