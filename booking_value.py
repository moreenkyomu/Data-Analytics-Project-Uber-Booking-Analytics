import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from style_config import COLORS, VEHICLE_COLORS
from value_insights import (leading_value_contributor, highest_average_value, highest_value_opportunity, potential_value_increase)
from value_recommendations import generate_value_recommendations


# Page title
st.header('Booking Value & Opportunities')

st.caption(
    '2024 NCR booking data | Booking value performance '
    'and potential improvement opportunities'
)

# Retrieve shared datasets from the main application
data = st.session_state['cleaned_data']
filtered = st.session_state['filtered_data']

# Display dataset loading information
st.sidebar.success('Dataset loaded successfully!')
st.sidebar.write('Total records:', len(data))

# Validate filtered dataset
if filtered.empty:
    st.warning('No records match the selected filters.')
    st.stop()


# Select completed bookings
completed = filtered[filtered['completed']].copy()


# Calculate booking value KPIs
total_value = completed['booking_value'].sum()

average_value = completed['booking_value'].mean()

# Use completed bookings with valid value and distance
valid_distance = completed.dropna(
    subset=['booking_value', 'ride_distance']
)

valid_distance = valid_distance[
    valid_distance['ride_distance'] > 0
]

total_distance = valid_distance['ride_distance'].sum()

value_per_distance = (
    valid_distance['booking_value'].sum() / total_distance
    if total_distance > 0 else np.nan
)


# Reserve space for financial KPIs
kpi_container = st.container()


# Scenario analysis
with st.container(border=True):

    st.subheader('Scenario Analysis')

    reduction_pct = st.slider(
        'Cancellation Reduction (%)',
        min_value=0,
        max_value=100,
        value=10,
        step=5
    )

    st.caption(
        'Explore the potential booking value associated '
        'with a hypothetical reduction in cancellations.'
    )

# Calculate average completed booking value by vehicle
average_by_vehicle = completed.groupby(
    'vehicle_type'
)['booking_value'].mean()


# Calculate cancellations by vehicle
cancelled_by_vehicle = filtered[
    filtered['cancelled']
].groupby('vehicle_type').size()


# Combine vehicle-level statistics
opportunity = pd.DataFrame({
    'Cancelled_Bookings': cancelled_by_vehicle,
    'Average_Booking_Value': average_by_vehicle
})

opportunity['Cancelled_Bookings'] = (
    opportunity['Cancelled_Bookings'].fillna(0)
)


# Estimate potential booking value
opportunity['Estimated_Opportunity'] = (
    opportunity['Cancelled_Bookings']
    * reduction_pct / 100
    * opportunity['Average_Booking_Value']
)

# Set opportunity to zero when no cancellations exist
opportunity.loc[
    opportunity['Cancelled_Bookings'] == 0,
    'Estimated_Opportunity'
] = 0

# Set opportunity to zero under the zero-reduction scenario
if reduction_pct == 0:
    opportunity['Estimated_Opportunity'] = 0.0

# Identify vehicle categories without a valid estimate
missing_opportunity = opportunity[
    'Estimated_Opportunity'
].isna()

# Calculate total estimated opportunity
if reduction_pct == 0 or cancelled_by_vehicle.empty:
    estimated_opportunity = 0.0
elif missing_opportunity.any():
    estimated_opportunity = np.nan
else:
    estimated_opportunity = opportunity[
        'Estimated_Opportunity'
    ].sum()

# Warn about unavailable opportunity estimates
if missing_opportunity.any():
    missing_vehicles = ', '.join(
        opportunity.index[missing_opportunity].astype(str)
    )

    st.warning(
        'The total booking value opportunity cannot be '
        'estimated because completed booking value data '
        f'is unavailable for: {missing_vehicles}.'
    )

