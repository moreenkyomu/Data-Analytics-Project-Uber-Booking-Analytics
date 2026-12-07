import pandas as pd

# Load the original dataset
raw = pd.read_excel(
    'Dataset_FinalProject_Group2.xlsx',
    sheet_name='ncr_ride_bookings'
)

# Remove duplicate booking IDs
df = raw.drop_duplicates(subset=['Booking ID'], keep='first')

# Validate record counts
print('Source Records:', len(raw))
print('Removed Duplicates:', len(raw) - len(df))
print('Cleaned Records:', len(df))
print('Remaining Duplicates:', df['Booking ID'].duplicated().sum())

# Validate booking status distribution
print('\nBooking Status Distribution:')
print(df['Booking Status'].value_counts())


# Validate operational KPIs
total_bookings = len(df)

completed_count = (df['Booking Status'] == 'Completed').sum()

cancelled_count = df['Booking Status'].isin([
    'Cancelled by Driver',
    'Cancelled by Customer'
]).sum()

no_driver_count = (df['Booking Status'] == 'No Driver Found').sum()

# Calculate operational rates
completion_rate = completed_count / total_bookings * 100
cancellation_rate = cancelled_count / total_bookings * 100
no_driver_rate = no_driver_count / total_bookings * 100

# Display validation results
print('\nOperational KPI Validation:')
print(f'Total Bookings: {total_bookings:,}')
print(f'Completion Rate: {completion_rate:.2f}%')
print(f'Cancellation Rate: {cancellation_rate:.2f}%')
print(f'No Driver Found Rate: {no_driver_rate:.2f}%')


# Select completed bookings
completed = df[df['Booking Status'] == 'Completed'].copy()

# Calculate completed booking value
total_value = completed['Booking Value'].sum()

# Calculate average booking value
average_value = completed['Booking Value'].mean()

# Select records with valid booking value and distance
valid_distance = completed.dropna(
    subset=['Booking Value', 'Ride Distance']
)

valid_distance = valid_distance[
    valid_distance['Ride Distance'] > 0
]

# Calculate booking value per distance unit
value_per_distance = (
    valid_distance['Booking Value'].sum()
    / valid_distance['Ride Distance'].sum()
)

# Display validation results
print('\nBooking Value KPI Validation:')
print(f'Completed Booking Value: {total_value:,.2f}')
print(f'Average Booking Value: {average_value:,.2f}')
print(f'Value per Distance Unit: {value_per_distance:,.2f}')


# Validate estimated booking value opportunity
reduction_pct = 10
total_opportunity = 0

print('\nEstimated Booking Value Opportunity:')

for vehicle in df['Vehicle Type'].unique():

    # Select bookings for the current vehicle type
    vehicle_data = df[df['Vehicle Type'] == vehicle]

    # Count cancelled bookings
    cancelled = vehicle_data['Booking Status'].isin([
        'Cancelled by Driver',
        'Cancelled by Customer'
    ]).sum()

    # Calculate average completed booking value
    avg_value = vehicle_data.loc[
        vehicle_data['Booking Status'] == 'Completed',
        'Booking Value'
    ].mean()

    # Calculate estimated opportunity
    opportunity = cancelled * reduction_pct / 100 * avg_value

    total_opportunity += opportunity

    print(f'{vehicle}: {opportunity:,.2f}')

print(f'\nCancellation Reduction: {reduction_pct}%')
print(f'Total Estimated Opportunity: {total_opportunity:,.2f}')

print(
    f'Potential Booking Value Increase: '
    f'{total_opportunity / total_value * 100:.2f}%'
)