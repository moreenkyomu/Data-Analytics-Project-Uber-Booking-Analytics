import pandas as pd


# Recommendation 1: Protect key booking value contributors
def protect_value_contributors(completed):

    values = completed.groupby(
        'vehicle_type'
    )['booking_value'].sum(min_count=1).dropna()

    if values.empty or values.sum() <= 0:
        return {
            'title': 'Review Data Availability',
            'description': 'Insufficient booking value data.'
        }

    top_vehicle = values.idxmax()
    share = values.max() / values.sum() * 100

    return {
        'title': f'Protect Booking Value in {top_vehicle}',
        'description': (
            f'{top_vehicle} contributes {share:.1f}% of total '
            'completed booking value. Prioritize service reliability '
            'and monitor booking completion in this category.'
        )
    }


# Recommendation 2: Prioritize cancellation reduction
def prioritize_value_opportunity(opportunity):
    # Check whether all opportunity estimates are available
    if opportunity['Estimated_Opportunity'].isna().any():
        return {
            'title': 'Improve Booking Value Data Availability',
            'description': (
                'Collect sufficient completed booking value data '
                'before prioritizing vehicle categories for '
                'cancellation reduction.'
            )
        }

    values = opportunity[
        'Estimated_Opportunity'
    ].dropna()

    if values.empty or values.sum() <= 0:
        return {
            'title': 'Review Cancellation Reduction Scenario',
            'description': (
                'No positive booking value opportunity is '
                'estimated under the current scenario.'
            )
        }

    top_vehicle = values.idxmax()
    top_value = values.max()

    return {
        'title': f'Prioritize Cancellation Reduction in {top_vehicle}',
        'description': (
            f'{top_vehicle} offers the highest estimated '
            f'booking value opportunity of {top_value:,.0f}. '
            'Investigate cancellation reasons and evaluate '
            'targeted operational improvements.'
        )
    }


# Recommendation 3: Evaluate growth opportunities
def evaluate_growth_opportunity(
    total_value,
    estimated_opportunity,
    reduction_pct
):

    if total_value <= 0 or pd.isna(estimated_opportunity):
        return {
            'title': 'Validate Growth Potential',
            'description': (
                'Insufficient data to evaluate potential growth.'
            )
        }

    if reduction_pct == 0:
        return {
            'title': 'Explore Alternative Scenarios',
            'description': (
                'Increase the cancellation reduction percentage '
                'to evaluate potential booking value improvements.'
            )
        }

    increase = estimated_opportunity / total_value * 100

    return {
        'title': 'Evaluate the Cancellation Reduction Strategy',
        'description': (
            f'A {reduction_pct}% reduction in cancellations '
            f'could increase completed booking value by '
            f'{increase:.2f}%. Evaluate implementation costs '
            'and operational feasibility before setting targets.'
        )
    }


# Recommendation 4: Review booking value drivers
def review_value_drivers(correlation):

    if pd.isna(correlation):
        description = (
            'Collect sufficient valid observations before '
            'evaluating booking value drivers.'
        )

    elif abs(correlation) < 0.1:
        description = (
            f'The correlation coefficient of {correlation:.3f} '
            'indicates no meaningful linear relationship between '
            'ride distance and booking value. Investigate other '
            'potential factors, including vehicle type, pickup '
            'location and booking time.'
        )

    elif abs(correlation) < 0.3:
        description = (
            f'The correlation coefficient of {correlation:.3f} '
            'indicates a weak linear relationship. Consider '
            'additional variables when analyzing booking value.'
        )

    else:
        description = (
            f'The correlation coefficient of {correlation:.3f} '
            'suggests a linear association. Investigate whether '
            'ride distance provides useful predictive information '
            'alongside other booking characteristics.'
        )

    return {
        'title': 'Investigate Booking Value Drivers',
        'description': description
    }


# Generate all dynamic recommendations
def generate_value_recommendations(
    completed,
    opportunity,
    total_value,
    estimated_opportunity,
    reduction_pct,
    correlation
):

    return [
        protect_value_contributors(completed),

        prioritize_value_opportunity(opportunity),

        evaluate_growth_opportunity(
            total_value,
            estimated_opportunity,
            reduction_pct
        ),

        review_value_drivers(correlation)
    ]