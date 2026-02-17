import pandas as pd


# ----------------------------
# Detect Aggregation Type
# ----------------------------

def detect_aggregation(query):
    query = query.lower()

    if "total" in query or "sum" in query:
        return "sum"
    if "average" in query or "mean" in query:
        return "mean"
    if "min" in query:
        return "min"
    if "max" in query:
        return "max"
    if "count" in query:
        return "count"

    return None


# ----------------------------
# Detect Column Dynamically
# ----------------------------

def find_column(query, df):
    query_lower = query.lower()

    for col in df.columns:
        if col.lower() in query_lower:
            return col

    return None


# ----------------------------
# Detect Group By (optional)
# ----------------------------

def detect_groupby(query, df):
    query_lower = query.lower()

    for col in df.columns:
        if f"by {col.lower()}" in query_lower:
            return col

    return None


# ----------------------------
# Run Analytics
# ----------------------------

def run_analytics(query, df):
    if df is None:
        return None

    agg = detect_aggregation(query)
    column = find_column(query, df)
    groupby_col = detect_groupby(query, df)

    if not agg or not column:
        return None

    try:
        if groupby_col:
            result = df.groupby(groupby_col)[column].agg(agg)
            return {
                "type": "grouped",
                "data": result.reset_index()
            }

        else:
            if agg == "count":
                value = df[column].count()
            else:
                value = getattr(df[column], agg)()

            return {
                "type": "single_value",
                "value": round(float(value), 2)
            }

    except Exception:
        return None
