import os
import json
import pandas as pd
import streamlit as st


st.set_page_config(page_title="Receive Email", page_icon="📥", layout="wide")
st.title("📥 Receive Email")
st.caption("Select one email record, review details, then click 'Receive' to proceed.")


def load_local_data():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        ui_dir = os.path.dirname(os.path.dirname(current_dir))  # .../ui
        data_path = os.path.join(os.path.dirname(ui_dir), "data", "email_features.json")
        with open(data_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        st.error(f"Failed to load local data: {e}")
        return []


data = load_local_data()
if not data:
    st.warning("No data available")
    st.stop()


colA, colB = st.columns([1, 3])
with colA:
    idx = st.number_input("Index", min_value=0, max_value=len(data)-1, value=0, step=1)
    preview_len = st.slider("Preview length", 40, 400, 160)
    if st.button("Receive Email", type="primary"):
        st.session_state['received_email_index'] = int(idx)
        st.session_state['received_email_item'] = data[int(idx)]
        st.success(f"Received email index {idx}")

with colB:
    item = data[int(idx)]
    st.subheader("Email Content")
    full_text = item.get("email_text", "")
    st.text_area("", full_text[:preview_len] + ("..." if len(full_text) > preview_len else ""), height=240, disabled=True)

st.divider()
st.subheader("Extracted Features")
features = {k: v for k, v in item.items() if k != 'email_text'}
if features:
    st.json(features)
else:
    st.info("No features available for this record")


