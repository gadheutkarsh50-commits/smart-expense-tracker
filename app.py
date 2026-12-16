

import streamlit as st
import pandas as pd
import hashlib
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
    login_user,
    create_bank_import_table,
    import_bank_expense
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

from database import create_user_table

create_user_table()
create_table()
create_budget_table()
create_bank_import_table()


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

    # SIGN UP

    if account_option == "Sign Up":

        st.header("📝 Create Your Account")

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
                    st.error("Please enter a valid email.")

                elif len(password) < 8:
                    st.error("Password must contain at least 8 characters.")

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
                            "Please login."
                        )
                    else:
                        st.error("This email is already registered.")

    # LOGIN

    else:

        st.header("🔐 Login to Your Account")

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
                        st.error("Incorrect email or password.")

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
        "Bank Statement Import",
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
# FETCH USER EXPENSES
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
            height=300
        )

        st.subheader("🧾 Recent Transactions")

        st.dataframe(
            df.head(5),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No expenses recorded yet. Add your first expense!")


# ==================================================
# ADD EXPENSE
# ==================================================

elif menu == "Add Expense":

    st.header("➕ Add New Expense")

    st.caption("Record your daily spending.")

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

    search_text = st.text_input(
        "Search by category or description"
    )

    if not df.empty:

        filtered_df = df.copy()

        if search_text:

            filtered_df = filtered_df[
                filtered_df["Category"].str.contains(
                    search_text, case=False, na=False
                ) |
                filtered_df["Description"].fillna("").str.contains(
                    search_text, case=False, na=False
                )
            ]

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
            df["Date"], errors="coerce"
        ).dropna()

        if not date_values.empty:

            col1, col2 = st.columns(2)

            with col1:
                start_date = st.date_input(
                    "Start Date",
                    value=date_values.min().date()
                )

            with col2:
                end_date = st.date_input(
                    "End Date",
                    value=date_values.max().date()
                )

            filtered_dates = pd.to_datetime(
                filtered_df["Date"], errors="coerce"
            )

            filtered_df = filtered_df[
                (filtered_dates.dt.date >= start_date) &
                (filtered_dates.dt.date <= end_date)
            ].copy()

        st.subheader("📋 Expense Records")

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

        st.write(f"Found {len(filtered_df)} records.")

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
                "Food", "Travel", "Shopping",
                "Education", "Bills", "Health",
                "Entertainment", "Other"
            ]

            old_category = selected_expense["Category"]

            with st.form("edit_expense_form"):

                new_amount = st.number_input(
                    "Amount (₹)",
                    min_value=0.01,
                    value=float(selected_expense["Amount"])
                )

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
                    value=str(selected_expense["Description"] or "")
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

                    st.success("Expense updated successfully!")
                    st.rerun()

            # DELETE EXPENSE

            st.divider()
            st.subheader("🗑️ Delete Expense")

            delete_id = st.selectbox(
                "Select Expense ID to Delete",
                expense_ids,
                key="delete_expense_id"
            )

            confirm_delete = st.checkbox(
                "I confirm that I want to delete this expense."
            )

            if st.button("Delete Selected Expense"):

                if confirm_delete:

                    delete_expense(user_id, int(delete_id))

                    st.success("Expense deleted successfully!")
                    st.rerun()

                else:
                    st.warning("Please confirm before deleting.")

        else:
            st.info("No matching expenses available.")

        # EXPORT CSV

        st.divider()
        st.subheader("📥 Export Expenses")

        csv_data = filtered_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download Expenses as CSV",
            data=csv_data,
            file_name="my_expenses.csv",
            mime="text/csv"
        )

    else:
        st.info("No expenses available. Add your first expense!")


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
        if str(row[3]).startswith(current_month)
    )

    remaining = budget - monthly_total

    col1, col2, col3 = st.columns(3)

    col1.metric("Monthly Budget", f"₹{budget:.2f}")
    col2.metric("Spent", f"₹{monthly_total:.2f}")
    col3.metric("Remaining", f"₹{remaining:.2f}")

    if budget > 0:

        progress = min(monthly_total / budget, 1.0)

        st.subheader("🚦 Budget Status")
        st.progress(progress)

        percentage = (monthly_total / budget) * 100

        st.write(f"Budget Used: {percentage:.1f}%")

        if percentage >= 100:
            st.error("🚨 Budget Exceeded!")

        elif percentage >= 90:
            st.error("🔴 Critical Alert! You used 90% or more.")

        elif percentage >= 70:
            st.warning("⚠️ Warning! You used 70% or more.")

        else:
            st.success("🟢 Your spending is within the budget limit.")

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

        col1.info(f"💰 Total Spending: ₹{total_spending:,.2f}")
        col1.info(f"📅 This Month: ₹{monthly_spending:,.2f}")

        col2.warning(f"📂 Highest Spending: {highest_category}")
        col2.success(f"📊 Average Expense: ₹{average:,.2f}")

        st.write(
            f"Your highest spending category is {highest_category}, "
            f"with total spending of ₹{highest_amount:,.2f}."
        )

    else:
        st.info("Add expenses to view analytics.")


