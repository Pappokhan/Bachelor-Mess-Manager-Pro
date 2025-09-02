import streamlit as st
import pandas as pd
import sqlite3
from datetime import date, datetime
import plotly.express as px
import plotly.graph_objects as go

# -------------------- PAGE CONFIG --------------------
st.set_page_config(page_title="Bachelor Mess Manager Pro", layout="wide", initial_sidebar_state="expanded")

# -------------------- STYLES --------------------
st.markdown("""
    <style>
        /* General Styling */
        .main {background-color: #f0f2f6;}
        .stButton>button {
            background-color: #4CAF50;
            color: white;
            border-radius: 8px;
            padding: 10px 20px;
            transition: all 0.3s ease;
        }
        .stButton>button:hover {
            background-color: #45a049;
            box-shadow: 0 2px 4px rgba(0,0,0,0.2);
        }
        .card {
            background-color: white;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            margin-bottom: 20px;
            transition: transform 0.2s;
        }
        .card:hover {
            transform: translateY(-5px);
        }
        .section-title {
            color: #2c3e50;
            font-size: 24px;
            font-weight: bold;
            margin-bottom: 15px;
        }
        .stTextInput>div>input {
            border-radius: 8px;
            border: 1px solid #ddd;
            padding: 10px;
        }
        .stSelectbox>div>div {
            border-radius: 8px;
            border: 1px solid #ddd;
        }
        .metric-card {
            background-color: #ffffff;
            padding: 15px;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            text-align: center;
        }
        .metric-title {
            color: #7f8c8d;
            font-size: 14px;
            margin-bottom: 5px;
        }
        .metric-value {
            color: #2c3e50;
            font-size: 24px;
            font-weight: bold;
        }
        .success-message {
            background-color: #e6f4ea;
            color: #2c3e50;
            padding: 10px;
            border-radius: 8px;
            border-left: 4px solid #4CAF50;
        }
        .warning-message {
            background-color: #fef9e7;
            color: #2c3e50;
            padding: 10px;
            border-radius: 8px;
            border-left: 4px solid #f1c40f;
        }
    </style>
""", unsafe_allow_html=True)

# -------------------- DATABASE --------------------
conn = sqlite3.connect("mess_manager.db", check_same_thread=False)
c = conn.cursor()

# Enable foreign key support
c.execute("PRAGMA foreign_keys = ON")

c.execute("""CREATE TABLE IF NOT EXISTS members (
                name TEXT PRIMARY KEY
            )""")
c.execute("""CREATE TABLE IF NOT EXISTS deposits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                amount REAL,
                FOREIGN KEY(name) REFERENCES members(name) ON DELETE CASCADE
            )""")
c.execute("""CREATE TABLE IF NOT EXISTS meals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                name TEXT,
                meals INTEGER,
                FOREIGN KEY(name) REFERENCES members(name) ON DELETE CASCADE
            )""")
c.execute("""CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT,
                details TEXT,
                timestamp TEXT
            )""")
conn.commit()


def run_query(query, params=(), fetch=False):
    c.execute(query, params)
    conn.commit()
    return c.fetchall() if fetch else None


def log_history(action, details):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    run_query("INSERT INTO history (action, details, timestamp) VALUES (?, ?, ?)",
              (action, details, timestamp))


# -------------------- DB Helpers --------------------
def add_member(name):
    run_query("INSERT OR IGNORE INTO members (name) VALUES (?)", (name,))
    log_history("Add Member", f"Member '{name}' added")


def delete_member(name):
    run_query("DELETE FROM members WHERE name=?", (name,))
    log_history("Delete Member", f"Member '{name}' and all records deleted")


def get_members():
    return [row[0] for row in run_query("SELECT name FROM members", fetch=True)]


def add_deposit(name, amount):
    run_query("INSERT INTO deposits (name, amount) VALUES (?, ?)", (name, amount))
    log_history("Add Deposit", f"Deposit {amount} added for '{name}'")


