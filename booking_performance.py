# Import required libraries

import numpy as np  
import pandas as pd
import plotly.express as px
import streamlit as st
import plotly.graph_objects as go  #Create and customize charts more flexibly
from plotly.subplots import make_subplots #Create chart regions, including those with an additional Y-axis
from insights import (leading_unsuccessful_status, highest_cancellation_volume, highest_cancellation_rate, top_cancellation_reasons, monthly_performance)
from recommendations import generate_recommendations



# Import the shared dashboard color configuration
from style_config import COLORS, STATUS_COLORS

#Web up setup
st.title('Booking Performance & Cancellation Analysis')                                     
st.caption('Operational performance, cancellation patterns '  'and booking completion opportunities.') 



# Load dataset automatically when dashboard opens
# Retrieve shared datasets from the main application
raw = st.session_state['raw_data']
data = st.session_state['cleaned_data']
filtered = st.session_state['filtered_data']
duplicate_count = st.session_state['duplicate_count']

# Display dataset loading information
st.sidebar.success('Dataset loaded successfully!')
st.sidebar.write('Total records:', len(data))


# Data Validation:
# 1. Create Data Quality Cards

# Create a data validation and cleaning summary
st.subheader('Data Validation & Cleaning')
# Create five columns for data quality metrics
q1, q2, q3, q4, q5 = st.columns(5)
# Display the number of original records
q1.metric('Source Records', f'{len(raw):,}')
# Display the number of removed duplicate booking IDs
q2.metric('Removed Duplicate IDs', f'{duplicate_count:,}')
# Display the number of records after cleaning
q3.metric('Cleaned Records', f'{len(data):,}')
# Check for remaining duplicate booking IDs
q4.metric(
    'Remaining Duplicate IDs',
    f'{data.booking_id.duplicated().sum():,}')
# Display the number of invalid or missing dates
q5.metric('Invalid Dates', f'{data.date.isna().sum():,}')

# Calculate the percentage of retained records
retention_rate = len(data) / len(raw) * 100 if len(raw) else 0
# Display the data cleaning summary
st.caption(
    f'{retention_rate:.2f}% of original records retained.')

#2.Create a drop-down partition
# Create an expandable section for data quality details
with st.expander('Missing values and data quality details'):

    # Calculate missing value statistics
    missing = pd.DataFrame({
        'missing_count': data.isna().sum(),
        'missing_pct': (data.isna().mean() * 100).round(2)
    })

    # Display missing value statistics
    st.dataframe(missing, use_container_width=True)

    # Explain the applied data cleaning rules
    st.info(
        'Repeated booking IDs were removed by keeping the first '
        'occurrence in the original dataset. Missing ratings, '
        'payment methods and booking values were preserved '
        'because they may depend on booking status.'
    )


#KPI Calculation & Display
# Calculate operational performance metrics
n = len(filtered)

completed = filtered[filtered['completed']]

cancelled = filtered['cancelled'].sum()

no_driver = filtered['booking_status'].eq('No Driver Found').sum()

# Calculate performance rates
completion_rate = len(completed) / n * 100 if n else np.nan #Protects against division by zero

cancellation_rate = cancelled / n * 100 if n else np.nan

no_driver_rate = no_driver / n * 100 if n else np.nan

# Display operational performance KPIs
st.subheader('Key Performance Indicators')

k1, k2, k3, k4 = st.columns(4)

k1.metric(
    'Total Bookings',
    f'{n:,}',
    border=True,
    help='Total number of booking requests.'
)

k2.metric(
    'Completion Rate',
    f'{completion_rate:.1f}%' if n else 'N/A',
    border=True,
    help='Completed bookings divided by total bookings.'
)

k3.metric(
    'Cancellation Rate',
    f'{cancellation_rate:.1f}%' if n else 'N/A',
    border=True,
    help='Driver and customer cancellations divided by total bookings.'
)

