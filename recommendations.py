import pandas as pd


# Generate recommendations based on cancellation performance
def cancellation_recommendation(filtered):

    unsuccessful = filtered[
        filtered['booking_status'] != 'Completed'
    ]

    if unsuccessful.empty:
        return {
            'title': 'Maintain Booking Performance',
            'description': (
                'No unsuccessful bookings were recorded. '
                'Maintain current operational practices.'
            )
        }

    status_counts = unsuccessful['booking_status'].value_counts()

    top_status = status_counts.idxmax()
    top_count = status_counts.max()

    share = top_count / len(unsuccessful) * 100

    actions = {
        'Cancelled by Driver': (
            'Investigate driver cancellation patterns and '
            'review booking acceptance practices.'
        ),
        'Cancelled by Customer': (
            'Review customer cancellation reasons and '
            'improve the booking experience.'
        ),
        'No Driver Found': (
            'Review driver availability and demand distribution.'
        ),
        'Incomplete': (
            'Investigate incomplete ride reasons and '
            'review service completion procedures.'
        )
    }

    action = actions.get(
        top_status,
        'Investigate the underlying operational issues.'
    )

    return {
        'title': f'Prioritize {top_status} Reduction',
        'description': (
            f'This status accounts for {share:.1f}% of '
            f'unsuccessful bookings ({top_count:,} bookings). '
            f'{action}'
        )
    }


# Generate vehicle performance recommendations
def vehicle_recommendation(filtered):

    if filtered.empty:
        return {
            'title': 'Vehicle Performance Optimization',
            'description': 'No bookings available for analysis.'
        }

    vehicle_stats = filtered.groupby('vehicle_type').agg(
        Total_Bookings=('booking_id', 'size'),
        Cancelled_Bookings=('cancelled', 'sum')
    )

    vehicle_stats['Cancellation_Rate'] = (
        vehicle_stats['Cancelled_Bookings']
        / vehicle_stats['Total_Bookings'] * 100
    )

    total_cancelled = vehicle_stats['Cancelled_Bookings'].sum()

    if total_cancelled == 0:
        return {
            'title': 'Maintain Vehicle Performance',
            'description': (
                'No cancellations were recorded '
                'in the selected segment.'
            )
        }

    top_volume_vehicle = (
        vehicle_stats['Cancelled_Bookings'].idxmax()
    )

    top_volume = (
        vehicle_stats['Cancelled_Bookings'].max()
    )

    top_rate_vehicle = (
        vehicle_stats['Cancellation_Rate'].idxmax()
    )

    top_rate = vehicle_stats['Cancellation_Rate'].max()

    min_rate = vehicle_stats['Cancellation_Rate'].min()

    rate_gap = top_rate - min_rate

    share = top_volume / total_cancelled * 100

    description = (
        f'Prioritize {top_volume_vehicle} for cancellation '
        f'reduction initiatives because it accounts for '
        f'{share:.1f}% of all cancellations '
        f'({top_volume:,} bookings). '
    )

    if len(vehicle_stats) > 1:

        if rate_gap >= 3:

            description += (
                f'Investigate {top_rate_vehicle}, which has '
                f'the highest cancellation rate ({top_rate:.1f}%). '
                f'The gap between vehicle categories is '
                f'{rate_gap:.2f} percentage points. '
                f'Review sample sizes before taking action.'
            )

        else:

            description += (
                f'Cancellation rates differ by only '
                f'{rate_gap:.2f} percentage points across '
                f'vehicle categories. Consider system-wide '
                f'improvements rather than targeting a single '
                f'vehicle category based on its rate alone.'
            )

    else:

        description += (
            'Select additional vehicle categories '
            'to compare relative performance.'
        )

    return {
        'title': 'Optimize Vehicle Performance',
        'description': description
    }


