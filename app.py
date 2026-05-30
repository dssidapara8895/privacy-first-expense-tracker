from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.analytics.metrics import (
    calculate_total_spending,
    spending_by_category,
    top_merchants,
)
from src.categorize.rules import categorize_transaction
from src.forecasts.predictor import estimate_next_month_spending
from src.merchants.resolver import normalize_merchant_name
from src.parsing.pdf_parser import load_sample_transactions, parse_pdf_statement
from src.storage.database import create_transactions_table, save_transactions

st.set_page_config(
    page_title="Privacy-First Expense Tracker",
    page_icon="💳",
    layout="wide",
)

st.title("Privacy-First Expense Tracker")
st.write("Upload, clean, categorize, and analyze spending data locally.")

st.info(
    "Workflow: upload CSV → clean merchant names → categorize expenses → "
    "store locally in SQLite → analyze spending with charts and filters."
)

create_transactions_table()

st.sidebar.header("Upload Data")

st.sidebar.info(
    "Privacy note: uploaded files are processed locally and saved only to the local SQLite database."
)

uploaded_file = st.sidebar.file_uploader(
    "Upload a CSV or PDF file",
    type=["csv", "pdf"],
)

if uploaded_file is not None:
    if uploaded_file.name.lower().endswith(".csv"):
        df = pd.read_csv(uploaded_file)
        st.sidebar.success("CSV uploaded successfully.")

    elif uploaded_file.name.lower().endswith(".pdf"):
        upload_dir = Path("data/raw")
        upload_dir.mkdir(parents=True, exist_ok=True)

        pdf_path = upload_dir / "uploaded_statement.pdf"

        with open(pdf_path, "wb") as file:
            file.write(uploaded_file.getbuffer())

        df = parse_pdf_statement(str(pdf_path))
        st.sidebar.success("PDF uploaded and parsed successfully.")

    else:
        st.error("Unsupported file type.")
        st.stop()

else:
    sample_file_path = "data/sample/sample_transactions.csv"
    df = load_sample_transactions(sample_file_path)
    st.sidebar.info("Using sample transaction data.")

required_columns = ["date", "merchant", "amount"]
missing_columns = [column for column in required_columns if column not in df.columns]

if missing_columns:
    st.error(
        "No valid transaction rows were found. "
        "Your file must include transaction-level data with date, merchant, and amount. "
        "Some statement PDFs only contain summary information and cannot be used for expense tracking."
    )
    st.stop()

df["date"] = pd.to_datetime(df["date"], errors="coerce")
df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

df = df.dropna(subset=["date", "merchant", "amount"])

if df.empty:
    st.error(
        "No valid transactions were found after cleaning. "
        "Please upload a CSV or PDF statement that contains transaction rows."
    )
    st.stop()

df["merchant"] = df["merchant"].apply(normalize_merchant_name)
df["category"] = df["merchant"].apply(categorize_transaction)

needs_categories = ["Groceries", "Transportation"]

df["expense_type"] = df["category"].apply(
    lambda category: "Need" if category in needs_categories else "Want"
)

df["month"] = df["date"].dt.to_period("M").astype(str)

st.sidebar.header("Filters")

if st.sidebar.button("Reset Filters"):
    st.session_state["category_filter"] = "All"
    st.session_state["expense_type_filter"] = "All"

category_options = ["All"] + sorted(df["category"].unique().tolist())
selected_category = st.sidebar.selectbox(
    "Filter by Category",
    category_options,
    key="category_filter",
)

expense_type_options = ["All"] + sorted(df["expense_type"].unique().tolist())
selected_expense_type = st.sidebar.selectbox(
    "Filter by Expense Type",
    expense_type_options,
    key="expense_type_filter",
)

filtered_df = df.copy()

if selected_category != "All":
    filtered_df = filtered_df[filtered_df["category"] == selected_category]

if selected_expense_type != "All":
    filtered_df = filtered_df[filtered_df["expense_type"] == selected_expense_type]

st.subheader("Transactions")

edited_df = st.data_editor(
    filtered_df,
    use_container_width=True,
    num_rows="dynamic",
    column_config={
        "category": st.column_config.SelectboxColumn(
            "category",
            options=[
                "Dining",
                "Groceries",
                "Transportation",
                "Subscriptions",
                "Utilities",
                "Shopping",
                "Other",
            ],
        ),
        "expense_type": st.column_config.SelectboxColumn(
            "expense_type",
            options=["Need", "Want"],
        ),
    },
)

filtered_df = edited_df

save_transactions(filtered_df)
st.success("Reviewed transactions saved to local SQLite database.")

if filtered_df.empty:
    st.warning("No transactions match the selected filters.")
    st.stop()

total_spending = calculate_total_spending(filtered_df)
estimated_next_month = estimate_next_month_spending(filtered_df)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Spending", f"${total_spending:,.2f}")

with col2:
    st.metric("Estimated Next Month Spending", f"${estimated_next_month:,.2f}")

with col3:
    st.metric("Transaction Count", len(filtered_df))

st.subheader("Spending by Category")

category_df = spending_by_category(filtered_df)

category_chart = px.bar(
    category_df,
    x="category",
    y="amount",
    text="amount",
    title="Spending by Category",
)

category_chart.update_traces(texttemplate="$%{text:.2f}", textposition="outside")
category_chart.update_layout(
    xaxis_title="Category",
    yaxis_title="Amount ($)",
)

st.plotly_chart(category_chart, use_container_width=True)

st.subheader("Category Summary")
st.dataframe(category_df, use_container_width=True)

st.subheader("Needs vs Wants")

needs_wants_df = (
    filtered_df.groupby("expense_type", as_index=False)["amount"]
    .sum()
    .sort_values("amount", ascending=False)
)

needs_wants_chart = px.pie(
    needs_wants_df,
    names="expense_type",
    values="amount",
    title="Needs vs Wants Breakdown",
)

st.plotly_chart(needs_wants_chart, use_container_width=True)
st.dataframe(needs_wants_df, use_container_width=True)

st.subheader("Monthly Spending Trend")

monthly_df = (
    filtered_df.groupby("month", as_index=False)["amount"].sum().sort_values("month")
)

monthly_chart = px.line(
    monthly_df,
    x="month",
    y="amount",
    markers=True,
    title="Monthly Spending Trend",
)

monthly_chart.update_layout(
    xaxis_title="Month",
    yaxis_title="Amount ($)",
)

st.plotly_chart(monthly_chart, use_container_width=True)
st.dataframe(monthly_df, use_container_width=True)

st.subheader("Top Merchants")

merchant_df = top_merchants(filtered_df)

merchant_chart = px.bar(
    merchant_df,
    x="merchant",
    y="amount",
    text="amount",
    title="Top Merchants",
)

merchant_chart.update_traces(texttemplate="$%{text:.2f}", textposition="outside")
merchant_chart.update_layout(
    xaxis_title="Merchant",
    yaxis_title="Amount ($)",
)

st.plotly_chart(merchant_chart, use_container_width=True)

st.subheader("Merchant Summary")
st.dataframe(merchant_df, use_container_width=True)

st.subheader("Download Cleaned Data")

csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Cleaned CSV",
    data=csv_data,
    file_name="cleaned_transactions.csv",
    mime="text/csv",
)

st.divider()

st.subheader("About This Project")

st.write(
    "This project is a privacy-first expense tracking application built with "
    "Python, Streamlit, Pandas, SQLite, Plotly, and pdfplumber. It allows users "
    "to upload transaction data, clean merchant names, categorize expenses, "
    "review transactions, and analyze spending patterns without connecting a bank account."
)