def update_deposit(record_id, amount):
    run_query("UPDATE deposits SET amount=? WHERE id=?", (amount, record_id))
    log_history("Update Deposit", f"Deposit ID {record_id} updated to {amount}")


def delete_deposit(record_id):
    run_query("DELETE FROM deposits WHERE id=?", (record_id,))
    log_history("Delete Deposit", f"Deposit ID {record_id} deleted")


def get_deposits():
    return pd.read_sql("SELECT * FROM deposits", conn)


def add_meal(date, name, meals):
    run_query("INSERT INTO meals (date, name, meals) VALUES (?, ?, ?)", (date, name, meals))
    log_history("Add Meal", f"{meals} meals added for '{name}' on {date}")


def update_meal(record_id, meals):
    run_query("UPDATE meals SET meals=? WHERE id=?", (meals, record_id))
    log_history("Update Meal", f"Meal ID {record_id} updated to {meals}")


def delete_meal(record_id):
    run_query("DELETE FROM meals WHERE id=?", (record_id,))
    log_history("Delete Meal", f"Meal ID {record_id} deleted")


def get_meals():
    return pd.read_sql("SELECT * FROM meals", conn)


def get_history():
    return pd.read_sql("SELECT * FROM history ORDER BY timestamp DESC", conn)


# -------------------- SIDEBAR NAV --------------------
st.sidebar.markdown("""
    <div style='text-align: center;'>
        <h2 style='color: #4CAF50;'>🍽️ Mess Manager</h2>
        <p style='color: #7f8c8d;'>Manage your mess with ease</p>
    </div>
""", unsafe_allow_html=True)
page = st.sidebar.radio("Navigate", ["👥 Members", "💰 Deposits", "🍛 Meals", "📊 Dashboard", "📥 Reports", "📜 History"],
                        label_visibility="collapsed")

# -------------------- MAIN HEADER --------------------
st.markdown("""
    <div style='text-align: center; padding: 20px; background-color: #4CAF50; color: white; border-radius: 12px;'>
        <h1>🍽️ Bachelor Mess Manager Pro</h1>
        <p style='font-size: 16px;'>Streamline your mess management with a modern, intuitive interface</p>
    </div>
""", unsafe_allow_html=True)