k4.metric(
    'No Driver Found Rate',
    f'{no_driver_rate:.1f}%' if n else 'N/A',
    border=True,
    help='Bookings without an available driver divided by total bookings.'
)

# Explain the scope of KPI calculations
st.caption(
    'All KPIs reflect the selected date range, '
    'vehicle types and pickup locations.'
)

# Check whether the filtered dataset contains records
if filtered.empty:
    # Display a warning when no records match the filters
    st.warning('No records match the selected filters.')
    # Stop further execution
    st.stop()


#Data Visualization with Plotly
# Create a two-column layout for charts
left,right=st.columns(2)
with left:

    # Count bookings by booking status
    status = filtered['booking_status'].value_counts().rename_axis('Status').reset_index(name='Bookings')

    # Create a bar chart with booking count labels
    fig_status = px.bar(
        status,
        x='Status',
        y='Bookings',
        color='Status',
        color_discrete_map=STATUS_COLORS,
        text='Bookings',
        title='Bookings by status'
    )

    # Format data labels
    fig_status.update_traces(
        texttemplate='%{y:,.0f}',
        textposition='outside',
        cliponaxis=False,
        textfont_size=14,
        textfont_color=COLORS['primary']
    )

    # Hide the redundant legend
    fig_status.update_layout(showlegend=False)

    # Add space above the bars for data labels
    fig_status.update_yaxes(
        range=[0, status['Bookings'].max() * 1.15]
    )

    # Display the chart
    st.plotly_chart(fig_status, use_container_width=True)
with right:  
    # Aggregate the number of bookings by mont
    # Aggregate booking performance by month
    monthly = filtered.groupby('month').agg(
        Bookings=('completed', 'size'),
        Completed=('completed', 'sum')
    ).reset_index().sort_values('month')

    # Calculate monthly completion rate
    monthly['Completion Rate (%)'] = (
        monthly['Completed'] / monthly['Bookings'] * 100
    )
   
    # Create a chart with two Y-axes
    fig_monthly = make_subplots(
        specs=[[{'secondary_y': True}]]
    )

    # Add monthly booking volume as a bar chart
    fig_monthly.add_trace(
        go.Bar(
            x=monthly['month'],
            y=monthly['Bookings'],
            name='Total Bookings',
            marker_color=COLORS['secondary'],
            text=monthly['Bookings'],
            texttemplate='%{text:,.0f}',
            textposition='outside',
            textfont=dict(
            size=14,
            color=COLORS['primary']
            ),
            cliponaxis=False
            ),
        secondary_y=False
    )

    # Add completion rate as a line chart
    fig_monthly.add_trace(
        go.Scatter(
            x=monthly['month'],
            y=monthly['Completion Rate (%)'],
            name='Completion Rate',
            mode='lines+markers+text',
            text=monthly['Completion Rate (%)'],
            texttemplate='%{text:.1f}%',
            textposition='top center',
            textfont=dict(
                size=14,
                color=COLORS['primary']
            ),
            line=dict(
                color=COLORS['completed'],
                width=3
            ),
            marker=dict(size=7)
        ),
        secondary_y=True
    )

    # Configure chart layout
    fig_monthly.update_layout(
        title='Monthly Booking Volume & Completion Rate',
        xaxis_title='Month',
        legend=dict(
            orientation='h',
            y=-0.25
        )
    )

    # Configure primary Y-axis
    fig_monthly.update_yaxes(
        title_text='Total Bookings',
        secondary_y=False,
        rangemode='tozero'
    )

    # Configure secondary Y-axis
    fig_monthly.update_yaxes(
        title_text='Completion Rate (%)',
        secondary_y=True,
        range=[0, 100],
        tickmode='linear',
        tick0=0,
        dtick=20,
        ticksuffix='%',
        showgrid=False
    )

    # Display the combined chart
    st.plotly_chart(fig_monthly, use_container_width=True)