# Generate recommendations based on cancellation reasons
def cancellation_reason_recommendation(filtered):

    customer_reasons = filtered.loc[
        filtered['booking_status'] == 'Cancelled by Customer',
        'reason_for_cancelling_by_customer'
    ].value_counts()

    driver_reasons = filtered.loc[
        filtered['booking_status'] == 'Cancelled by Driver',
        'driver_cancellation_reason'
    ].value_counts()

    customer_actions = {
        'Wrong Address': (
            'Introduce pickup address validation '
            'and location confirmation.'
        ),
        'Change of plans': (
            'Review booking flexibility and '
            'customer cancellation policies.'
        ),
        'Driver is not moving towards pickup location': (
            'Improve pickup tracking and '
            'driver arrival notifications.'
        ),
        'Driver asked to cancel': (
            'Review driver cancellation practices '
            'and reporting procedures.'
        ),
        'AC is not working': (
            'Review vehicle maintenance and '
            'service quality requirements.'
        )
    }

    driver_actions = {
        'Customer related issue': (
            'Investigate customer-related incidents '
            'and improve communication procedures.'
        ),
        'The customer was coughing/sick': (
            'Review health and safety guidelines '
            'for drivers and customers.'
        ),
        'Personal & Car related issues': (
            'Review vehicle readiness and '
            'driver support procedures.'
        ),
        'More than permitted people in there': (
            'Improve passenger capacity communication '
            'during the booking process.'
        )
    }

    results = []

    if not customer_reasons.empty:

        top_customer = customer_reasons.idxmax()

        customer_share = (
            customer_reasons.max()
            / customer_reasons.sum() * 100
        )

        customer_action = customer_actions.get(
            top_customer,
            'Investigate this recorded cancellation reason.'
        )

        results.append(
            f'**Customer:** {top_customer} '
            f'({customer_share:.1f}% of recorded reasons). '
            f'{customer_action}'
        )

    if not driver_reasons.empty:

        top_driver = driver_reasons.idxmax()

        driver_share = (
            driver_reasons.max()
            / driver_reasons.sum() * 100
        )

        driver_action = driver_actions.get(
            top_driver,
            'Investigate this recorded cancellation reason.'
        )

        results.append(
            f'**Driver:** {top_driver} '
            f'({driver_share:.1f}% of recorded reasons). '
            f'{driver_action}'
        )

    if not results:
        results.append(
            'No recorded cancellation reasons '
            'are available for analysis.'
        )

    return {
        'title': 'Address Leading Cancellation Reasons',
        'description': '\n\n'.join(results)
    }


# Generate driver availability recommendations
def driver_availability_recommendation(filtered):

    if filtered.empty:
        return {
            'title': 'Driver Availability',
            'description': 'No bookings available for analysis.'
        }

    no_driver = filtered[
        filtered['booking_status'] == 'No Driver Found'
    ]

    no_driver_count = len(no_driver)

    no_driver_rate = (
        no_driver_count / len(filtered) * 100
    )

    if no_driver.empty:
        return {
            'title': 'Maintain Driver Availability',
            'description': (
                'No bookings with unavailable drivers '
                'were recorded in the selected segment.'
            )
        }

    description = (
        f'{no_driver_count:,} bookings ({no_driver_rate:.1f}% '
        f'of total bookings) could not be fulfilled '
        f'because no driver was available. '
    )

    location_counts = (
        no_driver['pickup_location'].value_counts()
    )

    if not location_counts.empty:

        top_location = location_counts.idxmax()
        top_location_count = location_counts.max()

        description += (
            f'Review driver coverage at {top_location}, '
            f'which recorded the highest number of '
            f'No Driver Found bookings '
            f'({top_location_count:,}). '
        )

    hourly_counts = no_driver['hour'].value_counts()

    if not hourly_counts.empty:

        peak_hour = int(hourly_counts.idxmax())

        description += (
            f'Investigate driver availability and '
            f'booking demand around {peak_hour:02d}:00.'
        )

    return {
        'title': 'Improve Driver Availability',
        'description': description
    }


# Combine all dynamic business recommendations
def generate_recommendations(filtered):

    return [
        cancellation_recommendation(filtered),
        vehicle_recommendation(filtered),
        cancellation_reason_recommendation(filtered),
        driver_availability_recommendation(filtered)
    ]