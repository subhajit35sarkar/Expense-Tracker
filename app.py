import streamlit as st
import pandas as pd
from datetime import date
from database import add_expense, update_expense
from database import add_expense, get_expenses
from database import (
    add_expense,
    get_expenses,
    get_total_expense,
    get_total_transactions,
    get_highest_category,
    get_category_summary,
    delete_expense,
    update_expense,
    get_monthly_expenses,
    filter_expenses
)
import matplotlib.pyplot as plt
from database import create_table

create_table()

st.set_page_config(
    page_title="Expense Tracker",
    page_icon="💰",
    layout="centered"
)

st.title("💰 Personal Expense Tracker")

st.subheader("Dashboard")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "💰 Total Expense",
        f"₹{get_total_expense():,.2f}"
    )

with col2:
    st.metric(
        "🧾 Transactions",
        get_total_transactions()
    )

with col3:
    st.metric(
        "🏆 Top Category",
        get_highest_category()
    )

st.divider()

st.write("Track your daily expenses.")

expense_date = st.date_input(
    "Date",
    value=date.today()
)

amount = st.number_input(
    "Amount (₹)",
    min_value=0.0,
    step=1.0
)

category = st.selectbox(
    "Category",
    [
        "Food",
        "Transport",
        "Shopping",
        "Education",
        "Entertainment",
        "Medical",
        "Bills",
        "Others"
    ]
)

description = st.text_input("Description")

if st.button("Add Expense"):

    add_expense(
        str(expense_date),
        category,
        description,
        amount
    )

    st.success("Expense Added Successfully!")

st.divider()

st.subheader("🔍 Search & Filter")

col1, col2 = st.columns(2)

with col1:
    selected_category = st.selectbox(
        "Category",
        [
            "All",
            "Food",
            "Transport",
            "Shopping",
            "Education",
            "Entertainment",
            "Medical",
            "Bills",
            "Others"
        ]
    )

with col2:
    search = st.text_input(
        "Search Description",
        placeholder="Pizza, Uber..."
    )

st.subheader("📋 Expense History")

expenses = filter_expenses(
    selected_category,
    search
)

if expenses:

    df = pd.DataFrame(
        expenses,
        columns=[
            "ID",
            "Date",
            "Category",
            "Description",
            "Amount (₹)"
        ]
    )

    # Format amount nicely
    df["Amount (₹)"] = df["Amount (₹)"].map(lambda x: f"₹ {x:,.2f}")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("🗑️ Delete Expense")

    expense_ids = df["ID"].tolist()

    selected_id = st.selectbox(
        "Select Expense ID",
        expense_ids
    )

    if st.button("Delete Selected Expense"):

        delete_expense(selected_id)

        st.success("Expense Deleted Successfully!")

        st.rerun()

else:

    st.info("No expenses found.")


st.divider()

st.subheader("📥 Export Data")

expenses = get_expenses()

if expenses:

    df = pd.DataFrame(
        expenses,
        columns=[
            "ID",
            "Date",
            "Category",
            "Description",
            "Amount"
        ]
    )

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Expenses as CSV",
        data=csv,
        file_name="expenses.csv",
        mime="text/csv"
    )

else:

    st.info("No expenses available to export.")


st.divider()

st.subheader("📊 Expense Analytics")

summary = get_category_summary()

if summary:

    labels = [row[0] for row in summary]
    amounts = [row[1] for row in summary]

    fig, ax = plt.subplots(figsize=(8, 6))

    wedges, texts, autotexts = ax.pie(
        amounts,
        labels=None,              # Hide labels on the pie
        autopct="%1.1f%%",
        startangle=90,
        pctdistance=0.75,         # Move percentages inward
        explode=[0.03] * len(labels),  # Slightly separate slices
        wedgeprops={"edgecolor": "white", "linewidth": 2}
    )

    # Style percentage text
    for autotext in autotexts:
        autotext.set_fontsize(10)
        autotext.set_fontweight("bold")
        autotext.set_color("white")

    # Put labels in a legend instead
    ax.legend(
        wedges,
        labels,
        title="Categories",
        loc="center left",
        bbox_to_anchor=(1, 0.5)
    )

    ax.set_title("Expense Distribution by Category", fontsize=14, fontweight="bold")

    st.pyplot(fig)

else:
    st.info("No data available for analytics.")


st.divider()

st.subheader("📈 Monthly Expense Trend")

monthly = get_monthly_expenses()

if monthly:

    months = [row[0] for row in monthly]
    amounts = [row[1] for row in monthly]

    fig, ax = plt.subplots(figsize=(8,4))

    ax.plot(
        months,
        amounts,
        marker="o",
        linewidth=2
    )

    ax.set_xlabel("Month")
    ax.set_ylabel("Expense (₹)")
    ax.set_title("Monthly Spending")

    plt.xticks(rotation=45)

    st.pyplot(fig)

else:

    st.info("No monthly data available.")


st.sidebar.header("✏️ Edit Expense")

expenses = get_expenses()

if expenses:

    expense_dict = {
        f"{e[0]} | {e[2]} | ₹{e[4]}": e
        for e in expenses
    }

    selected = st.sidebar.selectbox(
        "Select Expense",
        list(expense_dict.keys())
    )

    expense = expense_dict[selected]

    new_date = st.sidebar.date_input(
        "Date",
        value=pd.to_datetime(expense[1])
    )

    new_category = st.sidebar.selectbox(
        "Category",
        [
            "Food",
            "Transport",
            "Shopping",
            "Education",
            "Entertainment",
            "Medical",
            "Bills",
            "Others"
        ],
        index=[
            "Food",
            "Transport",
            "Shopping",
            "Education",
            "Entertainment",
            "Medical",
            "Bills",
            "Others"
        ].index(expense[2])
    )

    new_description = st.sidebar.text_input(
        "Description",
        value=expense[3]
    )

    new_amount = st.sidebar.number_input(
        "Amount",
        value=float(expense[4])
    )

    if st.sidebar.button("Update"):

        update_expense(
            expense[0],
            str(new_date),
            new_category,
            new_description,
            new_amount
        )

        st.sidebar.success("Expense Updated!")

        st.rerun()