# Create the 2nd row of charts
left,right=st.columns(2)
with left:
    # Calculate total bookings by vehicle type
    vehicle_totals = (
        filtered.groupby('vehicle_type')
        .size()
        .reset_index(name='Total Bookings')
    )

    # Select unsuccessful bookings
    unsuccessful = filtered[
        filtered['booking_status'] != 'Completed'
    ].copy()

    # Count unsuccessful bookings by vehicle and status
    vehicle_status = (
        unsuccessful.groupby(
            ['vehicle_type', 'booking_status']
        )
        .size()
        .reset_index(name='Bookings')
    )

    # Merge unsuccessful bookings with total bookings
    vehicle_status = vehicle_status.merge(
        vehicle_totals,
        on='vehicle_type',
        how='left'
    )

    # Calculate unsuccessful booking rates
    vehicle_status['Percentage'] = (
        vehicle_status['Bookings']
        / vehicle_status['Total Bookings'] * 100
    )
    st.markdown('**Unsuccessful Bookings by Vehicle Type**')
        # Select the measurement type
    display_mode = st.radio(
        'Display by',
        ['Count', 'Percentage'],
        horizontal=True,
        key='unsuccessful_display_mode'
    )

    # Select the corresponding metric
    metric_column = (
        'Bookings' if display_mode == 'Count'
        else 'Percentage'
    )
    # Add a local booking status filter
    status_options = [
        'Cancelled by Customer',
        'Cancelled by Driver',
        'No Driver Found',
        'Incomplete'
    ]

    selected_statuses = st.multiselect(
        'Booking Status',
        options=status_options,
        default=status_options,
        key='unsuccessful_status_filter'
    )

    # Apply the local filter to chart data only
    chart_data = vehicle_status[
        vehicle_status['booking_status'].isin(selected_statuses)
    ].copy()

    # Create a stacked bar chart
    fig_unsuccessful = px.bar(
        chart_data,
        x=metric_column,
        y='vehicle_type',
        color='booking_status',
        orientation='h',
        barmode='stack',
        color_discrete_map=STATUS_COLORS,
        text=metric_column,
        labels={
            'vehicle_type': 'Vehicle Type',
            'booking_status': 'Booking Status'
        }
    )

    # Format chart and data labels
    fig_unsuccessful.update_layout(
        yaxis={'categoryorder': 'total ascending'}
    )

    fig_unsuccessful.update_traces(
        texttemplate=(
            '%{x:,.0f}' if display_mode == 'Count'
            else '%{x:.1f}%'
        ),
        textposition='inside',
        textfont_size=14,
        textfont_color='white'
    )
    # Configure the axis according to the display mode
    if display_mode == 'Percentage':
        fig_unsuccessful.update_xaxes(
            range=[0, 100],
            ticksuffix='%',
            dtick=20,
            title_text='Share of Total Bookings (%)'
        )
    else:
        fig_unsuccessful.update_xaxes(
            title_text='Number of Bookings'
        )

    # Position the legend below the chart
    fig_unsuccessful.update_layout(
        legend=dict(
            orientation='h',
            y=-0.25,
            title_text=''
        )
    )
    # Display the chart
    st.plotly_chart(
        fig_unsuccessful,
        use_container_width=True
    )
with right:
    # Identify the ten pickup locations with the highest booking volume
    top=filtered['pickup_location'].value_counts().head(10).rename_axis('Pickup location').reset_index(name='Bookings')
    # Display the top ten pickup locations as a horizontal bar chart
    # Create a horizontal bar chart with booking count labels
    st.markdown('**Top 10 Pickup Locations**')
    fig_top = px.bar(
        top,
        x='Bookings',
        y='Pickup location',
        orientation='h',
        color_discrete_sequence=[COLORS['secondary']],
        text='Bookings'
    )

    # Sort locations and format data labels
    fig_top.update_layout(
        yaxis={'categoryorder': 'total ascending'}
    )

    fig_top.update_traces(
        texttemplate='%{x:,.0f}',
        textposition='outside',
        cliponaxis=False,
        textfont_size=14,
        textfont_color=COLORS['primary']
    )

    # Add space for data labels
    fig_top.update_xaxes(
        range=[0, top['Bookings'].max() * 1.15]
    )

    st.plotly_chart(fig_top, use_container_width=True)
    


