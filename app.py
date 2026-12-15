from analytics import category_chart, monthly_chart, get_insights

import streamlit as st
import pandas as pd
from datetime import datetime, date


from database import create_table, add_expense, get_all_expenses

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)
from database import (
    create_table,
    add_expense,
    get_all_expenses,
    update_expense,
    delete_expense,
    create_budget_table,
    set_budget,
    get_budget
)

# Create database tables
create_table()
create_budget_table()

st.title("💰 Smart Expense Tracker")
st.write("Manage your daily expenses easily.")
# Navigation
st.sidebar.title("💰 Smart Expense Tracker")
st.sidebar.caption("Personal Finance Management")
st.sidebar.divider()
st.sidebar.subheader("Navigation")

#Daily Summary
menu = st.sidebar.selectbox(
    "Select Menu",
    [
        "Dashboard",
        "Add Expense",
        "Expense History",
        "Budget Management",
        "Analytics",
        "Monthly Reports",
        "Daily Summary",
        "Spending Recommendations",
        "Bank Statement Import"
    ]
)
# Fetch expenses
expenses = get_all_expenses()

df = pd.DataFrame(
    expenses,
    columns=["ID", "Amount", "Category", "Date", "Description"]
)

# Dashboard


if menu == "Dashboard":

    st.subheader("Welcome to Smart Expense Tracker 👋")
    st.caption("Your personal finance overview")

    current_month = pd.Timestamp.today().strftime("%Y-%m")
    budget = get_budget(current_month)

    total_expenses = df["Amount"].sum()

    monthly_total = df[
        df["Date"].astype(str).str.startswith(current_month)
    ]["Amount"].sum()

    remaining = budget - monthly_total

    # Financial summary cards
    st.subheader("📊 Financial Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "💰 Total Expenses",
            f"₹{total_expenses:,.2f}"
        )

    with col2:
        st.metric(
            "🎯 Monthly Budget",
            f"₹{budget:,.2f}"
        )

    with col3:
        st.metric(
            "💵 Remaining Balance",
            f"₹{remaining:,.2f}"
        )

    st.divider()

    # Budget progress
    st.subheader("📈 Monthly Budget Usage")

    if budget > 0:

        progress = min(max(monthly_total / budget, 0), 1)

        st.progress(progress)

        st.write(
            f"₹{monthly_total:,.2f} spent out of ₹{budget:,.2f}"
        )

        if monthly_total > budget:
            st.error("You have exceeded your monthly budget!")

        elif monthly_total >= budget * 0.8:
            st.warning("You have used 80% or more of your budget.")

        else:
            st.success("You are within your monthly budget!")

    else:
        st.info("Set your monthly budget to track spending.")

    st.divider()

    # Category summary
    st.subheader("📂 Category-wise Spending")

    if not df.empty:

        category_summary = (
            df.groupby("Category")["Amount"]
            .sum()
            .reset_index()
            .sort_values("Amount", ascending=False)
        )

        st.dataframe(
    category_summary,
    use_container_width=True,
    hide_index=True,
    height=300,
    column_config={
        "Category": st.column_config.TextColumn(
            "Expense Category"
        ),
        "Amount": st.column_config.NumberColumn(
            "Total Spending (₹)",
            format="₹%.2f"
        )
    }
)

        # Recent transactions
        st.subheader("🧾 Recent Transactions")

        recent_df = df.head(5)

        st.dataframe(
    recent_df,
    use_container_width=True,
    hide_index=True,
    height=300,
    column_config={
        "Amount": st.column_config.NumberColumn(
            "Amount (₹)",
            format="₹%.2f"
        ),
        "Date": st.column_config.DateColumn(
            "Expense Date",
            format="DD MMM YYYY"
        ),
        "Category": st.column_config.TextColumn(
            "Category"
        ),
        "Description": st.column_config.TextColumn(
            "Description"
        )
    }
)

    else:
        st.info("No expenses recorded yet. Add your first expense!")


    