# -------------------- MEMBERS --------------------
if page == "👥 Members":
    st.markdown("<div class='section-title'>👥 Manage Members</div>", unsafe_allow_html=True)
    with st.container():
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        col1, col2 = st.columns([2, 2])

        with col1:
            new_member = st.text_input("Enter new member name", placeholder="e.g., John Doe")
            if st.button("➕ Add Member"):
                if new_member:
                    add_member(new_member)
                    st.markdown(f"<div class='success-message'>✅ {new_member} added successfully!</div>",
                                unsafe_allow_html=True)
                    st.balloons()

        with col2:
            members = get_members()
            if members:
                member_to_delete = st.selectbox("Delete Member", ["None"] + members, help="Select a member to remove")
                if st.button("🗑️ Delete Member"):
                    if member_to_delete != "None":
                        delete_member(member_to_delete)
                        st.markdown(
                            f"<div class='warning-message'>🗑️ {member_to_delete} removed with all records</div>",
                            unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div class='section-title'>Current Members</div>", unsafe_allow_html=True)
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        members_df = pd.DataFrame(get_members(), columns=["Members"])
        st.dataframe(members_df, use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

# -------------------- DEPOSITS --------------------
elif page == "💰 Deposits":
    st.markdown("<div class='section-title'>💰 Manage Deposits</div>", unsafe_allow_html=True)
    members = get_members()
    if members:
        with st.container():
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            with st.form("deposit_form", clear_on_submit=True):
                dep_col1, dep_col2 = st.columns([2, 2])
                deposit_name = dep_col1.selectbox("Member", members, help="Select a member")
                deposit_amount = dep_col2.number_input("Amount", min_value=0.0, step=50.0, placeholder="e.g., 500.0")
                submit = st.form_submit_button("➕ Add Deposit")
                if submit and deposit_amount > 0:
                    add_deposit(deposit_name, deposit_amount)
                    st.markdown(f"<div class='success-message'>💰 {deposit_amount} added for {deposit_name}</div>",
                                unsafe_allow_html=True)
                    st.balloons()
            st.markdown("</div>", unsafe_allow_html=True)

    deposits_df = get_deposits()
    if not deposits_df.empty:
        st.markdown("<div class='section-title'>All Deposits</div>", unsafe_allow_html=True)
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.dataframe(deposits_df, use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

        with st.expander("✏️ Edit/Delete Deposit", expanded=False):
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            deposit_id = st.selectbox("Select Deposit ID", deposits_df["id"], help="Choose a deposit to edit or delete")
            new_amount = st.number_input("New Amount", min_value=0.0, step=50.0, key="update_dep")
            colU, colD = st.columns(2)
            if colU.button("✏️ Update Deposit"):
                update_deposit(deposit_id, new_amount)
                st.markdown("<div class='success-message'>✅ Deposit updated</div>", unsafe_allow_html=True)
            if colD.button("🗑️ Delete Deposit"):
                delete_deposit(deposit_id)
                st.markdown("<div class='warning-message'>🗑️ Deposit deleted</div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

# -------------------- MEALS --------------------
elif page == "🍛 Meals":
    st.markdown("<div class='section-title'>🍛 Manage Meals</div>", unsafe_allow_html=True)
    members = get_members()
    if members:
        with st.container():
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            with st.form("meal_form", clear_on_submit=True):
                meal_col1, meal_col2, meal_col3 = st.columns([2, 2, 2])
                meal_date = meal_col1.date_input("Date", value=date.today(), help="Select the meal date")
                meal_member = meal_col2.selectbox("Member", members, help="Select a member")
                meals_count = meal_col3.number_input("Meals", min_value=0, step=1, placeholder="e.g., 2")
                submit_meal = st.form_submit_button("➕ Add Meal")
                if submit_meal and meals_count > 0:
                    add_meal(meal_date, meal_member, meals_count)
                    st.markdown(f"<div class='success-message'>🍛 {meals_count} meal(s) added for {meal_member}</div>",
                                unsafe_allow_html=True)
                    st.balloons()
            st.markdown("</div>", unsafe_allow_html=True)

    meals_df = get_meals()
    if not meals_df.empty:
        st.markdown("<div class='section-title'>All Meals</div>", unsafe_allow_html=True)
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.dataframe(meals_df, use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

        with st.expander("✏️ Edit/Delete Meal", expanded=False):
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            meal_id = st.selectbox("Select Meal ID", meals_df["id"], help="Choose a meal to edit or delete")
            new_meals = st.number_input("New Meals Count", min_value=0, step=1, key="update_meal")
            colU, colD = st.columns(2)
            if colU.button("✏️ Update Meal"):
                update_meal(meal_id, new_meals)
                st.markdown("<div class='success-message'>✅ Meal updated</div>", unsafe_allow_html=True)
            if colD.button("🗑️ Delete Meal"):
                delete_meal(meal_id)
                st.markdown("<div class='warning-message'>🗑️ Meal deleted</div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

# -------------------- DASHBOARD --------------------
elif page == "📊 Dashboard":
    st.markdown("<div class='section-title'>📊 Dashboard</div>", unsafe_allow_html=True)
    deposits_df = get_deposits()
    meals_df = get_meals()

    total_meals = meals_df["meals"].sum() if not meals_df.empty else 0
    total_deposit = deposits_df["amount"].sum() if not deposits_df.empty else 0
    meal_rate = total_deposit / total_meals if total_meals > 0 else 0

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            "<div class='metric-card'><div class='metric-title'>Total Meals</div><div class='metric-value'>{}</div></div>".format(
                total_meals), unsafe_allow_html=True)
    with c2:
        st.markdown(
            "<div class='metric-card'><div class='metric-title'>Total Deposit</div><div class='metric-value'>৳{:.2f}</div></div>".format(
                total_deposit), unsafe_allow_html=True)
    with c3:
        st.markdown(
            "<div class='metric-card'><div class='metric-title'>Meal Rate</div><div class='metric-value'>৳{:.2f}</div></div>".format(
                meal_rate), unsafe_allow_html=True)

    if not deposits_df.empty and not meals_df.empty:
        meals_per_person = meals_df.groupby("name")["meals"].sum()
        deposit_per_person = deposits_df.groupby("name")["amount"].sum()
        summary = pd.DataFrame({"Meals": meals_per_person})
        summary["Deposit"] = deposit_per_person
        summary["Cost"] = summary["Meals"] * meal_rate
        summary["Balance"] = summary["Deposit"] - summary["Cost"]

        st.markdown("<div class='section-title'>👤 Member-Wise Balance</div>", unsafe_allow_html=True)
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.dataframe(summary.fillna(0), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div class='section-title'>📈 Visual Analytics</div>", unsafe_allow_html=True)
        summary = summary.reset_index()

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            fig1 = px.bar(summary, x="name", y=["Deposit", "Cost"], barmode="group",
                          title="Deposits vs Cost", color_discrete_map={"Deposit": "#4CAF50", "Cost": "#e74c3c"})
            st.plotly_chart(fig1, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with col2:
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            fig2 = px.pie(summary, names="name", values="Balance", title="Balance Distribution",
                          color_discrete_sequence=px.colors.qualitative.Pastel)
            st.plotly_chart(fig2, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        # Additional Chart: Meals Over Time
        if not meals_df.empty:
            st.markdown("<div class='section-title'>📅 Meals Trend Over Time</div>", unsafe_allow_html=True)
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            meals_df['date'] = pd.to_datetime(meals_df['date'])
            meals_trend = meals_df.groupby(['date', 'name'])['meals'].sum().reset_index()
            fig3 = px.line(meals_trend, x='date', y='meals', color='name', title="Meals Per Day",
                           color_discrete_sequence=px.colors.qualitative.Bold)
            st.plotly_chart(fig3, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

# -------------------- REPORTS --------------------
elif page == "📥 Reports":
    st.markdown("<div class='section-title'>📥 Export Reports</div>", unsafe_allow_html=True)
    with st.container():
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        deposits_df = get_deposits()
        meals_df = get_meals()

        col1, col2 = st.columns(2)
        with col1:
            if not deposits_df.empty:
                st.download_button("⬇️ Download Deposits CSV", deposits_df.to_csv(index=False).encode("utf-8"),
                                   "deposits.csv", "text/csv")
        with col2:
            if not meals_df.empty:
                st.download_button("⬇️ Download Meals CSV", meals_df.to_csv(index=False).encode("utf-8"),
                                   "meals.csv", "text/csv")
        st.markdown("</div>", unsafe_allow_html=True)

# -------------------- HISTORY --------------------
elif page == "📜 History":
    st.markdown("<div class='section-title'>📜 History (All Actions)</div>", unsafe_allow_html=True)
    history_df = get_history()
    if not history_df.empty:
        with st.container():
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            # Add Filter Options
            col1, col2 = st.columns([2, 2])
            action_filter = col1.selectbox("Filter by Action", ["All"] + list(history_df["action"].unique()))
            date_filter = col2.date_input("Filter by Date", value=None, help="Select a date to filter history")

            filtered_history = history_df
            if action_filter != "All":
                filtered_history = filtered_history[filtered_history["action"] == action_filter]
            if date_filter:
                filtered_history = filtered_history[
                    pd.to_datetime(filtered_history["timestamp"]).dt.date == date_filter]

            st.dataframe(filtered_history, use_container_width=True, hide_index=True)
            st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div class='warning-message'>ℹ️ No history yet.</div>", unsafe_allow_html=True)