# Display financial KPIs
with kpi_container:

    st.subheader('Key Performance Indicators')

    k1, k2, k3, k4 = st.columns(4)

    k1.metric(
        'Completed Booking Value',
        f'{total_value:,.0f}'
        if completed['booking_value'].notna().any() else 'N/A',
        border=True,
        help='Total booking value of completed rides.'
    )

    k2.metric(
        'Average Booking Value',
        f'{average_value:,.2f}'
        if pd.notna(average_value) else 'N/A',
        border=True,
        help='Average booking value per completed ride.'
    )

    k3.metric(
        'Value per Distance Unit',
        f'{value_per_distance:,.2f}'
        if pd.notna(value_per_distance) else 'N/A',
        border=True,
        help='Completed booking value divided by valid ride distance.'
    )

    k4.metric(
        'Estimated Booking Value Opportunity',
        f'{estimated_opportunity:,.0f}'
        if pd.notna(estimated_opportunity) else 'N/A',
        border=True,
        help='Estimated additional booking value under the selected cancellation reduction scenario.'
    )

    st.caption(
        'All KPIs reflect the selected filters. '
        'Booking value opportunity is a hypothetical estimate, '
        'not actual lost revenue or profit.'
    )

# Aggregate completed booking value by vehicle type
value_by_vehicle = completed.groupby(
    'vehicle_type'
)['booking_value'].sum(min_count=1).reset_index(
    name='Completed Booking Value'
)

# Calculate contribution to total booking value
value_by_vehicle['Share (%)'] = (
    value_by_vehicle['Completed Booking Value']
    / total_value * 100
    if total_value > 0 else np.nan
)

# Sort vehicle categories
value_by_vehicle = value_by_vehicle.sort_values(
    'Completed Booking Value',
    ascending=False
)

# Booking value analysis
st.subheader('Booking Value Analysis')

left, right = st.columns(2)

with left:

    st.markdown('**Completed Booking Value by Vehicle Type**')

    fig_value = px.bar(
        value_by_vehicle,
        x='Completed Booking Value',
        y='vehicle_type',
        orientation='h',
        color_discrete_sequence=[COLORS['booking_value']],
        text='Completed Booking Value',
        hover_data={'Share (%)': ':.1f'},
        labels={'vehicle_type': 'Vehicle Type'}
    )

    fig_value.update_layout(
        yaxis={
            'categoryorder': 'total ascending',
            'tickfont': {
                'size': 14,
                'color': COLORS['primary']
            }
        }
    )

    fig_value.update_traces(
        texttemplate='%{x:,.0f}',
        textposition='outside',
        cliponaxis=False,
        textfont_size=14,
        textfont_color=COLORS['primary']
    )

    if total_value > 0:
        fig_value.update_xaxes(
            range=[
                0,
                value_by_vehicle['Completed Booking Value'].max() * 1.20
            ]
        )

    st.plotly_chart(
        fig_value,
        use_container_width=True
    )

# Prepare opportunity data for visualization
opportunity_chart = opportunity.reset_index()

opportunity_chart = opportunity_chart.sort_values(
    'Estimated_Opportunity',
    ascending=False
)

with right:

    st.markdown(
        '**Estimated Booking Value Opportunity by Vehicle Type**'
    )

    fig_opportunity = px.bar(
        opportunity_chart,
        x='Estimated_Opportunity',
        y='vehicle_type',
        orientation='h',
        color_discrete_sequence=[COLORS['completed']],
        text='Estimated_Opportunity',
        hover_data={
            'Cancelled_Bookings': ':,.0f',
            'Average_Booking_Value': ':,.2f'
        },
        labels={
            'vehicle_type': 'Vehicle Type',
            'Estimated_Opportunity': 'Estimated Booking Value Opportunity',
            'Cancelled_Bookings': 'Cancelled Bookings',
            'Average_Booking_Value': 'Average Booking Value'
        }
    )

    fig_opportunity.update_layout(
        yaxis={
            'categoryorder': 'total ascending',
            'tickfont': {
                'size': 14,
                'color': COLORS['primary']
            }
        }
    )

    fig_opportunity.update_traces(
        texttemplate='%{x:,.0f}',
        textposition='outside',
        cliponaxis=False,
        textfont_size=14,
        textfont_color=COLORS['primary']
    )

    if estimated_opportunity > 0:
        fig_opportunity.update_xaxes(
            range=[
                0,
                opportunity_chart['Estimated_Opportunity'].max() * 1.20
            ]
        )

    st.plotly_chart(
        fig_opportunity,
        use_container_width=True
    )

# Prepare data for distance and booking value analysis
scatter = completed[
    ['ride_distance', 'booking_value', 'vehicle_type']
].dropna()

# Limit the sample size for better visualization performance
if len(scatter) > 5000:
    scatter = scatter.sample(
        5000,
        random_state=42
    )


# Analyze the relationship between distance and booking value
st.subheader('Ride Distance & Booking Value Analysis')