# Add Expense
elif menu == "Add Expense":

    st.header("➕ Add New Expense")
    st.caption("Record and manage your daily spending.")

    st.divider()

    with st.form("expense_form"):

        amount = st.number_input(
            "Enter Amount (₹)",
            min_value=0.01,
            max_value=10000000.00,
            step=1.0
        )

        category = st.selectbox(
            "Select Category",
            [
                "Food", "Travel", "Shopping",
                "Education", "Bills", "Health",
                "Entertainment", "Other"
            ]
        )

        expense_date = st.date_input(
            "Select Date",
            value=date.today(),
            max_value=date.today()
        )

        description = st.text_input(
            "Enter Description",
            max_chars=200
        )

        submit = st.form_submit_button("Save Expense")

        if submit:

            if amount <= 0:
                st.error("Amount must be greater than zero.")

            elif not category:
                st.error("Please select a category.")

            elif len(description.strip()) > 200:
                st.error("Description is too long.")

            else:
                add_expense(
                    float(amount),
                    category,
                    expense_date.strftime("%Y-%m-%d"),
                    description.strip()
                )

                st.success("Expense added successfully!")
                st.rerun()


# Expense History

elif menu == "Expense History":

    st.header("📋 Expense History")

    st.subheader("🔍 Search Expenses")

    search_text = st.text_input(
        "Search by category or description"
    )

    if search_text:
        filtered_df = df[
            df["Category"].str.contains(
                search_text, case=False, na=False
            ) |
            df["Description"].fillna("").str.contains(
                search_text, case=False, na=False
            )
        ].copy()
    else:
        filtered_df = df.copy()

    st.subheader("🎯 Filter Expenses")

    categories = ["All"] + sorted(
        df["Category"].dropna().unique().tolist()
    )

    selected_category = st.selectbox(
        "Select Category",
        categories
    )

    if selected_category != "All":
        filtered_df = filtered_df[
            filtered_df["Category"] == selected_category
        ]

    start_date = st.date_input(
    "Start Date",
    value=pd.to_datetime(df["Date"]).min().date()
)

    end_date = st.date_input(
    "End Date",
    value=pd.to_datetime(df["Date"]).max().date()
)

    filtered_df["Date"] = pd.to_datetime(
        filtered_df["Date"], errors="coerce"
    ).dt.date

    filtered_df = filtered_df[
        (filtered_df["Date"] >= start_date) &
        (filtered_df["Date"] <= end_date)
    ].copy()

    st.subheader("📋 Expense Records")

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    st.write(f"Found {len(filtered_df)} expense records.")

    # Edit Expense
    st.divider()
    st.subheader("✏️ Edit Expense")

    if not filtered_df.empty:

        expense_ids = filtered_df["ID"].tolist()

        selected_id = st.selectbox(
            "Select Expense ID to Edit",
            expense_ids,
            key="edit_expense_id"
        )

        selected_expense = df[
            df["ID"] == selected_id
        ].iloc[0]

        with st.form("edit_expense_form"):

            new_amount = st.number_input(
                "Amount (₹)",
                min_value=0.01,
                value=float(selected_expense["Amount"])
            )

            new_category = st.selectbox(
                "Category",
                [
                    "Food", "Travel", "Shopping",
                    "Bills", "Education", "Entertainment",
                    "Health", "Other"
                ],
                index=(
                    [
                        "Food", "Travel", "Shopping",
                        "Bills", "Education", "Entertainment",
                        "Health", "Other"
                    ].index(selected_expense["Category"])
                    if selected_expense["Category"] in [
                        "Food", "Travel", "Shopping",
                        "Bills", "Education", "Entertainment",
                        "Health", "Other"
                    ] else 7
                )
            )

            new_date = st.date_input(
                "Expense Date",
                value=pd.to_datetime(
                    selected_expense["Date"]
                ).date()
            )

            new_description = st.text_input(
                "Description",
                value=str(selected_expense["Description"])
            )

            update_button = st.form_submit_button(
                "Update Expense"
            )

            if update_button:
                update_expense(
                    int(selected_id),
                    new_amount,
                    new_category,
                    new_date,
                    new_description
                )

                st.success("Expense updated successfully!")
                st.rerun()

    # Delete Expense
    st.divider()
    st.subheader("🗑️ Delete Expense")

    if not filtered_df.empty:

        delete_id = st.selectbox(
            "Select Expense ID to Delete",
            filtered_df["ID"].tolist(),
            key="delete_expense_id"
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this expense."
        )

        if st.button("Delete Selected Expense", type="primary"):

            if confirm_delete:
                delete_expense(int(delete_id))
                st.success("Expense deleted successfully!")
                st.rerun()
            else:
                st.warning("Please confirm before deleting.")

    else:
        st.info("No expenses available to edit or delete.")

    # Export expenses to CSV
    st.divider()
    st.subheader("📥 Export Expenses")

    csv_data = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Expenses as CSV",
        data=csv_data,
        file_name="my_expenses.csv",
        mime="text/csv"
    )


  

