import pandas as pd

def normalize_month(df):
    # Optional: standardize month names
    df['month'] = df['month'].str.capitalize()
    return df

def filter_sales(df, month=None, region=None, product=None):
    filtered = df.copy()
    if month:
        filtered = filtered[filtered['month'] == month]
    if region:
        filtered = filtered[filtered['region'] == region]
    if product:
        filtered = filtered[filtered['product'] == product]
    return filtered

def aggregate(df, by, metric='total_sales', agg='sum'):
    if agg == 'sum':
        return df.groupby(by, as_index=False)[metric].sum()
    elif agg == 'mean':
        return df.groupby(by, as_index=False)[metric].mean()
    return df

def compare_two(df, left_filter, right_filter, by='month'):
    left_df = filter_sales(df, **left_filter)
    right_df = filter_sales(df, **right_filter)
    left_agg = aggregate(left_df, by)
    right_agg = aggregate(right_df, by)
    return left_agg, right_agg