fig_scatter = px.scatter(
    scatter,
    x='ride_distance',
    y='booking_value',
    color='vehicle_type',
    color_discrete_map=VEHICLE_COLORS,
    opacity=0.5,
    render_mode='svg',
    labels={
        'ride_distance': 'Ride Distance',
        'booking_value': 'Booking Value',
        'vehicle_type': 'Vehicle Type'
    }
)

fig_scatter.update_layout(
    height=500,
    xaxis=dict(tickfont=dict(size=14)),
    yaxis=dict(tickfont=dict(size=14)),
    legend=dict(
        font=dict(size=14),
        orientation='h',
        y=-0.2
    )
)

st.plotly_chart(
    fig_scatter,
    use_container_width=True
)

st.caption(
    f'Based on {len(scatter):,} sampled completed bookings '
    'with available distance and booking value.'
)


# Prepare valid observations for correlation analysis
correlation_data = completed[
    ['ride_distance', 'booking_value']
].dropna()

# Calculate the number of valid observations
correlation_count = len(correlation_data)

# Calculate Pearson correlation for a sufficient sample
if correlation_count >= 30:
    correlation = correlation_data['ride_distance'].corr(
        correlation_data['booking_value']
    )
else:
    correlation = np.nan

# Interpret correlation strength dynamically
if correlation_count < 30:
    interpretation = (
        f'Insufficient observations ({correlation_count}). '
        'At least 30 valid observations are required '
        'for correlation interpretation.'
    )

elif pd.isna(correlation):
    interpretation = 'Correlation cannot be calculated.'

elif abs(correlation) < 0.1:
    interpretation = 'No meaningful linear relationship.'

elif abs(correlation) < 0.3:
    interpretation = 'Weak linear relationship.'

elif abs(correlation) < 0.7:
    interpretation = 'Moderate linear relationship.'

else:
    interpretation = 'Strong linear relationship.'


# Display correlation and interpretation
with st.container(border=True):

    left, right = st.columns([1, 2])

    with left:
        st.metric(
            'Distance–Booking Value Correlation',
            f'{correlation:.3f}'
            if pd.notna(correlation) else 'N/A'
        )

    with right:
        st.markdown('**Correlation Interpretation**')
        st.markdown(interpretation)


# CSS styling for insight titles
st.markdown("""
<style>
.st-key-value_insights [data-testid="stMetricLabel"] p {
    font-size: 18px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)


# Display dynamic booking value insights
with st.container(key='value_insights'):

    st.subheader('Key Insights')

    # Calculate dynamic insights
    insight_1 = leading_value_contributor(completed)

    insight_2 = highest_average_value(completed)

    insight_3 = highest_value_opportunity(opportunity)

    insight_4 = potential_value_increase(
        total_value,
        estimated_opportunity,
        reduction_pct
    )

    # First row of insight cards
    left, right = st.columns(2)

    with left:
        with st.container(border=True, height='stretch'):
            st.metric(
                'Leading Booking Value Contributor',
                insight_1['value']
            )
            st.markdown(insight_1['description'])

    with right:
        with st.container(border=True, height='stretch'):
            st.metric(
                'Highest Average Booking Value',
                insight_2['value']
            )
            st.markdown(insight_2['description'])

    # Second row of insight cards
    left, right = st.columns(2)

    with left:
        with st.container(border=True, height='stretch'):
            st.metric(
                'Highest Booking Value Opportunity',
                insight_3['value']
            )
            st.markdown(insight_3['description'])

    with right:
        with st.container(border=True, height='stretch'):
            st.metric(
                'Potential Booking Value Increase',
                insight_4['value']
            )
            st.markdown(insight_4['description'])

# Display dynamic business recommendations
st.subheader('Business Recommendations')

st.caption(
    'Recommended actions based on the selected data '
    'and cancellation reduction scenario.'
)

recommendations = generate_value_recommendations(
    completed,
    opportunity,
    total_value,
    estimated_opportunity,
    reduction_pct,
    correlation
)

for i, recommendation in enumerate(
    recommendations, start=1
):

    with st.container(border=True):

        st.markdown(
            f"#### {i}. {recommendation['title']}"
        )

        st.markdown(
            recommendation['description']
        )

st.caption(
    'These recommendations are proposed business actions '
    'and require further validation before implementation.'
)