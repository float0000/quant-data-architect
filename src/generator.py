import pandas as pd
import numpy as np

# Global architectural defaults grounded in June 2026 market ranges
DEFAULT_PRICES = {
    'AAPL': 296.0,
    'BTC': 62400.0,
    'ETH': 2000.0
}

DEFAULT_VOLUMES = {
    'AAPL': 50000,
    'BTC': 120,
    'ETH': 450
}


def generate_trade_data(start_date, periods, freq, assets, price_baselines=None, volume_baselines=None):
    """
    Synthesizes a structured Long-Format financial DataFrame indexed by (Timestamp, Asset_ID).

    Parameters:
        start_date (str): Starting timestamp for the simulation (e.g., '2026-06-22 09:30:00')
        periods (int): Number of time increments to generate
        freq (str): Pandas time frequency string ('min', 'S', 'H')
        assets (list): Tickers to include in the dataset
        price_baselines (dict): Optional custom starting prices for the assets
        volume_baselines (dict): Optional custom baseline volumes for the assets
    """
    # Fallback to global defaults if no specific configuration is passed
    if price_baselines is None:
        price_baselines = DEFAULT_PRICES
    if volume_baselines is None:
        volume_baselines = DEFAULT_VOLUMES

    # --- SAFETY LAYER: FAIL-FAST ARCHITECTURE ---
    # Validate that every requested asset has a baseline configuration mapping
    missing_prices = [asset for asset in assets if asset not in price_baselines]
    missing_volumes = [asset for asset in assets if asset not in volume_baselines]

    if missing_prices or missing_volumes:
        raise ValueError(
            f"Configuration Error: Missing baselines for assets.\n"
            f"Missing Prices Lookups: {missing_prices}\n"
            f"Missing Volumes Lookups: {missing_volumes}\n"
            f"Please update your baseline dictionaries before generating data."
        )

    # --- GRID CREATION: DATETIME INDEXING ---
    # Generate high-performance 64-bit integer timestamp array
    timestamps = pd.date_range(start=start_date, periods=periods, freq=freq)

    # Generate the Cartesian product to construct a perfect Long-Format grid
    grid_index = pd.MultiIndex.from_product(
        [timestamps, assets],
        names=['Timestamp', 'Asset_ID']
    )

    # Initialize the blank target structural matrix
    df = pd.DataFrame(index=grid_index)

    # --- VECTORIZED SIMULATION ENGINE ---
    # Extract the sequence of asset labels matching the multi-index rows exactly
    row_assets = df.index.get_level_values('Asset_ID')

    # Map raw asset labels to continuous structural mean arrays
    row_price_means = row_assets.map(price_baselines)
    row_volume_means = row_assets.map(volume_baselines)

    # Generate proportional noise (1% standard deviation for price, 20% for volume)
    df['Price'] = np.random.normal(loc=row_price_means, scale=row_price_means * 0.01)
    df['Volume'] = np.random.normal(loc=row_volume_means, scale=row_volume_means * 0.2)

    # Force volumes to absolute integers to represent real discrete trade transactions
    df['Volume'] = df['Volume'].abs().astype(int)

    return df


def inject_flash_crash(df, timestamp, asset_id, drop_percentage=0.15):
    """
    Manually overrides a precise index point in-place to simulate an exchange anomaly.

    Parameters:
        df (DataFrame): The target historical DataFrame to modify
        timestamp (str): The exact timestamp string to target
        asset_id (str): The specific asset ticker to crash
        drop_percentage (float): The scale of the price drop (default 15%)
    """
    target_coordinate = (timestamp, asset_id)

    # Verify the target exists in our index before mutating to avoid accidental expansion
    if target_coordinate not in df.index:
        raise KeyError(f"Target coordinate {target_coordinate} does not exist in the DataFrame index.")

    # Read the baseline price using efficient tuple-based extraction
    current_price = df.loc[target_coordinate, 'Price']

    # Compute the crashed calculation
    crashed_price = current_price * (1.0 - drop_percentage)

    # Write back to the original memory block safely, bypassing SettingWithCopyWarning
    df.loc[target_coordinate, 'Price'] = crashed_price

    return df