# Budget Management

elif menu == "Budget Management":

    st.header("Monthly Budget Management")

    current_month = datetime.now().strftime("%Y-%m")

    budget = get_budget(current_month)

    with st.form("budget_form"):

        new_budget = st.number_input(
            "Set Monthly Budget (₹)",
            min_value=0.0,
            value=float(budget),
            step=500.0
        )

        save_budget = st.form_submit_button("Save Budget")

        if save_budget:
            set_budget(current_month, new_budget)
            st.success("Monthly budget saved!")
            st.rerun()

    current_expenses = get_all_expenses()

    monthly_total = sum(
        row[1] for row in current_expenses
        if row[3].startswith(current_month)
    )

    remaining = budget - monthly_total

    col1, col2, col3 = st.columns(3)

    col1.metric("Monthly Budget", f"₹{budget:.2f}")
    col2.metric("Spent", f"₹{monthly_total:.2f}")
    col3.metric("Remaining", f"₹{remaining:.2f}")

        # Smart Budget Alerts

    if budget > 0:

        progress = min(monthly_total / budget, 1.0)

        st.subheader("🚦 Budget Status")

        st.progress(progress)

        percentage = (monthly_total / budget) * 100

        st.write(f"Budget Used: {percentage:.1f}%")

        if percentage >= 100:

            st.error("🚨 Budget Exceeded! You have crossed your monthly budget.")

        elif percentage >= 90:

            st.error("🔴 Critical Alert! You have used 90% or more of your budget.")

        elif percentage >= 70:

            st.warning("⚠️ Warning! You have used 70% or more of your budget.")

        else:

            st.success("🟢 Safe! Your spending is within the budget limit.")

    else:

        st.info("Please set your monthly budget.")

elif menu == "Analytics":

    st.header("📊 Expense Analytics")

    if not df.empty:

        total, average, highest_category, highest_amount = get_insights(df)

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Spending", f"₹{total:.2f}")
        col2.metric("Average Expense", f"₹{average:.2f}")
        col3.metric("Top Category", highest_category)

        st.subheader("📊 Category-wise Expense Distribution")

        fig1 = category_chart(df)
        st.plotly_chart(
            fig1,
            use_container_width=True,
            key="category_chart"
        )

        st.divider()

        st.subheader("📈 Monthly Spending Overview")

        fig2 = monthly_chart(df)
        st.plotly_chart(
            fig2,
            use_container_width=True,
            key="monthly_chart"
        )

        st.divider()

        st.subheader("🧠 Smart Spending Insights")

        total_spending = df["Amount"].sum()

        current_month = pd.Timestamp.today().strftime("%Y-%m")

        monthly_spending = df[
            df["Date"].astype(str).str.startswith(current_month)
        ]["Amount"].sum()

        col1, col2 = st.columns(2)

        with col1:
            st.info(f"💰 Total Spending: ₹{total_spending:,.2f}")
            st.info(f"📅 This Month: ₹{monthly_spending:,.2f}")

        with col2:
            st.warning(f"📂 Highest Spending: {highest_category}")
            st.success(f"📊 Average Expense: ₹{average:,.2f}")

        st.write(
            f"Your highest spending category is {highest_category}, "
            f"with total spending of ₹{highest_amount:,.2f}."
        )

    else:
        st.info("Add expenses to view your analytics and smart insights.")