# Create the 3rd row of charts
left,right=st.columns(2)
with left:
    # Count completed bookings by payment method
    pm=completed['payment_method'].value_counts().rename_axis('Payment method').reset_index(name='Bookings')
    # Display the distribution of payment methods
    
    # Create a bar chart of payment methods
    fig_payment = px.bar(
        pm,
        x='Payment method',
        y='Bookings',
        color_discrete_sequence=[COLORS['secondary']],
        text='Bookings',
        title='Payment methods for completed rides'
    )

    # Format data labels
    fig_payment.update_traces(
        texttemplate='%{y:,.0f}',
        textposition='outside',
        cliponaxis=False,
        textfont_size=14,
        textfont_color=COLORS['primary']
    )

    st.plotly_chart(fig_payment, use_container_width=True)
with right:
    # Aggregate booking volumes by hour of the day
    hours = filtered.groupby('hour').size().reset_index(name='Bookings')

    # Display hourly booking demand
    st.plotly_chart(
        px.line(
            hours,
            x='hour',
            y='Bookings',
            markers=True,
            title='Bookings by hour',
            color_discrete_sequence=[COLORS['primary']]
        ),
        use_container_width=True    )


# Prepare customer cancellation reasons
customer_reasons = (
    filtered.loc[
        filtered['booking_status'] == 'Cancelled by Customer',
        'reason_for_cancelling_by_customer'
    ]
    .value_counts()
    .rename_axis('Reason')
    .reset_index(name='Bookings')
)

# Prepare driver cancellation reasons
driver_reasons = (
    filtered.loc[
        filtered['booking_status'] == 'Cancelled by Driver',
        'driver_cancellation_reason'
    ]
    .value_counts()
    .rename_axis('Reason')
    .reset_index(name='Bookings')
)
# Create a section for operational investigation
# Display cancellation reasons
st.subheader('Cancellation Reasons Analysis')

left, right = st.columns(2)

with left:

    # Customer cancellation reasons chart
    fig_customer = px.bar(
        customer_reasons,
        x='Bookings',
        y='Reason',
        orientation='h',
        color_discrete_sequence=[
            STATUS_COLORS['Cancelled by Customer']
        ],
        text='Bookings',
        title='Customer Cancellation Reasons'
    )

    # Format chart and data labels
    fig_customer.update_layout(
        yaxis={'categoryorder': 'total ascending'}
    )

    fig_customer.update_traces(
        texttemplate='%{x:,.0f}',
        textposition='outside',
        cliponaxis=False,
        textfont_size=14,
        textfont_color=COLORS['primary']
    )

    st.plotly_chart(
        fig_customer,
        use_container_width=True
    )
        # Add space for data labels
    
with right:

    # Driver cancellation reasons chart
    fig_driver = px.bar(
        driver_reasons,
        x='Bookings',
        y='Reason',
        orientation='h',
        color_discrete_sequence=[
            STATUS_COLORS['Cancelled by Driver']
        ],
        text='Bookings',
        title='Driver Cancellation Reasons'
    )

    # Format chart and data labels
    fig_driver.update_layout(
        yaxis={'categoryorder': 'total ascending'}
    )

    fig_driver.update_traces(
        texttemplate='%{x:,.0f}',
        textposition='outside',
        cliponaxis=False,
        textfont_size=14,
        textfont_color=COLORS['primary']
    )

    st.plotly_chart(
        fig_driver,
        use_container_width=True
    )
# Analyze incomplete ride reasons
incomplete_reasons = (
    filtered.loc[
        filtered['booking_status'] == 'Incomplete',
        'incomplete_rides_reason'
    ]
    .value_counts()
    .rename_axis('Reason')
    .reset_index(name='Bookings')
)

