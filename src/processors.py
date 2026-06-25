import pandas as pd
import numpy as np


def compute_market_features(df, k=3):
    """
    Calculates rolling Volatility and EWMA for each asset independently.
    Preserves original DataFrame structure via vectorized transformations.
    """
    # Create a deep copy to prevent mutating the original input data matrix
    processed_df = df.copy()

    # Calculate Exponentially Weighted Moving Average
    processed_df['EWMA'] = processed_df.groupby('Asset_ID')['Price'].transform(
        lambda x: x.ewm(span=k, adjust=False).mean()
    )

    # Calculate Rolling Volatility (Standard Deviation)
    processed_df['Volatility'] = processed_df.groupby('Asset_ID')['Price'].transform(
        lambda x: x.rolling(window=k).std()
    )

    return processed_df


def heal_flash_crashes(df):
    """
    Scans for >10% 1-minute drops and replaces outliers with the
    preceding 5-minute rolling median.
    """
    cleaned_df = df.copy()

    # 1. Compute 1-minute rate of change
    pct_change = cleaned_df.groupby('Asset_ID')['Price'].transform(
        lambda x: x.pct_change(1)
    )

    # 2. Build shifted lookback median to prevent outlier contamination
    lookback_median = cleaned_df.groupby('Asset_ID')['Price'].transform(
        lambda x: x.rolling(window=5, min_periods=1).median().shift(1)
    ).fillna(cleaned_df['Price'])

    # 3. Vectorized replacement conditional map
    cleaned_df['Price'] = np.where(
        pct_change < -0.10,
        lookback_median,
        cleaned_df['Price']
    )

    return cleaned_df