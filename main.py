import pandas as pd
import numpy as np
from src.generator import generate_trade_data, inject_flash_crash
from src.processors import compute_market_features, heal_flash_crashes

import logging
import os

# Ensure the data directory exists before writing to it
os.makedirs('data', exist_ok=True)

# Configure the logging engine to write to data/pipeline.log
logging.basicConfig(
    filename='data/pipeline.log',
    filemode='a', # 'a' means append so old logs aren't wiped out
    format='%(asctime)s - %(levelname)s - %(message)s',
    level=logging.INFO
)


def run_pipeline():
    print("====================================================================")
    print("INITIATING QUANT DATA ARCHITECT PIPELINE (JUNE 2026)")
    print("====================================================================\n")

    # -------------------------------------------------------------------------
    # STEP 1: DATA SYNTHESIS & CHAOS ENGINEERING
    # -------------------------------------------------------------------------
    assets_list = ['AAPL', 'BTC', 'ETH']

    print("[1/4] Generating synthetic long-format market stream...")
    df_raw = generate_trade_data(
        start_date="2026-06-25 09:30:00",
        periods=10,
        freq='min',
        assets=assets_list
    )

    print("[2/4] Injecting artificial 15% flash crash anomaly into BTC...")
    df_dirty = inject_flash_crash(
        df=df_raw,
        timestamp="2026-06-25 09:34:00",
        asset_id="BTC",
        drop_percentage=0.15
    )

    # -------------------------------------------------------------------------
    # STEP 2: DATA RECOVERY & FEATURE ENGINEERING
    # -------------------------------------------------------------------------
    print("[3/4] Running conditional mapping to heal flash crashes...")
    df_clean = heal_flash_crashes(df_dirty)

    print("[4/4] Computing rolling Volatility (k=3) and EWMA (span=3)...")
    df_final = compute_market_features(df_clean, k=3)

    print("\n>>> Pipeline execution successful. Entering Risk Calculation Engine.\n")
    print("====================================================================")
    print("DEFENSIVE ENGINEERING: EXCEPTION HANDLING DEMONSTRATION")
    print("====================================================================\n")

    # -------------------------------------------------------------------------
    # STEP 3: ROBUST RISK CALCULATION LOOP (TRY-EXCEPT DEMO)
    # -------------------------------------------------------------------------
    # We will test our loop against 3 target lookups:
    # 1. 'AAPL' (Should pass perfectly)
    # 2. 'TSLA' (Will trigger a KeyError because it doesn't exist)
    # 3. 'FLAT_ASSET' (Will trigger a ZeroDivisionError because volatility is 0)

    # Let's manually inject a frozen asset into our dataframe to test ZeroDivision
    frozen_index = pd.MultiIndex.from_product([df_final.index.get_level_values('Timestamp').unique(), ['FLAT_ASSET']],
                                              names=['Timestamp', 'Asset_ID'])
    df_frozen = pd.DataFrame(index=frozen_index, columns=df_final.columns)
    df_frozen['Price'] = 100.0  # Price never changes
    df_frozen['Volatility'] = 0.0  # Standard deviation is exactly zero
    df_final = pd.concat([df_final, df_frozen])

    target_assets_to_evaluate = ['AAPL', 'TSLA', 'FLAT_ASSET']

    for asset in target_assets_to_evaluate:
        print(f"Evaluating Risk Metrics for Target: {asset}")

        # --- GRANULAR TRY-EXCEPT HARNESS ---
        try:
            # 1. Isolate the target asset data matrix
            # This will raise a KeyError if the asset name is missing from the index levels
            asset_slice = df_final.xs(asset, level='Asset_ID')

            # Grab the latest available row for metric reporting
            latest_price = asset_slice['Price'].iloc[-1]
            latest_vol = asset_slice['Volatility'].iloc[-1]

            # 2. Compute a simple Signal-to-Noise Risk Ratio (Price / Volatility)
            # FIXED: Added float() casting to force a standard Python ZeroDivisionError
            risk_ratio = float(latest_price) / float(latest_vol)

            print(
                f"  -> SUCCESS: Price = {latest_price:.2f} | Vol = {latest_vol:.4f} | Risk Ratio = {risk_ratio:.2f}\n")

        except KeyError as ke:
            # Replaces print() with an audit-ready WARNING log
            logging.warning(f"Asset token '{asset}' missing from data matrix index.")
            risk_ratio = 0.0

        except ZeroDivisionError as zde:
            # Replaces print() with an audit-ready CRITICAL log
            logging.critical(f"Asset '{asset}' has 0.0 volatility. Division-by-zero blocked.")
            risk_ratio = 0.0

    print("====================================================================")
    print("PIPELINE COMPLETED GRACEFULLY WITHOUT CRASHING")
    print("====================================================================")


if __name__ == "__main__":
    run_pipeline()
