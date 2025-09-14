import pandas as pd
import streamlit as st
import os

# Load the datasets
@st.cache_data
def load_data():
    try:
        current_working_directory = os.getcwd()
        st.write(f"Current Working Directory: {current_working_directory}")
        base_path = os.path.join(current_working_directory, "Marketing Intelligence Dashboard")
        st.write(f"Base Path for CSVs: {base_path}")

        business_df = pd.read_csv(os.path.join(base_path, "business.csv"))
        facebook_df = pd.read_csv(os.path.join(base_path, "Facebook.csv"))
        google_df = pd.read_csv(os.path.join(base_path, "Google.csv"))
        tiktok_df = pd.read_csv(os.path.join(base_path, "TikTok.csv"))

        # Add a 'source' column to each marketing dataframe
        facebook_df['source'] = 'Facebook'
        google_df['source'] = 'Google'
        tiktok_df['source'] = 'TikTok'

        # Concatenate the marketing dataframes
        marketing_df = pd.concat([facebook_df, google_df, tiktok_df])

        # Convert date columns to datetime objects
        business_df['date'] = pd.to_datetime(business_df['date'])
        marketing_df['date'] = pd.to_datetime(marketing_df['date'])

        return business_df, marketing_df
    except FileNotFoundError as e:
        st.error(f"Error: {e}. Please make sure the CSV files are in the correct directory.")
        return None, None

business_df, marketing_df = load_data()

if business_df is not None and marketing_df is not None:
    # Create the dashboard
    st.title("Marketing Intelligence Dashboard")

    # --- Data Preparation ---
    marketing_agg_df = marketing_df.groupby('date').agg({
        'spend': 'sum',
        'impression': 'sum',
        'clicks': 'sum',
        'attributed revenue': 'sum'
    }).reset_index()

    merged_df = pd.merge(business_df, marketing_agg_df, on='date', how='left')

    # --- Feature Engineering ---
    merged_df['CPC'] = merged_df['spend'] / merged_df['clicks']
    merged_df['CTR'] = (merged_df['clicks'] / merged_df['impression']) * 100
    merged_df['ROAS'] = merged_df['attributed revenue'] / merged_df['spend']
    merged_df['CAC'] = merged_df['spend'] / merged_df['new customers']
    merged_df['AOV'] = merged_df['total revenue'] / merged_df['# of orders']

    # --- Overview ---
    st.header("Overall Performance")

    total_revenue = merged_df['total revenue'].sum()
    total_spend = merged_df['spend'].sum()
    total_profit = merged_df['gross profit'].sum()
    total_roas = merged_df['attributed revenue'].sum() / merged_df['spend'].sum()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Revenue", f"${total_revenue:,.2f}")
    col2.metric("Total Marketing Spend", f"${total_spend:,.2f}")
    col3.metric("Gross Profit", f"${total_profit:,.2f}")
    col4.metric("Overall ROAS", f"{total_roas:.2f}")

    # --- Marketing Channel Performance ---
    st.header("Marketing Channel Performance")

    channel_perf_df = marketing_df.groupby('source').agg({
        'spend': 'sum',
        'impression': 'sum',
        'clicks': 'sum',
        'attributed revenue': 'sum'
    }).reset_index()
    channel_perf_df['ROAS'] = channel_perf_df['attributed revenue'] / channel_perf_df['spend']

    st.dataframe(channel_perf_df)

    # --- Trend Analysis ---
    st.header("Trend Analysis")

    # Date range selector
    min_date = merged_df['date'].min().date()
    max_date = merged_df['date'].max().date()
    start_date, end_date = st.date_input("Select date range:", [min_date, max_date])

    # Filter data based on date range
    trend_df = merged_df[(merged_df['date'] >= pd.to_datetime(start_date)) & (merged_df['date'] <= pd.to_datetime(end_date))]


    st.subheader("Revenue and Spend Over Time")
    st.line_chart(trend_df.set_index('date')[['total revenue', 'spend']])

    st.subheader("ROAS Over Time")
    st.line_chart(trend_df.set_index('date')[['ROAS']])

    # --- Deep Dive ---
    st.header("Deep Dive")

    st.subheader("Campaign Performance")
    campaign_perf_df = marketing_df.groupby(['source', 'campaign']).agg({
        'spend': 'sum',
        'attributed revenue': 'sum'
    }).reset_index()
    campaign_perf_df['ROAS'] = campaign_perf_df['attributed revenue'] / campaign_perf_df['spend']
    st.dataframe(campaign_perf_df.sort_values(by='ROAS', ascending=False))

    st.subheader("State Performance")
    state_perf_df = marketing_df.groupby('state').agg({
        'spend': 'sum',
        'attributed revenue': 'sum'
    }).reset_index()
    state_perf_df['ROAS'] = state_perf_df['attributed revenue'] / state_perf_df['spend']

    # As streamlit does not support maps out of the box with just state names,
    # I will just show a table for state performance.
    st.dataframe(state_perf_df.sort_values(by='ROAS', ascending=False))