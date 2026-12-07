import pandas as pd


# Identify the leading unsuccessful booking status
def leading_unsuccessful_status(filtered):

    unsuccessful = filtered[
        filtered['booking_status'] != 'Completed'
    ]

    if unsuccessful.empty:
        return {
            'value': 'N/A',
            'description': 'No unsuccessful bookings in the selected segment.'
        }

    status_counts = unsuccessful['booking_status'].value_counts()

    top_status = status_counts.idxmax()
    top_count = status_counts.max()

    share = top_count / len(unsuccessful) * 100

    return {
        'value': f'{share:.1f}%',
        'description': (
            f'{top_status} accounts for the largest share '
            f'of unsuccessful bookings ({top_count:,} bookings).'
        )
    }

# Identify the vehicle with the highest cancellation volume
def highest_cancellation_volume(filtered):

    cancelled = filtered[filtered['cancelled']]

    if cancelled.empty:
        return {
            'value': 'N/A',
            'description': 'No cancellations in the selected segment.'
        }

    vehicle_counts = cancelled['vehicle_type'].value_counts()

    top_vehicle = vehicle_counts.idxmax()
    top_count = vehicle_counts.max()

    share = top_count / len(cancelled) * 100

    return {
        'value': top_vehicle,
        'description': (
            f'{top_count:,} cancelled bookings, accounting '
            f'for {share:.1f}% of all cancellations.'
        )
    }


# Identify the vehicle with the highest cancellation rate
def highest_cancellation_rate(filtered):

    if filtered.empty:
        return {
            'value': 'N/A',
            'description': 'No bookings in the selected segment.'
        }

    vehicle_rates = filtered.groupby('vehicle_type').agg(
        Total_Bookings=('booking_id', 'size'),
        Cancelled_Bookings=('cancelled', 'sum')
    )

    vehicle_rates['Cancellation_Rate'] = (
        vehicle_rates['Cancelled_Bookings']
        / vehicle_rates['Total_Bookings'] * 100
    )

    top_vehicle = vehicle_rates['Cancellation_Rate'].idxmax()

    top_rate = vehicle_rates['Cancellation_Rate'].max()

    top_total = vehicle_rates.loc[top_vehicle, 'Total_Bookings']

    top_cancelled = vehicle_rates.loc[top_vehicle, 'Cancelled_Bookings']

    if top_rate == 0:
        return {
            'value': '0.0%',
            'description': 'No cancellations in the selected segment.'
        }

    return {
        'value': f'{top_rate:.1f}%',
        'description': (
            f'{top_vehicle}: {top_cancelled:,} cancellations '
            f'out of {top_total:,} total bookings.'
        )
    }

# Identify the leading cancellation reasons
def top_cancellation_reasons(filtered):

    customer_reasons = filtered.loc[
        filtered['booking_status'] == 'Cancelled by Customer',
        'reason_for_cancelling_by_customer'
    ].value_counts()

    driver_reasons = filtered.loc[
        filtered['booking_status'] == 'Cancelled by Driver',
        'driver_cancellation_reason'
    ].value_counts()

    results = {}

    if not customer_reasons.empty:

        customer_share = (
            customer_reasons.max()
            / customer_reasons.sum() * 100
        )

        results['customer_value'] = f'{customer_share:.1f}%'
        results['customer_reason'] = customer_reasons.idxmax()

    else:
        results['customer_value'] = 'N/A'
        results['customer_reason'] = 'No recorded reasons.'

    if not driver_reasons.empty:

        driver_share = (
            driver_reasons.max()
            / driver_reasons.sum() * 100
        )

        results['driver_value'] = f'{driver_share:.1f}%'
        results['driver_reason'] = driver_reasons.idxmax()

    else:
        results['driver_value'] = 'N/A'
        results['driver_reason'] = 'No recorded reasons.'

    return results

# Identify the best and worst monthly performance
def monthly_performance(filtered):

    monthly = filtered.groupby('month').agg(
        Total_Bookings=('booking_id', 'size'),
        Completed_Bookings=('completed', 'sum')
    )

    if len(monthly) < 2:
        return {
            'available': False,
            'description': (
                'At least two months are required '
                'to compare monthly performance.'
            )
        }

    monthly['Completion_Rate'] = (
        monthly['Completed_Bookings']
        / monthly['Total_Bookings'] * 100
    )

    best_month = monthly['Completion_Rate'].idxmax()
    worst_month = monthly['Completion_Rate'].idxmin()

    best_rate = monthly['Completion_Rate'].max()
    worst_rate = monthly['Completion_Rate'].min()

    gap = best_rate - worst_rate

    if gap == 0:
        return {
            'available': False,
            'description': (
                'Completion rates are identical '
                'across the selected months.'
            )
        }

    return {
        'available': True,
        'best_month': pd.to_datetime(best_month).strftime('%B %Y'),
        'worst_month': pd.to_datetime(worst_month).strftime('%B %Y'),
        'best_rate': f'{best_rate:.1f}%',
        'worst_rate': f'{worst_rate:.1f}%',
        'gap': f'{gap:.2f} pp'
    }