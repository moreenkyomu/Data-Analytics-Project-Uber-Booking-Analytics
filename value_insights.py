import pandas as pd


# Insight 1: Leading booking value contributor
def leading_value_contributor(completed):

    values = completed.groupby(
        'vehicle_type'
    )['booking_value'].sum(min_count=1).dropna()

    if values.empty or values.sum() <= 0:
        return {
            'value': 'N/A',
            'description': 'No available booking value.'
        }

    top_vehicle = values.idxmax()
    top_value = values.max()
    share = top_value / values.sum() * 100

    return {
        'value': top_vehicle,
        'description': (
            f'{top_value:,.0f} in completed booking value, '
            f'accounting for {share:.1f}% of the total.'
        )
    }


# Insight 2: Highest average booking value
def highest_average_value(completed):

    averages = completed.groupby(
        'vehicle_type'
    )['booking_value'].mean().dropna()

    if averages.empty:
        return {
            'value': 'N/A',
            'description': 'No available booking value.'
        }

    top_vehicle = averages.idxmax()
    top_average = averages.max()

    overall_average = completed['booking_value'].mean()

    difference = (
        (top_average / overall_average - 1) * 100
        if overall_average > 0 else 0
    )

    return {
        'value': f'{top_average:,.2f}',
        'description': (
            f'{top_vehicle} has the highest average booking value, '
            f'{difference:.1f}% above the overall average.'
        )
    }


# Insight 3: Highest booking value opportunity
def highest_value_opportunity(opportunity):

    # Check whether all opportunity estimates are available
    if opportunity['Estimated_Opportunity'].isna().any():
        return {
            'value': 'N/A',
            'description': (
                'Insufficient completed booking value data '
                'to compare all vehicle categories.'
            )
        }
    values = opportunity[
        'Estimated_Opportunity'
    ].dropna()

    if values.empty or values.sum() <= 0:
        return {
            'value': 'N/A',
            'description': 'No positive estimated opportunity under the selected scenario.'
        }

    top_vehicle = values.idxmax()
    top_value = values.max()
    share = top_value / values.sum() * 100

    return {
        'value': top_vehicle,
        'description': (
            f'{top_value:,.0f} in estimated booking value opportunity, '
            f'accounting for {share:.1f}% of the total estimated opportunity.'
        )
    }


# Insight 4: Potential booking value increase
def potential_value_increase(
    total_value,
    estimated_opportunity,
    reduction_pct
):

    if total_value <= 0 or pd.isna(estimated_opportunity):
        return {
            'value': 'N/A',
            'description': 'Insufficient data to estimate potential growth.'
        }

    increase = estimated_opportunity / total_value * 100

    return {
        'value': f'{increase:.2f}%',
        'description': (
            f'A {reduction_pct}% reduction in cancellations '
            f'could generate an estimated additional booking value '
            f'of {estimated_opportunity:,.0f}.'
        )
    }

