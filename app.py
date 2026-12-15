
import streamlit as st
import pandas as pd
from datetime import datetime, date

from analytics import (
    category_chart,
    monthly_chart,
    get_insights
)

from database import (
    create_table,
    add_expense,
    get_all_expenses,
    update_expense,
    delete_expense,
    create_budget_table,
    set_budget,
    get_budget,
    register_user,
    login_user
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

create_table()
create_budget_table()


# --------------------------------------------------
# SESSION INITIALIZATION
# --------------------------------------------------

if "user" not in st.session_state:
    st.session_state.user = None


# --------------------------------------------------
# APPLICATION TITLE
# --------------------------------------------------

st.title("💰 Smart Expense Tracker")
st.write("Manage your daily expenses easily.")


# ==================================================
# LOGIN AND SIGN UP
# ==================================================

if st.session_state.user is None:

    st.sidebar.title("💰 Smart Expense Tracker")
    st.sidebar.caption("Personal Finance Management")
    st.sidebar.divider()

    account_option = st.sidebar.radio(
        "Account",
        ["Login", "Sign Up"]
    )

    # ----------------------------------------------
    # SIGN UP
    # ----------------------------------------------

    if account_option == "Sign Up":

        st.header("📝 Create Your Account")
        st.caption("Register to manage your personal expenses.")

        with st.form("signup_form"):

            name = st.text_input("Full Name")

            email = st.text_input("Email Address")

            password = st.text_input(
                "Create Your Password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm Your Password",
                type="password"
            )

            signup_button = st.form_submit_button(
                "Create Account"
            )

            if signup_button:

                if not name.strip() or not email.strip():
                    st.error("Please enter your name and email.")

                elif "@" not in email or "." not in email:
                    st.error("Please enter a valid email address.")

                elif len(password) < 8:
                    st.error(
                        "Password must contain at least 8 characters."
                    )

                elif password != confirm_password:
                    st.error("Passwords do not match.")

                else:

                    success = register_user(
                        name.strip(),
                        email.strip(),
                        password
                    )

                    if success:

                        st.success(
                            "Account created successfully! "
                            "Please select Login to continue."
                        )

                    else:

                        st.error(
                            "This email is already registered. "
                            "Please use another email."
                        )

    # ----------------------------------------------
    # LOGIN
    # ----------------------------------------------

    else:

        st.header("🔐 Login to Your Account")
        st.caption("Enter your registered email and password.")

        with st.form("login_form"):

            email = st.text_input("Email Address")

            password = st.text_input(
                "Password",
                type="password"
            )

            login_button = st.form_submit_button("Login")

            if login_button:

                if not email.strip() or not password:
                    st.error("Please enter email and password.")

                else:

                    user = login_user(email, password)

                    if user:

                        st.session_state.user = user

                        st.success("Login successful!")

                        st.rerun()

                    else:

                        st.error(
                            "Incorrect email or password."
                        )

    st.stop()


# ==================================================
# LOGGED-IN USER
# ==================================================

user_id = st.session_state.user["id"]
user_name = st.session_state.user["name"]


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("💰 Smart Expense Tracker")
st.sidebar.caption("Personal Finance Management")

st.sidebar.success(f"Welcome, {user_name}!")

st.sidebar.divider()
st.sidebar.subheader("Navigation")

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
        "Logout"
    ]
)


# --------------------------------------------------
# LOGOUT
# --------------------------------------------------

if menu == "Logout":

    st.session_state.user = None

    st.rerun()


# --------------------------------------------------
# FETCH LOGGED-IN USER EXPENSES
# --------------------------------------------------

expenses = get_all_expenses(user_id)

df = pd.DataFrame(
    expenses,
    columns=[
        "ID",
        "Amount",
        "Category",
        "Date",
        "Description"
    ]
)


# ==================================================
# DASHBOARD
# ==================================================

