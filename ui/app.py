import streamlit as st
import requests
import os

API_URL = os.getenv("API_URL", "http://localhost:8000")

def login():
    st.sidebar.header("Login")
    email = st.sidebar.text_input("Email")
    password = st.sidebar.text_input("Password", type="password")
    if st.sidebar.button("Login"):
        resp = requests.post(f"{API_URL}/auth/login", data={"username": email, "password": password})
        if resp.ok:
            st.session_state["token"] = resp.json()["access_token"]
            st.sidebar.success("Logged in")
        else:
            st.sidebar.error("Login failed")


def get_headers():
    token = st.session_state.get("token")
    if not token:
        return {}
    return {"Authorization": f"Bearer {token}"}


def chat_page():
    st.header("Chat")
    msg = st.text_input("Your message")
    emotion = st.selectbox("Emotion", ["calm", "supportive", "encouraging", "empathetic"])
    if st.button("Send"):
        resp = requests.post(f"{API_URL}/chat", json={"user_message": msg, "emotion": emotion}, headers=get_headers())
        if resp.ok:
            st.write(resp.json())
        else:
            st.error(resp.text)


def patients_page():
    st.header("Patients")
    resp = requests.get(f"{API_URL}/patients", headers=get_headers())
    if resp.ok:
        for p in resp.json():
            st.write(p)
    name = st.text_input("New patient name")
    if st.button("Create patient"):
        resp = requests.post(f"{API_URL}/patients", json={"name": name}, headers=get_headers())
        if resp.ok:
            st.success("Created")
        else:
            st.error(resp.text)


def main():
    login()
    page = st.sidebar.selectbox("Page", ["Chat", "Patients"])
    if page == "Chat":
        chat_page()
    else:
        patients_page()


if __name__ == "__main__":
    main()
