import streamlit as st
import pandas as pd
from datetime import datetime, timedelta, time
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import re
import dns.resolver
from apscheduler.schedulers.background import BackgroundScheduler

# -------------------- Scheduler Setup --------------------
scheduler = BackgroundScheduler()
scheduler.start()

def send_reminder_email(user_email, plant, date, time_str):
    """Send reminder email for specific plant/date/time"""
    try:
        sender_email = "plantwateringremainder@gmail.com"        # replace with your email
        sender_password = "kmro aehb urgw dafk"       # Gmail app password

        message = MIMEText(f"🌿 Reminder: Now it's time to pour water for {plant} on {date} at {time_str}.")
        message['Subject'] = "Plant Watering Reminder"
        message['From'] = sender_email
        message['To'] = user_email

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, user_email, message.as_string())
        print(f"Reminder sent for {plant} at {date} {time_str} to {user_email}")
    except Exception as e:
        print(f"Error sending email: {e}")

# -------------------- Email Validation --------------------
def is_valid_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None

def domain_exists(email):
    try:
        domain = email.split('@')[1]
        records = dns.resolver.resolve(domain, 'MX')
        return len(records) > 0
    except Exception:
        return False

# -------------------- Streamlit Page Setup --------------------
st.set_page_config(page_title="Plant Watering Reminder", layout="wide")
st.title("🌿 Plant Watering Reminder")
st.write("Select plants, dates, times, add reminders, send full schedule, and get automatic watering emails.")

# -------------------- Session State --------------------
if "watering_schedule" not in st.session_state:
    st.session_state["watering_schedule"] = pd.DataFrame(columns=["Plant", "Date", "Time", "Water Quantity"])
if "selected_plant" not in st.session_state:
    st.session_state["selected_plant"] = "Select a plant"
if "selected_dates" not in st.session_state:
    st.session_state["selected_dates"] = []
if "watering_times" not in st.session_state:
    st.session_state["watering_times"] = []

# -------------------- Plant Data --------------------
plants_data = {
    "Aloe Vera": {"times_per_week": 0.5},
    "Peace Lily": {"times_per_week": 2},
    "Snake Plant (Sansevieria)": {"times_per_week": 0.5},
    "Spider Plant (Chlorophytum)": {"times_per_week": 1},
    "Money Plant (Pothos)": {"times_per_week": 1.5}
}

plants_data_ = {
    "Aloe Vera": {
        "schedule": {
            "💦 How Many Times/Week": ["0.5 times/week (≈ once every 2 weeks)"],
            "🧴 Water Quantity (Litres per Time)": ["0.1 L (100 ml)"],
            "🌤 Total Water per Week (Approx.)": ["0.05 L/week (50 ml)"]
        },
        "adjustments": [
            "Temperature < 16°C → reduce watering, keep indoors.",
            "Temperature > 30°C → increase frequency slightly but avoid sunburn.",
            "Humidity high → allow soil to dry completely before next watering."
        ]
    },
    "Peace Lily": {
        "schedule": {
            "💦 How Many Times/Week": ["2 times/week"],
            "🧴 Water Quantity (Litres per Time)": ["0.2 L (200 ml)"],
            "🌤 Total Water per Week (Approx.)": ["0.4 L/week"]
        },
        "adjustments": [
            "Temperature < 18°C → reduce watering frequency.",
            "High humidity → maintain normal watering.",
            "Low humidity → mist leaves occasionally."
        ]
    },
    "Snake Plant (Sansevieria)": {
        "schedule": {
            "💦 How Many Times/Week": ["0.5 times/week (≈ once every 2 weeks)"],
            "🧴 Water Quantity (Litres per Time)": ["0.1 L (100 ml)"],
            "🌤 Total Water per Week (Approx.)": ["0.05 L/week (50 ml)"]
        },
        "adjustments": [
            "Water sparingly in winter or cold conditions.",
            "High temperatures → may water slightly more often."
        ]
    },
    "Spider Plant (Chlorophytum)": {
        "schedule": {
            "💦 How Many Times/Week": ["1–2 times/week"],
            "🧴 Water Quantity (Litres per Time)": ["0.15 L (150 ml)"],
            "🌤 Total Water per Week (Approx.)": ["0.2 L/week (200 ml)"]
        },
        "adjustments": [
            "Temperature extremes → reduce watering.",
            "Low humidity → occasional misting recommended."
        ]
    },
    "Money Plant (Pothos)": {
        "schedule": {
            "💦 How Many Times/Week": ["1–2 times/week"],
            "🧴 Water Quantity (Litres per Time)": ["0.15–0.2 L (150–200 ml)"],
            "🌤 Total Water per Week (Approx.)": ["0.25–0.3 L/week"]
        },
        "adjustments": [
            "Hot, dry conditions → water more frequently.",
            "Cool or rainy → reduce watering."
        ]
    }
}

# -------------------- Plant Selection --------------------
plant_names = ["Select a plant"] + list(plants_data.keys())
selected_plant = st.selectbox("🌱 Select a plant:", plant_names, index=plant_names.index(st.session_state.selected_plant))

