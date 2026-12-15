from datetime import date
from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT = Path(__file__).resolve().parents[2] / "03-railconnect-python"
sys.path.insert(0, str(PROJECT / "src"))

from railconnect.models import DATA_DIR, Passenger
from railconnect.reservation_system import ReservationSystem
from railconnect.validators import matches, passenger_errors

px.defaults.color_discrete_sequence = ["#146C63"]


@st.cache_data
def load_history():
    history = pd.read_csv(DATA_DIR / "bookings_history.csv", dtype={"train": str})
    trains = pd.read_csv(DATA_DIR / "trains.csv", dtype={"number": str})
    history = history.merge(trains, left_on="train", right_on="number", validate="many_to_one")
    history["Route"] = history["source"] + " → " + history["destination"]
    return history


def analytics():
    history = load_history()
    st.caption("Simulated 2025 bookings. Revenue includes confirmed and RAC fares.")
    st.metric("Cancellation rate", f'{history["status"].eq("CANCELLED").mean():.1%}')
    left, right = st.columns(2)
    classes = history["class"].value_counts().rename_axis("Class").reset_index(name="Bookings")
    left.plotly_chart(px.bar(classes, x="Class", y="Bookings", title="Bookings by class"))
    waitlist = (history.assign(waitlisted=history["status"].eq("WL")).groupby("type")["waitlisted"]
                .mean().mul(100).reset_index(name="Waitlisted (%)"))
    right.plotly_chart(px.bar(waitlist, x="type", y="Waitlisted (%)", title="Waitlist rate by train type",
                              labels={"type": "Train type"}))
    left, right = st.columns(2)
    revenue = (history[history["status"].isin(["CNF", "RAC"])].groupby("Route")["fare"]
               .sum().nlargest(10).reset_index(name="Revenue (INR)"))
    left.plotly_chart(px.bar(revenue, x="Route", y="Revenue (INR)", title="Top 10 routes by revenue"))
    busiest = history["Route"].value_counts().head(10).rename_axis("Route").reset_index(name="Bookings")
    right.plotly_chart(px.bar(busiest, x="Route", y="Bookings", title="Top 10 busiest routes"))
    st.plotly_chart(px.histogram(history, x="booked_days_before_journey", nbins=20,
                                 title="Booking lead time", labels={"booked_days_before_journey": "Days before journey"}))


st.set_page_config(page_title="RailConnect", layout="wide")
st.title("RailConnect — Railway Reservation System")
st.caption("Portfolio simulation · Tickets are stored for this browser session.")
if "railconnect" not in st.session_state:
    st.session_state.railconnect = ReservationSystem(persist=False)
system = st.session_state.railconnect

search, book, pnr, cancel, dashboard, stages = st.tabs(
    ["Search Trains", "Book Ticket", "PNR Status", "Cancel Ticket", "Analytics", "Learning Path"]
)
with search:
    codes = list(system.stations)

    def label(code):
        return f"{system.stations[code].name} ({code})"

    left, middle, right = st.columns(3)
    source = left.selectbox("From station", codes, format_func=label)
    destination = middle.selectbox("To station", codes, index=codes.index("HWH"), format_func=label)
    journey_date = right.date_input("Journey date", min_value=date.today())
    journeys = {j.train.number: j for j in system.search(source, destination, journey_date)}
    if journeys:
        st.dataframe([{"Train": j.train.number, "Name": j.train.name, "Type": j.train.type,
                       "Departure": j.departure, "Arrival": j.arrival, "Arrival date": j.arrival_date,
                       "Distance (km)": j.distance_km} for j in journeys.values()], hide_index=True)
    else:
        st.info("Choose two different stations and a date with a direct service.")

with book:
    if journeys:
        st.write(f"{label(source)} → {label(destination)} · {journey_date:%d %b %Y}")
        number = st.selectbox("Train", list(journeys), format_func=lambda n: f"{n} · {journeys[n].train.name}")
        travel_class = st.selectbox("Class", list(system.inventory[number]))
        available = system.availability(number, source, destination, journey_date, travel_class)
        fare = journeys[number].train.fare(travel_class, journeys[number].distance_km)
        st.caption(f"Fare ₹{fare:,} · " + " · ".join(f"{status} {remaining}" for status, remaining in available.items()))
        left, right = st.columns(2)
        passenger = Passenger(left.text_input("Passenger name").strip(), right.number_input("Age", 1, 120, 25),
                              left.text_input("Indian mobile number").strip(), right.text_input("Email").strip())
        errors = passenger_errors(passenger)
        for field, message in errors.items():
            if getattr(passenger, field):
                st.warning(message)
        if st.button("Book ticket", type="primary", disabled=bool(errors) or not any(available.values())):
            try:
                ticket = system.book(number, source, destination, journey_date, travel_class, passenger)
                st.session_state.railconnect_last_pnr = ticket.pnr
                st.rerun()
            except ValueError as error:
                st.error(str(error))
    else:
        st.info("Select a journey with a direct service in Search Trains.")
    if "railconnect_last_pnr" in st.session_state:
        last = system.pnr_status(st.session_state.railconnect_last_pnr)
        st.success(f"Latest booking · PNR {last.pnr} · {last.status} · ₹{last.ticket.fare:,}")

with pnr:
    query = st.text_input("PNR to look up").strip()
    if st.button("Check status", disabled=not matches("pnr", query)):
        try:
            ticket = system.pnr_status(query)
            st.write(f"PNR {ticket.pnr} · {ticket.status} · Train {ticket.train_number} · "
                     f"{ticket.source} → {ticket.destination} · {ticket.journey_date} · {ticket.travel_class}")
        except ValueError as error:
            st.error(str(error))
    elif query and not matches("pnr", query):
        st.warning("Enter a 10-digit PNR.")

with cancel:
    query = st.text_input("PNR to cancel").strip()
    st.caption("Refunds · WL 100% · RAC 90% · CNF 80% before travel day or 50% on travel day.")
    if st.button("Cancel ticket", disabled=not matches("pnr", query)):
        try:
            ticket = system.cancel(query)
            st.session_state.railconnect_cancelled = ticket.pnr
            st.rerun()
        except ValueError as error:
            st.error(str(error))
    elif query and not matches("pnr", query):
        st.warning("Enter a 10-digit PNR.")

    if "railconnect_cancelled" in st.session_state:
        cancelled = system.pnr_status(st.session_state.railconnect_cancelled)
        st.success(f"PNR {cancelled.pnr} cancelled. Refund ₹{cancelled.refund:,}.")

with dashboard:
    analytics()

with stages:
    for script in sorted((PROJECT / "learning_path").glob("stage*.py")):
        code = script.read_text(encoding="utf-8")
        with st.expander(script.name):
            st.write(code.splitlines()[0].strip('"'))
            st.code(code, language="python")
