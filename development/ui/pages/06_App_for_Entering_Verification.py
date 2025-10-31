import re
import streamlit as st


st.set_page_config(page_title="App for Entering Verification", page_icon="✅", layout="wide")
st.title("✅ App for Entering Verification")
st.caption("Enter your verification code")


def extract_code_from_text(text: str):
    if not isinstance(text, str):
        return ""
    m = re.search(r"\b(\d{4,8})\b", text)
    return m.group(1) if m else ""


prefill = ""
received = st.session_state.get("received_email_item")
if received:
    prefill = extract_code_from_text(received.get("email_text", ""))

code = st.text_input("Verification code (4-8 digits)", value=prefill, max_chars=8)

if st.button("Submit", type="primary"):
    if not code or not re.fullmatch(r"\d{4,8}", code):
        st.error("Please enter a 4-8 digit numeric code.")
    else:
        st.session_state["verification_code"] = code
        st.success("Verification submitted.")