# ==================================================
# MONTHLY REPORTS
# ==================================================

elif menu == "Monthly Reports":

    st.header("📅 Monthly Expense Reports")

    if not df.empty:

        report_df = df.copy()

        report_df["Date"] = pd.to_datetime(
            report_df["Date"], errors="coerce"
        )

        report_df = report_df.dropna(subset=["Date"])

        report_df["Month"] = report_df["Date"].dt.strftime("%Y-%m")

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
                hide_index=True
            )

            st.subheader("🧾 Transaction Details")

            display_df = monthly_df.drop(
                columns=["Month"]
            ).copy()

            display_df["Date"] = display_df["Date"].dt.date

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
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
        st.info("Add expenses to generate monthly reports.")


# ==================================================
# DAILY SUMMARY
# ==================================================

elif menu == "Daily Summary":

    st.header("📅 Daily Expense Summary")

    today = datetime.now().strftime("%Y-%m-%d")

    daily_df = df[
        df["Date"].astype(str).str.startswith(today)
    ].copy()

    if not daily_df.empty:

        total_today = daily_df["Amount"].sum()
        transaction_count = len(daily_df)
        highest_expense = daily_df["Amount"].max()

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Spending", f"₹{total_today:,.2f}")
        col2.metric("Transactions", transaction_count)
        col3.metric("Highest Expense", f"₹{highest_expense:,.2f}")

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

        col1, col2, col3 = st.columns(3)

        col1.metric("Highest Spending Category", highest_category)
        col2.metric("Amount Spent", f"₹{highest_amount:,.2f}")
        col3.metric("Share of Total Expenses", f"{percentage:.1f}%")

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


# ==================================================
# BANK STATEMENT CSV IMPORT
# ==================================================

