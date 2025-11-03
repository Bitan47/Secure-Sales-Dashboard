# app.py
import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
from auth import authenticate, register_user
from io import BytesIO

st.set_page_config(page_title="Secure Sales Dashboard", layout="wide")
st.title("🔐 Secure Sales Analytics Dashboard")

st.sidebar.header("User Access")

auth_choice = st.sidebar.radio("Select Option", ["Login", "Sign Up"])

if auth_choice == "Login":
    username = st.sidebar.text_input("Username")
    password = st.sidebar.text_input("Password", type="password")
    login_button = st.sidebar.button("Login")

    if login_button:
        role = authenticate(username, password)

        if role:
            st.success(f"Welcome **{username}**! You are logged in as **{role.upper()}**.")
            df = pd.read_excel("data/Sales_Data.xlsx")
            df["Date"] = pd.to_datetime(df["Date"])
            df["Month"] = df["Date"].dt.strftime("%Y-%m")
            df["Margin (%)"] = (df["Profit"] / df["Sales"]) * 100

            st.header("📊 Overall Sales Overview")
            total_sales = df["Sales"].sum()
            total_profit = df["Profit"].sum()
            total_orders = df["OrderID"].nunique()
            avg_margin = df["Margin (%)"].mean()
            avg_order_value = total_sales / total_orders

            col1, col2, col3, col4, col5 = st.columns(5)
            col1.metric("💰 Total Sales", f"${total_sales:,.0f}")
            col2.metric("🏦 Total Profit", f"${total_profit:,.0f}")
            col3.metric("🛒 Total Orders", total_orders)
            col4.metric("📈 Avg Profit Margin", f"{avg_margin:.2f}%")
            col5.metric("💳 Avg Order Value", f"${avg_order_value:,.0f}")

            st.subheader("Regional Sales Overview")
            region_sales = df.groupby("Region")["Sales"].sum().reset_index()
            fig_region = px.bar(
                region_sales,
                x="Region",
                y="Sales",
                title="Sales by Region",
                color="Region",
                text_auto=True
            )
            st.plotly_chart(fig_region, use_container_width=True)

            if role == "user":
                st.info("You have **Limited Access** — Admins can view full analytics and upload/export data.")
                st.stop()

            elif role == "admin":
                st.header("🧠 Advanced Analytics Dashboard")

                with st.expander("🔍 Filter Data"):
                    selected_region = st.multiselect("Filter by Region", options=df["Region"].unique(), default=df["Region"].unique())
                    selected_category = st.multiselect("Filter by Category", options=df["Category"].unique(), default=df["Category"].unique())
                    start_date, end_date = st.date_input(
                        "Select Date Range",
                        value=[df["Date"].min(), df["Date"].max()]
                    )

                filtered_df = df[
                    (df["Region"].isin(selected_region))
                    & (df["Category"].isin(selected_category))
                    & (df["Date"].between(pd.to_datetime(start_date), pd.to_datetime(end_date)))
                ]

                monthly_sales = filtered_df.groupby("Month")["Sales"].sum().reset_index()
                monthly_sales["Forecast"] = monthly_sales["Sales"].rolling(window=3, min_periods=1).mean()

                fig1 = px.line(
                    monthly_sales,
                    x="Month",
                    y=["Sales", "Forecast"],
                    title="📈 Monthly Sales Trend with Forecast",
                    markers=True,
                    labels={"value": "Sales ($)", "variable": "Legend"}
                )
                st.plotly_chart(fig1, use_container_width=True)

                top_products = filtered_df.groupby("Product")["Sales"].sum().nlargest(10).reset_index()
                fig2 = px.bar(
                    top_products,
                    x="Product",
                    y="Sales",
                    title="🏆 Top 10 Products by Sales",
                    color="Sales",
                    text_auto=True
                )
                st.plotly_chart(fig2, use_container_width=True)

                fig3 = px.box(
                    filtered_df,
                    x="Region",
                    y="Margin (%)",
                    color="Region",
                    title="💹 Profit Margin Distribution by Region"
                )
                st.plotly_chart(fig3, use_container_width=True)

                st.subheader("🧍 Customer Insights (Generated Sample)")
                np.random.seed(42)
                customers = [f"CUST-{i:03d}" for i in np.random.randint(100, 999, len(filtered_df))]
                filtered_df["CustomerID"] = customers
                customer_sales = filtered_df.groupby("CustomerID")["Sales"].sum().sort_values(ascending=False).reset_index()
                high_value_customers = customer_sales.head(5)

                col_a, col_b = st.columns(2)
                with col_a:
                    st.dataframe(high_value_customers, use_container_width=True)
                with col_b:
                    st.metric("🧠 Avg Spend (Top 5 Customers)", f"${high_value_customers['Sales'].mean():,.0f}")

                st.subheader("⬇️ Download Filtered Dataset")
                buffer = BytesIO()
                filtered_df.to_excel(buffer, index=False)
                buffer.seek(0)
                st.download_button(
                    label="Download as Excel",
                    data=buffer,
                    file_name="Filtered_Sales_Data.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

                st.subheader("🔄 Upload Updated Sales Data")
                uploaded_file = st.file_uploader("Upload new Excel file", type=["xlsx"])
                if uploaded_file:
                    new_df = pd.read_excel(uploaded_file)
                    new_df.to_excel("data/Sales_Data.xlsx", index=False)
                    st.success("✅ Data updated successfully! Please reload the app to see changes.")
        else:
            st.error("❌ Invalid username or password. Please try again.")

elif auth_choice == "Sign Up":
    new_username = st.sidebar.text_input("Create Username")
    new_password = st.sidebar.text_input("Create Password", type="password")
    confirm_password = st.sidebar.text_input("Confirm Password", type="password")


    admin_key = st.sidebar.text_input("Admin Access Key (optional)", type="password")

    signup_button = st.sidebar.button("Register")

    if signup_button:
        if not new_username or not new_password:
            st.warning("⚠️ Please fill all fields.")
        elif new_password != confirm_password:
            st.error("❌ Passwords do not match.")
        else:
            if admin_key == "BITAN4774":   
                role = "admin"
            else:
                role = "user"

            success = register_user(new_username, new_password, role=role)
            if success:
                st.success(f"✅ Registration successful as **{role.upper()}**! You can now log in.")
            else:
                st.error("🚫 Username already exists. Try a different one.")
