
# ============================================================
# UBER RIDE ANALYTICS 2024
# SHARED VISUAL DESIGN CONFIGURATION
# Team: Ekaterina & Maureen
# ============================================================

# 1. GENERAL APPLICATION COLORS

COLORS = {
    "primary": "#20252B",         # Headings and primary text
    "completed": "#21867A",       # Completed bookings
    "cancelled": "#D65A54",       # Cancelled bookings
    "no_driver": "#D99A32",       # No driver found
    "booking_value": "#3478B8",   # Financial / booking value KPIs
    "secondary": "#8293A5",       # Secondary information
    "background": "#FFFFFF",      # Application background
    "cards": "#F3F5F7",           # KPI cards and filter panels
    "grid": "#E1E5E9",            # Chart grid lines
    "border": "#D5DCE3"           # Card and chart borders
}


# 2. BOOKING STATUS COLORS

STATUS_COLORS = {
    'Completed': '#21867A',
    'Cancelled by Customer': '#D65A54',
    'Cancelled by Driver': '#A83F45',
    'No Driver Found': '#D99A32',
    'Incomplete': '#8293A5'}


# 3. VEHICLE TYPE COLORS

VEHICLE_COLORS = {
    "Go Mini": "#3478B8",
    "Go Sedan": "#55A6C8",
    "UberXL": "#7765B5",
    "Premier Sedan": "#A77AC5",
    "Auto": "#21867A",
    "eBike": "#D99A32",  # Amber
    "Bike": "#B77928"    # Dark amber
}


# 4. KPI COLORS

KPI_COLORS = {
    "Total Bookings": COLORS["primary"],
    "Completion Rate": COLORS["completed"],
    "Cancellation Rate": COLORS["cancelled"],
    "No Driver Found Rate": COLORS["no_driver"],
    "Completed Booking Value": COLORS["booking_value"],
    "Average Booking Value": COLORS["booking_value"],
    "Value per Distance Unit": COLORS["booking_value"],
    "Value per Ride Hour": COLORS["booking_value"],
    "Customer Rating": "#7765B5",
    "Driver Rating": "#55A6C8"
}


# 5. MATPLOTLIB CHART SETTINGS

CHART_STYLE = {
    "figure_size": (10, 5),
    "title_size": 14,
    "label_size": 11,
    "tick_size": 10,
    "dpi": 120
}


# 6. APPLY STANDARD MATPLOTLIB STYLE

def apply_chart_style():
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        "figure.figsize": CHART_STYLE["figure_size"],
        "figure.dpi": CHART_STYLE["dpi"],
        "figure.facecolor": COLORS["background"],
        "axes.facecolor": COLORS["background"],
        "axes.edgecolor": COLORS["border"],
        "axes.labelcolor": COLORS["primary"],
        "text.color": COLORS["primary"],
        "xtick.color": COLORS["primary"],
        "ytick.color": COLORS["primary"],
        "axes.titlesize": CHART_STYLE["title_size"],
        "axes.labelsize": CHART_STYLE["label_size"],
        "xtick.labelsize": CHART_STYLE["tick_size"],
        "ytick.labelsize": CHART_STYLE["tick_size"],
        "grid.color": COLORS["grid"],
        "grid.alpha": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False
    })
