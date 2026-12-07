from pathlib import Path
import pandas as pd
import streamlit as st


# Excel dataset stored with the application
DATA_PATH = (
    Path(__file__).resolve().parent
    / "Dataset_FinalProject_Group2.xlsx"
)

# Load and clean the dataset automatically
@st.cache_data(show_spinner=False)
def load_data():

    raw = pd.read_excel(
        DATA_PATH,
        sheet_name="ncr_ride_bookings"
    )

    df = raw.copy()

    # Clean column names
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(r'[^a-z0-9]+', '_', regex=True)
        .str.strip('_')
    )

    # Clean text columns
    for c in df.select_dtypes(include='object').columns:
        df[c] = df[c].apply(
            lambda v: v.strip().strip('"')
            if isinstance(v, str) else v
        )
    # Count repeated booking IDs before cleaning
    duplicate_count = df['booking_id'].duplicated().sum()

    # Remove repeated booking IDs, keeping the first occurrence
    df = df.drop_duplicates(subset=['booking_id'], keep='first')    

    # Convert dates
    df['date'] = pd.to_datetime(
        df['date'], errors='coerce'
    )

    df['booking_datetime'] = pd.to_datetime(
        df['date'].dt.strftime('%Y-%m-%d')
        + ' ' + df['time'].astype(str),
        errors='coerce'
    )

    # Convert numeric columns
    for c in [
        'booking_value',
        'ride_distance',
        'driver_ratings',
        'customer_rating',
        'avg_vtat',
        'avg_ctat'
    ]:
        df[c] = pd.to_numeric(
            df[c], errors='coerce'
        )

    # Create additional variables
    df['month'] = df['date'].dt.to_period('M').astype(str)

    df['hour'] = df['booking_datetime'].dt.hour

    df['completed'] = df['booking_status'].eq('Completed')

    df['cancelled'] = df['booking_status'].isin([
        'Cancelled by Driver',
        'Cancelled by Customer'
    ])
    # Return original data, cleaned data and duplicate count
    return raw, df , duplicate_count