elif menu == "Bank Statement Import":

    st.header("🏦 Bank Statement Import")

    st.caption(
        "Upload your bank statement CSV to automatically "
        "add debit transactions to your expense tracker."
    )

    st.info(
        "Your bank statement is processed as a file upload. "
        "This does not connect directly to your bank account."
    )

    uploaded_file = st.file_uploader(
        "Upload Bank Statement",
        type=["csv"],
        key="bank_csv_upload"
    )

    if uploaded_file is not None:

        try:

            bank_df = pd.read_csv(uploaded_file)

            # Standardize column names

            bank_df.columns = (
                bank_df.columns
                .str.strip()
                .str.lower()
                .str.replace(" ", "_")
            )

            # Support common alternative column names

            aliases = {
                "transaction_date": "date",
                "value_date": "date",
                "narration": "description",
                "remarks": "description",
                "details": "description",
                "withdrawal": "debit",
                "withdrawals": "debit",
                "withdrawal_amt": "debit",
                "deposit": "credit",
                "deposits": "credit",
                "deposit_amt": "credit"
            }

            bank_df = bank_df.rename(columns=aliases)

            required_columns = [
                "date",
                "description",
                "debit"
            ]

            missing = [
                col for col in required_columns
                if col not in bank_df.columns
            ]

            if missing:

                st.error(
                    "Missing required CSV columns: "
                    + ", ".join(missing)
                )

                st.write(
                    "Required columns: date, description, debit. "
                    "An optional credit column can contain income."
                )

            else:

                # Convert amounts and dates

                bank_df["debit"] = pd.to_numeric(
                    bank_df["debit"]
                    .astype(str)
                    .str.replace(",", "", regex=False)
                    .str.replace("₹", "", regex=False)
                    .str.strip(),
                    errors="coerce"
                ).fillna(0)

                if "credit" in bank_df.columns:

                    bank_df["credit"] = pd.to_numeric(
                        bank_df["credit"]
                        .astype(str)
                        .str.replace(",", "", regex=False)
                        .str.replace("₹", "", regex=False)
                        .str.strip(),
                        errors="coerce"
                    ).fillna(0)

                bank_df["date"] = pd.to_datetime(
                    bank_df["date"],
                    dayfirst=True,
                    errors="coerce"
                )

                bank_df["description"] = (
                    bank_df["description"].fillna("").astype(str)
                )

                bank_df = bank_df.dropna(
                    subset=["date"]
                ).copy()

                # Remove invalid or zero-value rows

                bank_df = bank_df[
                    bank_df["debit"] > 0
                ].copy()

                st.subheader("📄 Bank Statement Preview")

                st.dataframe(
                    bank_df,
                    use_container_width=True,
                    hide_index=True
                )

                total_debit = bank_df["debit"].sum()

                total_credit = (
                    bank_df["credit"].sum()
                    if "credit" in bank_df.columns
                    else 0
                )

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Expense Transactions",
                    len(bank_df)
                )

                col2.metric(
                    "Total Debit",
                    f"₹{total_debit:,.2f}"
                )

                col3.metric(
                    "Total Credit",
                    f"₹{total_credit:,.2f}"
                )

                st.divider()

                st.subheader("📥 Import Expenses")

                st.caption(
                    "Only debit transactions are imported as expenses. "
                    "Credit transactions such as salary are not imported."
                )

                if st.button(
                    "Import Expenses into Tracker",
                    type="primary"
                ):

                    imported = 0
                    duplicates = 0

                    for _, row in bank_df.iterrows():

                        amount = float(row["debit"])

                        description = str(
                            row["description"]
                        ).strip()

                        expense_date = row["date"].strftime(
                            "%Y-%m-%d"
                        )

                        # Automatic category detection

                        text = description.lower()

                        if any(x in text for x in [
                            "food", "grocery", "restaurant",
                            "cafe", "café"
                        ]):
                            category = "Food"

                        elif any(x in text for x in [
                            "uber", "travel", "petrol",
                            "fuel", "bus", "train", "taxi"
                        ]):
                            category = "Travel"

                        elif any(x in text for x in [
                            "shopping", "amazon", "flipkart"
                        ]):
                            category = "Shopping"

                        elif any(x in text for x in [
                            "school", "college", "education",
                            "stationery", "fees"
                        ]):
                            category = "Education"

                        elif any(x in text for x in [
                            "electricity", "bill",
                            "recharge", "mobile"
                        ]):
                            category = "Bills"

                        elif any(x in text for x in [
                            "hospital", "medical",
                            "pharmacy", "medicine"
                        ]):
                            category = "Health"

                        else:
                            category = "Other"

                        # User-specific duplicate key

                        unique_text = (
                            str(user_id) + "|" +
                            expense_date + "|" +
                            description + "|" +
                            str(amount)
                        )

                        transaction_key = hashlib.sha256(
                            unique_text.encode("utf-8")
                        ).hexdigest()

                        result = import_bank_expense(
                            user_id,
                            amount,
                            category,
                            expense_date,
                            description,
                            transaction_key
                        )

                        if result:
                            imported += 1
                        else:
                            duplicates += 1

                    st.success(
                        f"Successfully imported {imported} expenses!"
                    )

                    if duplicates > 0:

                        st.warning(
                            f"{duplicates} duplicate transactions skipped."
                        )

                    st.rerun()

        except Exception as e:

            st.error(
                f"Unable to process the CSV file: {e}"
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
