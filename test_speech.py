import streamlit as st

from utils.speech_to_text import get_voice_input


st.title("🎤 Speech to Text Test")

text = get_voice_input()

if text:
    st.success("Speech converted to text:")
    st.write(text)