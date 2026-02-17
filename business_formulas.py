import pandas as pd

# 🔌 Formula Registry
FORMULA_REGISTRY = {}


def formula(name):
    def decorator(func):
        FORMULA_REGISTRY[name.lower()] = func
        return func
    return decorator


# ----------------------------
# Utility Validators
# ----------------------------

def validate_columns(df, required_columns):
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")


def safe_divide(numerator, denominator):
    if denominator == 0:
        return 0
    return numerator / denominator


# ----------------------------
# Business KPIs
# ----------------------------

@formula("revpar")
def calculate_revpar(df):
    required = ["room_revenue", "available_rooms"]
    validate_columns(df, required)

    total_revenue = df["room_revenue"].sum()
    total_rooms = df["available_rooms"].sum()

    return round(safe_divide(total_revenue, total_rooms), 2)


@formula("occupancy rate")
def calculate_occupancy(df):
    required = ["rooms_sold", "available_rooms"]
    validate_columns(df, required)

    total_sold = df["rooms_sold"].sum()
    total_rooms = df["available_rooms"].sum()

    return round(safe_divide(total_sold, total_rooms) * 100, 2)


@formula("adr")
def calculate_adr(df):
    required = ["room_revenue", "rooms_sold"]
    validate_columns(df, required)

    total_revenue = df["room_revenue"].sum()
    total_sold = df["rooms_sold"].sum()

    return round(safe_divide(total_revenue, total_sold), 2)


@formula("profit margin")
def calculate_profit_margin(df):
    required = ["profit", "revenue"]
    validate_columns(df, required)

    total_profit = df["profit"].sum()
    total_revenue = df["revenue"].sum()

    return round(safe_divide(total_profit, total_revenue) * 100, 2)


@formula("roi")
def calculate_roi(df):
    required = ["gain", "investment"]
    validate_columns(df, required)

    total_gain = df["gain"].sum()
    total_investment = df["investment"].sum()

    return round(safe_divide(total_gain, total_investment) * 100, 2)


# ----------------------------
# Formula Runner
# ----------------------------

def run_formula(query, df):
    query_lower = query.lower()

    for name, func in FORMULA_REGISTRY.items():
        if name in query_lower:
            return {
                "type": "formula",
                "formula_name": name,
                "value": func(df)
            }

    return None