if selected_plant != "Select a plant":
    st.session_state.selected_plant = selected_plant
    frequency = plants_data[selected_plant]["times_per_week"]
    days_needed = 1 if frequency < 1 else int(round(frequency))
    st.info(f"💡 {selected_plant} needs watering {days_needed} time(s) per week.")

    plant_info = plants_data_[selected_plant]
    with st.container():
        st.markdown(f"### 🌿 {selected_plant} Care Schedule")
        df = pd.DataFrame(plant_info["schedule"])
        st.table(df)

        st.markdown("**💡 Adjustment Notes:**")
        for note in plant_info["adjustments"]:
            st.markdown(f"- {note}")

    # -------------------- Select Dates --------------------
    st.markdown(f"### 📅 Select {days_needed} date(s) this week for watering:")
    today = datetime.today()
    start_of_week = today - timedelta(days=today.weekday())
    week_dates = [start_of_week + timedelta(days=i) for i in range(7)]
    week_dates_str = [d.strftime("%A, %d %b %Y") for d in week_dates]

    selected_dates = st.multiselect(
        f"Select exactly {days_needed} date(s):",
        options=week_dates_str,
        default=st.session_state.selected_dates
    )
    st.session_state.selected_dates = selected_dates

    if len(selected_dates) > days_needed:
        st.warning(f"⚠️ You can only select {days_needed} date(s) for this plant.")
    elif len(selected_dates) < days_needed:
        st.info(f"Select {days_needed} date(s) for full coverage.")

    # -------------------- Select Times --------------------
    watering_times = []
    if selected_dates and len(selected_dates) <= days_needed:
        st.markdown("### ⏰ Select watering time for each date:")
        for i, date_str in enumerate(selected_dates):
            default_time = st.session_state.watering_times[i] if i < len(st.session_state.watering_times) else time(9, 0)
            t = st.time_input(f"Time for {date_str}:", value=default_time, key=f"time_{selected_plant}_{i}")
            watering_times.append(t.strftime("%H:%M"))
    st.session_state.watering_times = watering_times

    # -------------------- Add Reminder to Schedule --------------------
    if st.button("✅ Add Reminder to Schedule"):
        if len(selected_dates) != days_needed:
            st.error(f"Please select exactly {days_needed} date(s) to add reminder.")
        else:
            water_qty = plant_info["schedule"]["🧴 Water Quantity (Litres per Time)"][0]
            for date, wtime in zip(selected_dates, watering_times):
                st.session_state["watering_schedule"] = pd.concat(
                    [st.session_state["watering_schedule"],
                     pd.DataFrame([{
                         "Plant": selected_plant,
                         "Date": date,
                         "Time": wtime,
                         "Water Quantity": water_qty
                     }])],
                    ignore_index=True
                )
            st.success("Reminder added to schedule!")

            # Reset selections
            st.session_state.selected_plant = "Select a plant"
            st.session_state.selected_dates = []
            st.session_state.watering_times = []

# -------------------- Display Current Schedule --------------------
if not st.session_state["watering_schedule"].empty:
    st.markdown("### 📋 Current Watering Schedule")
    st.table(st.session_state["watering_schedule"])

    # -------------------- User Email Input --------------------
    user_email = st.text_input("📧 Enter your email to send full schedule and get automatic reminders:")

    if st.button("📨 Send Full Schedule and Schedule Reminders"):
        if not user_email:
            st.error("Please enter an email address.")
        elif not is_valid_email(user_email):
            st.error("⚠️ Invalid email format!")
        elif not domain_exists(user_email):
            st.error("⚠️ The email domain cannot receive emails (MX record not found).")
        else:
            try:
                # 1️⃣ Send full schedule immediately
                sender_email = "plantwateringremainder@gmail.com"
                sender_password = "kmro aehb urgw dafk"

                message = MIMEMultipart("alternative")
                message['Subject'] = "🌿 Your Full Plant Watering Schedule"
                message['From'] = sender_email
                message['To'] = user_email

                html_table = st.session_state["watering_schedule"].to_html(index=False)
                html_content = f"""
                <html>
                <body>
                <p>Hello! Here is your full watering schedule so far:</p>
                {html_table}
                </body>
                </html>
                """
                message.attach(MIMEText(html_content, "html"))

                with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                    server.login(sender_email, sender_password)
                    server.sendmail(sender_email, user_email, message.as_string())

                st.success("✅ Full schedule sent successfully!")

                # 2️⃣ Schedule automatic email reminders
                for idx, row in st.session_state["watering_schedule"].iterrows():
                    plant = row['Plant']
                    date_str = row['Date']
                    time_str = row['Time']
                    reminder_datetime = datetime.strptime(f"{date_str} {time_str}", "%A, %d %b %Y %H:%M")
                    if reminder_datetime > datetime.now():
                        scheduler.add_job(send_reminder_email, 'date', run_date=reminder_datetime,
                                          args=[user_email, plant, date_str, time_str])
                st.info("⏰ Automatic reminders scheduled for selected date(s) and time(s).")

            except Exception as e:
                st.error(f"Error sending email: {e}")
