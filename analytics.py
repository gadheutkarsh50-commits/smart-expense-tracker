

import streamlit as st
import pandas as pd
import plotly.express as px


def category_chart(df):

    category_data = (
        df.groupby("Category")["Amount"]
        .sum()
        .reset_index()
    )

    fig = px.pie(
        category_data,
        names="Category",
        values="Amount",
        title="Category-wise Expense Distribution",
        hole=0.55,
        color_discrete_sequence=px.colors.qualitative.Pastel
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        pull=0.03
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0E1117",
        plot_bgcolor="#0E1117",
        font=dict(color="white", size=13),
        title_x=0.5,
        height=500,
        legend_title_text="Expense Categories"
    )

    return fig


def monthly_chart(df):

    data = df.copy()

    data["Date"] = pd.to_datetime(data["Date"])
    data["Month"] = data["Date"].dt.strftime("%b %Y")

    monthly_data = (
        data.groupby("Month")["Amount"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        monthly_data,
        x="Month",
        y="Amount",
        title="Monthly Spending Overview",
        text="Amount",
        color="Amount",
        color_continuous_scale="Teal"
    )

    fig.update_traces(
        texttemplate="₹%{text:,.2f}",
        textposition="outside"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0E1117",
        plot_bgcolor="#0E1117",
        font=dict(color="white"),
        title_x=0.5,
        height=500,
        showlegend=False,
        coloraxis_showscale=False
    )

    fig.update_xaxes(title="Month")
    fig.update_yaxes(title="Amount (₹)", rangemode="tozero")

    return fig


def get_insights(df):
    total = df["Amount"].sum()
    average = df["Amount"].mean()

    category_data = df.groupby("Category")["Amount"].sum()

    highest_category = category_data.idxmax()
    highest_amount = category_data.max()

    return total, average, highest_category, highest_amount