if menu == "Dashboard":

    st.subheader("Welcome to Smart Expense Tracker 👋")

    st.caption("Your personal finance overview")

    current_month = datetime.now().strftime("%Y-%m")

    budget = get_budget(user_id, current_month)

    total_expenses = df["Amount"].sum()

    monthly_total = df[
        df["Date"].astype(str).str.startswith(current_month)
    ]["Amount"].sum()

    remaining = budget - monthly_total

    st.subheader("📊 Financial Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "💰 Total Expenses",
        f"₹{total_expenses:,.2f}"
    )

    col2.metric(
        "🎯 Monthly Budget",
        f"₹{budget:,.2f}"
    )

    col3.metric(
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
            f"₹{monthly_total:,.2f} spent "
            f"out of ₹{budget:,.2f}"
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

        recent_df = df.head(5).copy()

        st.dataframe(
            recent_df,
            use_container_width=True,
            hide_index=True,
            height=300
        )

    else:

        st.info(
            "No expenses recorded yet. Add your first expense!"
        )


# ==================================================
# ADD EXPENSE
# ==================================================

elif menu == "Add Expense":

    st.header("➕ Add New Expense")

    st.caption("Record your daily spending.")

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
                "Food",
                "Travel",
                "Shopping",
                "Education",
                "Bills",
                "Health",
                "Entertainment",
                "Other"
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

            else:

                add_expense(
                    user_id,
                    float(amount),
                    category,
                    expense_date.strftime("%Y-%m-%d"),
                    description.strip()
                )

                st.success("Expense added successfully!")

                st.rerun()


# ==================================================
# EXPENSE HISTORY
# ==================================================

elif menu == "Expense History":

    st.header("📋 Expense History")

    st.subheader("🔍 Search Expenses")

    search_text = st.text_input(
        "Search by category or description"
    )

    if not df.empty:

        if search_text:

            filtered_df = df[
                df["Category"].str.contains(
                    search_text,
                    case=False,
                    na=False
                ) |
                df["Description"].fillna("").str.contains(
                    search_text,
                    case=False,
                    na=False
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

        date_values = pd.to_datetime(
            df["Date"],
            errors="coerce"
        ).dropna()

        if not date_values.empty:

            min_date = date_values.min().date()
            max_date = date_values.max().date()

            col1, col2 = st.columns(2)

            with col1:

                start_date = st.date_input(
                    "Start Date",
                    value=min_date
                )

            with col2:

                end_date = st.date_input(
                    "End Date",
                    value=max_date
                )

            if start_date <= end_date:

                filtered_df["Date"] = pd.to_datetime(
                    filtered_df["Date"],
                    errors="coerce"
                ).dt.date

                filtered_df = filtered_df[
                    (filtered_df["Date"] >= start_date) &
                    (filtered_df["Date"] <= end_date)
                ].copy()

            else:

                st.error("Start date cannot be after end date.")

                filtered_df = filtered_df.iloc[0:0]

        st.subheader("📋 Expense Records")

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

        st.write(
            f"Found {len(filtered_df)} expense records."
        )

        # EDIT EXPENSE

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

            category_options = [
                "Food",
                "Travel",
                "Shopping",
                "Education",
                "Bills",
                "Health",
                "Entertainment",
                "Other"
            ]

            with st.form("edit_expense_form"):

                new_amount = st.number_input(
                    "Amount (₹)",
                    min_value=0.01,
                    value=float(selected_expense["Amount"])
                )

                old_category = selected_expense["Category"]

                new_category = st.selectbox(
                    "Category",
                    category_options,
                    index=(
                        category_options.index(old_category)
                        if old_category in category_options
                        else 0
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
                    value=str(
                        selected_expense["Description"] or ""
                    )
                )

                update_button = st.form_submit_button(
                    "Update Expense"
                )

                if update_button:

                    update_expense(
                        user_id,
                        int(selected_id),
                        new_amount,
                        new_category,
                        new_date.strftime("%Y-%m-%d"),
                        new_description
                    )

                    st.success(
                        "Expense updated successfully!"
                    )

                    st.rerun()

            # DELETE EXPENSE

            st.divider()

            st.subheader("🗑️ Delete Expense")

            delete_id = st.selectbox(
                "Select Expense ID to Delete",
                filtered_df["ID"].tolist(),
                key="delete_expense_id"
            )

            confirm_delete = st.checkbox(
                "I confirm that I want to delete this expense."
            )

            if st.button(
                "Delete Selected Expense",
                type="primary"
            ):

                if confirm_delete:

                    delete_expense(
                        user_id,
                        int(delete_id)
                    )

                    st.success(
                        "Expense deleted successfully!"
                    )

                    st.rerun()

                else:

                    st.warning(
                        "Please confirm before deleting."
                    )

        else:

            st.info(
                "No matching expenses available to edit or delete."
            )

        # EXPORT CSV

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

    else:

        st.info(
            "No expenses available. Add your first expense!"
        )


# ==================================================
# BUDGET MANAGEMENT
# ==================================================

elif menu == "Budget Management":

    st.header("🎯 Monthly Budget Management")

    current_month = datetime.now().strftime("%Y-%m")

    budget = get_budget(user_id, current_month)

    with st.form("budget_form"):

        new_budget = st.number_input(
            "Set Monthly Budget (₹)",
            min_value=0.0,
            value=float(budget),
            step=500.0
        )

        save_budget = st.form_submit_button("Save Budget")

        if save_budget:

            set_budget(
                user_id,
                current_month,
                new_budget
            )

            st.success("Monthly budget saved!")

            st.rerun()

    current_expenses = get_all_expenses(user_id)

    monthly_total = sum(
        row[1]
        for row in current_expenses
        if row[3].startswith(current_month)
    )

    remaining = budget - monthly_total

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Monthly Budget",
        f"₹{budget:.2f}"
    )

    col2.metric(
        "Spent",
        f"₹{monthly_total:.2f}"
    )

    col3.metric(
        "Remaining",
        f"₹{remaining:.2f}"
    )

    # Smart Budget Alerts

    if budget > 0:

        progress = min(monthly_total / budget, 1.0)

        st.subheader("🚦 Budget Status")

        st.progress(progress)

        percentage = (monthly_total / budget) * 100

        st.write(
            f"Budget Used: {percentage:.1f}%"
        )

        if percentage >= 100:

            st.error(
                "🚨 Budget Exceeded! "
                "You have crossed your monthly budget."
            )

        elif percentage >= 90:

            st.error(
                "🔴 Critical Alert! "
                "You have used 90% or more of your budget."
            )

        elif percentage >= 70:

            st.warning(
                "⚠️ Warning! "
                "You have used 70% or more of your budget."
            )

        else:

            st.success(
                "🟢 Safe! Your spending is within the budget limit."
            )

    else:

        st.info("Please set your monthly budget.")


# ==================================================
# ANALYTICS
# ==================================================

elif menu == "Analytics":

    st.header("📊 Expense Analytics")

    if not df.empty:

        total, average, highest_category, highest_amount = (
            get_insights(df)
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Spending",
            f"₹{total:.2f}"
        )

        col2.metric(
            "Average Expense",
            f"₹{average:.2f}"
        )

        col3.metric(
            "Top Category",
            highest_category
        )

        st.subheader(
            "📊 Category-wise Expense Distribution"
        )

        fig1 = category_chart(df)

        st.plotly_chart(
            fig1,
            use_container_width=True,
            key="category_chart"
        )

        st.divider()

        st.subheader(
            "📈 Monthly Spending Overview"
        )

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

            st.info(
                f"💰 Total Spending: ₹{total_spending:,.2f}"
            )

            st.info(
                f"📅 This Month: ₹{monthly_spending:,.2f}"
            )

        with col2:

            st.warning(
                f"📂 Highest Spending: {highest_category}"
            )

            st.success(
                f"📊 Average Expense: ₹{average:,.2f}"
            )

        st.write(
            f"Your highest spending category is {highest_category}, "
            f"with total spending of ₹{highest_amount:,.2f}."
        )

    else:

        st.info(
            "Add expenses to view your analytics and smart insights."
        )


# ==================================================
# MONTHLY REPORTS
# ==================================================

elif menu == "Monthly Reports":

    st.header("📅 Monthly Expense Reports")

    if not df.empty:

        report_df = df.copy()

        report_df["Date"] = pd.to_datetime(
            report_df["Date"],
            errors="coerce"
        )

        report_df = report_df.dropna(
            subset=["Date"]
        )

        report_df["Month"] = (
            report_df["Date"].dt.strftime("%Y-%m")
        )

        months = sorted(
            report_df["Month"].unique(),
            reverse=True
        )

        if months:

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

            col1.metric(
                "Total Spending",
                f"₹{total:,.2f}"
            )

            col2.metric(
                "Transactions",
                count
            )

            col3.metric(
                "Average Expense",
                f"₹{average:,.2f}"
            )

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
                height=300
            )

            st.subheader("🧾 Transaction Details")

            display_df = monthly_df.drop(
                columns=["Month"]
            ).copy()

            display_df["Date"] = display_df["Date"].dt.date

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
                height=400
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

            st.info("No valid monthly records found.")

    else:

        st.info(
            "Add some expenses to generate monthly reports."
        )


# ==================================================
# DAILY SUMMARY
# ==================================================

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

        col1.metric(
            "Total Spending",
            f"₹{total_today:,.2f}"
        )

        col2.metric(
            "Transactions",
            transaction_count
        )

        col3.metric(
            "Highest Expense",
            f"₹{highest_expense:,.2f}"
        )

        st.divider()

        st.subheader("🧾 Today's Transactions")

        st.dataframe(
            daily_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No expenses recorded today.")


# ==================================================
# SPENDING RECOMMENDATIONS
# ==================================================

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

        percentage = (
            highest_amount / total_spending
        ) * 100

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

        st.info(
            "Add expenses to receive spending recommendations."
        )


# ==================================================
# APPLICATION FOOTER
# ==================================================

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
