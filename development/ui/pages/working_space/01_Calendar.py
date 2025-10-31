import os
import json
import pandas as pd
import altair as alt
import streamlit as st
from datetime import datetime as _dt


st.set_page_config(page_title="Calendar", page_icon="🗓️", layout="wide")
st.title("🗓️ Calendar")
st.caption("Create events and visualize them on a timeline")


def calendar_path():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    ui_dir = os.path.dirname(os.path.dirname(current_dir))  # .../ui
    # New location: development/data/calendar/events.json
    return os.path.join(os.path.dirname(ui_dir), "data", "calendar", "events.json")


def load_events():
    path = calendar_path()
    try:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        # Backward compatibility: migrate from old path if present
        current_dir = os.path.dirname(os.path.abspath(__file__))
        ui_dir = os.path.dirname(os.path.dirname(current_dir))
        old_path = os.path.join(os.path.dirname(ui_dir), "data", "calendar.json")
        if os.path.exists(old_path):
            with open(old_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as wf:
                json.dump(data, wf, ensure_ascii=False, indent=2)
            return data
    except Exception as e:
        st.error(f"Failed to load calendar: {e}")
    return []


def save_events(events):
    path = calendar_path()
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(events, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        st.error(f"Failed to save calendar: {e}")
        return False


if "calendar_events" not in st.session_state:
    st.session_state.calendar_events = load_events()

with st.form("new_event_form", clear_on_submit=True):
    st.subheader("➕ Create Event")
    colA, colB = st.columns(2)
    with colA:
        title = st.text_input("Title", max_chars=120)
        start_date = st.date_input("Start date")
        start_time = st.time_input("Start time", value=None, key="start_time")
    with colB:
        description = st.text_input("Description", value="")
        end_date = st.date_input("End date")
        end_time = st.time_input("End time", value=None, key="end_time")

    colC, colD = st.columns([1,3])
    with colC:
        location = st.text_input("Location", value="")
    with colD:
        label = st.selectbox("Label", ["meeting", "appointment", "deadline", "reminder", "other"], index=0)

    submitted = st.form_submit_button("Add Event", type="primary")
    if submitted:
        if not title:
            st.warning("Title is required")
        else:
            try:
                start_iso = _dt.combine(start_date, start_time or _dt.min.time()).isoformat()
                end_iso = _dt.combine(end_date, end_time or _dt.min.time()).isoformat()
            except Exception:
                start_iso, end_iso = str(start_date), str(end_date)

            new_event = {
                "title": title,
                "start": start_iso,
                "end": end_iso,
                "description": description,
                "location": location,
                "label": label
            }
            st.session_state.calendar_events.append(new_event)
            if save_events(st.session_state.calendar_events):
                st.success("Event added")

st.divider()
st.subheader("📅 Timeline")

events = st.session_state.calendar_events
if events:
    try:
        dfc = pd.DataFrame(events)
        dfc["start"] = pd.to_datetime(dfc["start"], errors="coerce")
        dfc["end"] = pd.to_datetime(dfc["end"], errors="coerce")

        colF1, colF2 = st.columns(2)
        with colF1:
            start_filter = st.date_input("Filter start", value=dfc["start"].min().date())
        with colF2:
            end_filter = st.date_input("Filter end", value=dfc["end"].max().date())

        mask = (dfc["start"].dt.date >= start_filter) & (dfc["end"].dt.date <= end_filter)
        dfv = dfc[mask].copy()

        if not dfv.empty:
            base = alt.Chart(dfv).encode(
                y=alt.Y("title:N", sort=None),
                color=alt.Color("label:N")
            )
            chart = base.mark_bar().encode(
                x=alt.X("start:T", title="Start"),
                x2=alt.X2("end:T")
            ).properties(height=300)
            st.altair_chart(chart, use_container_width=True)

            with st.expander("Event data"):
                show_df = dfv[["title", "start", "end", "label", "location", "description"]]
                st.dataframe(show_df, use_container_width=True)
        else:
            st.info("No events in selected range")
    except Exception as e:
        st.error(f"Render timeline failed: {e}")
else:
    st.info("No events yet. Use the form above to add one.")