# Monthly Expense Reports

elif menu == "Monthly Reports":

    st.header("📅 Monthly Expense Reports")

    if not df.empty:

        report_df = df.copy()

        report_df["Date"] = pd.to_datetime(
            report_df["Date"],
            errors="coerce"
        )

        report_df = report_df.dropna(subset=["Date"])

        report_df["Month"] = report_df["Date"].dt.strftime("%Y-%m")

        months = sorted(
            report_df["Month"].unique(),
            reverse=True
        )

        selected_month = st.selectbox(
            "Select Month",
            months
        )

        monthly_df = report_df[
            report_df["Month"] == selected_month
        ].copy()

        total = monthly_df["Amount"].sum()
        count = len(monthly_df)
        average = monthly_df["Amount"].mean()

        st.subheader("📊 Monthly Summary")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Spending", f"₹{total:,.2f}")
        col2.metric("Transactions", count)
        col3.metric("Average Expense", f"₹{average:,.2f}")

        st.subheader("📂 Category-wise Report")

        category_report = (
            monthly_df.groupby("Category")["Amount"]
            .sum()
            .reset_index()
            .sort_values("Amount", ascending=False)
        )

        st.dataframe(
    category_report,
    use_container_width=True,
    hide_index=True,
    height=300,
    column_config={
        "Category": st.column_config.TextColumn(
            "Expense Category"
        ),
        "Amount": st.column_config.NumberColumn(
            "Total Spending (₹)",
            format="₹%.2f"
        )
    }
)

        st.subheader("🧾 Transaction Details")

        display_df = monthly_df.drop(columns=["Month"])

        st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True,
    height=400,
    column_config={
        "Amount": st.column_config.NumberColumn(
            "Amount (₹)",
            format="₹%.2f"
        ),
        "Date": st.column_config.DateColumn(
            "Expense Date",
            format="DD MMM YYYY"
        ),
        "Category": st.column_config.TextColumn(
            "Category"
        ),
        "Description": st.column_config.TextColumn(
            "Description"
        )
    }
)

        csv_report = display_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "📥 Download Monthly Report",
            data=csv_report,
            file_name=f"monthly_report_{selected_month}.csv",
            mime="text/csv"
        )

    else:
        st.info("Add some expenses to generate monthly reports.") 
# Daily Expense Summary