# Display incomplete ride reasons
st.markdown('**Incomplete Ride Reasons**')

if not incomplete_reasons.empty:

    # Calculate the percentage of recorded reasons
    incomplete_reasons['Share (%)'] = (
        incomplete_reasons['Bookings']
        / incomplete_reasons['Bookings'].sum() * 100
    ).round(1)

    st.dataframe(
        incomplete_reasons,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info('No incomplete ride reasons match the selected filters.')

# Display dynamic analytical insights
# CSS styling for insight titles
st.markdown("""
<style>
.st-key-key_insights [data-testid="stMetricLabel"] p,
.st-key-key_insights [data-testid="stCaptionContainer"] p {
    font-size: 18px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

with st.container(key='key_insights'):
    st.subheader('Key Insights')
    insight_1 = leading_unsuccessful_status(filtered)
    insight_2 = highest_cancellation_volume(filtered)
    insight_3 = highest_cancellation_rate(filtered)

    left, right = st.columns(2)

    with left:
        with st.container(border=True):
            st.metric(
                'Leading Unsuccessful Status',
                insight_1['value']
            )
            st.markdown(insight_1['description'])

    with right:
        with st.container(border=True):
            st.metric(
                'Highest Cancellation Volume',
                insight_2['value']
            )
            st.markdown(insight_2['description'])

    left, right = st.columns(
        2,
        vertical_alignment='top'
    )

    with left:
        with st.container(border=True, height='stretch'):
            st.metric(
                'Highest Cancellation Rate',
                insight_3['value']
            )
            st.markdown(insight_3['description'])
    with right:
        insight_4 = top_cancellation_reasons(filtered)

        with st.container(border=True, height='stretch'):

            st.caption('Top Cancellation Reasons')

            c1, c2 = st.columns(2)

            with c1:
                st.metric('Customer', insight_4['customer_value'])
                st.markdown(insight_4['customer_reason'])

            with c2:
                st.metric('Driver', insight_4['driver_value'])
                st.markdown(insight_4['driver_reason'])
    insight_5 = monthly_performance(filtered)

    with st.container(border=True):

        st.caption('Monthly Performance')

        if insight_5['available']:

            c1, c2, c3 = st.columns(3)

            with c1:
                st.metric('Best Month', insight_5['best_rate'])
                st.markdown(insight_5['best_month'])

            with c2:
                st.metric('Worst Month', insight_5['worst_rate'])
                st.markdown(insight_5['worst_month'])

            with c3:
                st.metric('Performance Gap', insight_5['gap'])
                st.markdown('Percentage points')

            st.caption(
                'Comparison of monthly completion rates '
                'within the selected period.'
            )

        else:
            st.markdown(insight_5['description'])

# Display dynamic business recommendations
st.subheader('Business Recommendations')

st.caption(
    'Recommended actions based on the selected data.'
)

recommendations = generate_recommendations(filtered)

for i, recommendation in enumerate(recommendations, start=1):

    with st.container(border=True):

        st.markdown(
            f"#### {i}. {recommendation['title']}"
        )

        st.markdown(recommendation['description'])

st.caption(
    'These recommendations are proposed business actions '
    'and require further validation before implementation.'
)

# Supporting data and export
with st.expander('Supporting Data & Export', expanded=False):

    st.markdown('**Monthly Booking Growth**')

    monthly['Growth (%)'] = monthly['Bookings'].pct_change() * 100

    st.dataframe(
        monthly,
        use_container_width=True,
        hide_index=True
    )

    st.markdown('**Filtered Data**')

    st.caption(
        'Preview of up to 1,000 records. '
        'The CSV download includes all filtered records.'
    )

    st.dataframe(
        filtered.head(1000),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        'Download filtered data as CSV',
        filtered.to_csv(index=False).encode('utf-8'),
        'uber_filtered_data.csv',
        'text/csv'
    )


