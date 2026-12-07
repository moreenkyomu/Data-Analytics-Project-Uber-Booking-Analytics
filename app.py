import streamlit as st
import pandas as pd
from data_processing import load_data

# Configure the application
st.set_page_config(
    page_title='Uber Booking Analytics | Group 2',
    layout='wide'
)

# Define the booking performance page
performance_page = st.Page(
    'booking_performance.py',
    title='Booking Performance',
    icon='📊',
    default=True
)

# Define the booking value page
value_page = st.Page(
    'booking_value.py',
    title='Booking Value & Opportunities',
    icon='💰'
)

# Reset global filters to their default values
def reset_filters():
    st.session_state['global_dates'] = (min_date, max_date)
    st.session_state['global_vehicles'] = vehicle_options
    st.session_state['global_pickups'] = []

# Create a button to reset all global filters
st.sidebar.button(
    'Reset Filters',
    on_click=reset_filters,
    use_container_width=True
)

# Create application navigation
navigation = st.navigation([
    performance_page,
    value_page
])

# Project header
st.title('🚘 Data Analytics Project: Uber Booking Analytics')

st.caption(
    'Georgian College | BDAT1004 — Data Analytics Programming '
    '| Final Project'
)

left, right = st.columns([3, 1])

with left:

    st.subheader('Project Summary')

    st.markdown(
        'This interactive web application analyzes Uber ride '
        'bookings in 2024 to evaluate operational performance, '
        'identify cancellation patterns, assess booking value, '
        'and explore potential improvement opportunities '
        'through scenario analysis.'
    )

    st.markdown('**Research Question**')

    st.markdown(
        'How do unsuccessful bookings affect Uber’s operational '
        'performance and potential booking value, and which '
        'vehicle categories present the greatest opportunities '
        'for improvement?'
    )

with right:

    st.subheader('Group 2')

    st.markdown('**Group Members**')

    st.markdown('🎓 Moreen Kyomuhendo')
    st.markdown('🎓 Kate Averina')

    st.caption('Dec 2026')

st.divider()

# Load the shared dataset
try:
    raw, data, duplicate_count = load_data()

except Exception as e:
    st.error(f'Unable to load the dataset: {e}')
    st.stop()

# Define available filter options
dates = data['date'].dropna()
# Check whether valid booking dates are available
if dates.empty:
    st.error('No valid dates were found.')
    st.stop()
min_date = dates.min().date()
max_date = dates.max().date()

vehicle_options = sorted(data['vehicle_type'].dropna().unique())
pickup_options = sorted(data['pickup_location'].dropna().unique())

# Create global filters
st.sidebar.header('Global Filters')

selected_dates = st.sidebar.date_input(
    'Booking Date Range',
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
    key='global_dates'
)

vehicles = st.sidebar.multiselect(
    'Vehicle Type',
    options=vehicle_options,
    default=vehicle_options,
    key='global_vehicles'
)

pickups = st.sidebar.multiselect(
    'Pickup Locations (optional)',
    options=pickup_options,
    key='global_pickups'
)

# Apply global vehicle type filter
mask = data['vehicle_type'].isin(vehicles)

# Apply global date range filter
if len(selected_dates) == 2:
    mask &= data['date'].between(
        pd.Timestamp(selected_dates[0]),
        pd.Timestamp(selected_dates[1])
    )
else:
    st.info('Please select a complete date range.')
    st.stop()

# Apply global pickup location filter
if pickups:
    mask &= data['pickup_location'].isin(pickups)

# Create the filtered dataset
filtered = data.loc[mask].copy()

# Share datasets between application pages
st.session_state['raw_data'] = raw
st.session_state['cleaned_data'] = data
st.session_state['filtered_data'] = filtered
st.session_state['duplicate_count'] = duplicate_count

# Run the selected page
navigation.run()