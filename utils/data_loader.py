"""Utility: load (or generate) the tweet dataset with Streamlit caching."""

import os
import pandas as pd
import streamlit as st
import sys

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "tweets.csv")


@st.cache_data(show_spinner="📡 Loading tweet dataset...")
def load_data() -> pd.DataFrame:
    """Load tweets.csv, generating it first if it doesn't exist."""
    if not os.path.exists(DATA_PATH):
        # Add project root to path
        root = os.path.join(os.path.dirname(__file__), "..")
        sys.path.insert(0, root)
        from data.generate_data import generate
        df = generate(500, save_path=DATA_PATH)
    else:
        df = pd.read_csv(DATA_PATH, parse_dates=["timestamp"])
    return df
