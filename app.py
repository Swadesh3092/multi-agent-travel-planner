import streamlit as st
from main import build_itinerary

st.set_page_config(page_title="AI Travel Planner", layout="wide")

# ---- SIDEBAR: define all inputs AND the button ----
st.sidebar.title("Trip settings")

destination = st.sidebar.text_input("Destination", value="Kyoto, Japan")
start_date = st.sidebar.date_input("Start date")
end_date = st.sidebar.date_input("End date")
trip_length_days = (end_date - start_date).days + 1

budget = st.sidebar.selectbox("Budget", ["low", "medium", "high"], index=1)

interests_options = ["culture", "food", "nature", "shopping", "nightlife", "temples"]
selected_interests = st.sidebar.multiselect(
    "Interests", interests_options, default=["culture", "food", "temples"]
)

travel_style = st.sidebar.selectbox(
    "Travel style", ["relaxed", "balanced", "packed", "family"], index=1
)

notes = st.sidebar.text_area("Extra notes / must-see places", value="")

# IMPORTANT: define the button BEFORE you use it
plan_button = st.sidebar.button("Plan my trip ✈️")

# ---- MAIN AREA: now you can use plan_button ----
st.title("Multi-Agent AI Travel Planner")

if plan_button:
    try:
        with st.spinner("Planning your trip..."):
            itinerary_md, research, activities, logistics, weather_report = build_itinerary(
                destination=destination,
                trip_length_days=int(trip_length_days),
                interests=selected_interests,
                budget=budget,
                travel_style=travel_style,
                notes=notes,
            )

        st.subheader("Itinerary")
        st.markdown(itinerary_md)

        with st.expander("Destination research"):
            st.write(research.destination_research)
            for item in research.key_findings:
                st.write(f"- {item}")

        # ...more expanders for weather, activities, logistics...

    except Exception as e:
        st.error("Something went wrong while building the itinerary.")
        st.exception(e)
else:
    st.write("Fill in your trip details in the sidebar and click **Plan my trip**.")