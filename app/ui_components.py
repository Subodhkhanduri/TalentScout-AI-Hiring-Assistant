# app/ui_components.py
import streamlit as st

def render_chat_messages(history):
    for msg in history:
        role = msg.get("role", "assistant")
        text = msg.get("text", "")
        if role == "user":
            st.chat_message("user").write(text)
        else:
            st.chat_message("assistant").write(text)

def chat_input_area(placeholder="Type your message..."):
    return st.chat_input(placeholder)