elif menu == "Daily Summary":

    st.header("📅 Daily Expense Summary")
    st.caption("View your daily spending activity.")

    today = datetime.now().strftime("%Y-%m-%d")

    daily_df = df[
        df["Date"].astype(str).str.startswith(today)
    ].copy()

    if not daily_df.empty:

        total_today = daily_df["Amount"].sum()
        transaction_count = len(daily_df)
        highest_expense = daily_df["Amount"].max()

        st.subheader("📊 Today's Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Spending", f"₹{total_today:,.2f}")
        col2.metric("Transactions", transaction_count)
        col3.metric("Highest Expense", f"₹{highest_expense:,.2f}")

        st.divider()

        st.subheader("🧾 Today's Transactions")

        st.dataframe(
            daily_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No expenses recorded today.")  
# Spending Recommendations

elif menu == "Spending Recommendations":

    st.header("💡 Smart Spending Recommendations")

    if not df.empty:

        category_spending = (
            df.groupby("Category")["Amount"]
            .sum()
            .sort_values(ascending=False)
        )

        highest_category = category_spending.idxmax()
        highest_amount = category_spending.max()

        total_spending = df["Amount"].sum()

        percentage = (highest_amount / total_spending) * 100

        st.subheader("📊 Spending Analysis")

        st.metric(
            "Highest Spending Category",
            highest_category
        )

        st.metric(
            "Amount Spent",
            f"₹{highest_amount:,.2f}"
        )

        st.metric(
            "Share of Total Expenses",
            f"{percentage:.1f}%"
        )

        st.divider()

        st.subheader("💡 Recommendations")

        st.info(
            f"You spend the most on {highest_category}. "
            "Review these expenses and consider setting a spending limit."
        )

        if percentage >= 40:

            st.warning(
                f"{highest_category} accounts for a large share "
                "of your spending. Consider reviewing this category."
            )

        else:

            st.success(
                "Your expenses are distributed across multiple categories."
            )

    else:

        st.info("Add expenses to receive spending recommendations.") 


# Bank Statement Import

elif menu == "Bank Statement Import":

    st.header("🏦 Bank Statement Import")

    st.info(
        "Upload only sample or non-sensitive CSV statements. "
        "Never upload passwords, PINs, OTPs or full card details."
    )

    uploaded_file = st.file_uploader(
        "Upload Bank Statement",
        type=["csv"],
        key="secure_bank_upload"
    )

    if uploaded_file is not None:

        # Limit upload size to 2 MB
        if uploaded_file.size > 2 * 1024 * 1024:
            st.error("File is too large. Maximum size is 2 MB.")

        else:
            try:
                bank_df = pd.read_csv(
                    uploaded_file,
                    encoding="utf-8",
                    on_bad_lines="error"
                )

                required_columns = [
                    "Date", "Description", "Amount"
                ]

                if not all(
                    col in bank_df.columns
                    for col in required_columns
                ):
                    st.error(
                        "CSV must contain Date, Description and Amount."
                    )

                elif len(bank_df) > 5000:
                    st.error("Maximum 5000 transactions allowed.")

                else:
                    bank_df["Date"] = pd.to_datetime(
                        bank_df["Date"], errors="coerce"
                    )

                    bank_df["Amount"] = pd.to_numeric(
                        bank_df["Amount"], errors="coerce"
                    )

                    bank_df["Description"] = (
                        bank_df["Description"].astype("string")
                    )

                    valid_df = bank_df.dropna(
                        subset=["Date", "Amount", "Description"]
                    ).copy()

                    valid_df = valid_df[
                        (valid_df["Amount"] > 0) &
                        (valid_df["Amount"] <= 10000000) &
                        (valid_df["Description"].str.len() <= 200)
                    ]

                    st.subheader("Statement Preview")

                    st.dataframe(
                        valid_df,
                        use_container_width=True,
                        hide_index=True
                    )

                    st.write(
                        f"Valid transactions: {len(valid_df)}"
                    )

                    if st.button("Import Transactions"):

                        for _, row in valid_df.iterrows():

                            add_expense(
                                float(row["Amount"]),
                                "Other",
                                row["Date"].date().strftime("%Y-%m-%d"),
                                str(row["Description"])
                            )

                        st.success(
                            "Transactions imported successfully!"
                        )

                        st.rerun()

            except (ValueError, UnicodeDecodeError, pd.errors.ParserError):
                st.error(
                    "Invalid CSV file. Please check the file format."
                )
    
# Application Footer

st.divider()

st.markdown(
    """
    <div style="text-align: center; color: gray;">
        <p>💰 Smart Expense Tracker</p>
        <p>Developed using Python, Streamlit, SQLite and Pandas</p>
        <p>© 2026 Smart Expense Tracker | College Project</p>
    </div>
    """,
    unsafe_allow_html=True
)            