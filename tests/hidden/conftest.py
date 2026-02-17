"""
Pytest configuration for Coding Assignment 2 hidden tests.
Loads variant configuration and provides test fixtures.
"""

import json
import pytest
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import sys

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

PROJECT_ROOT = Path(__file__).parent.parent.parent


def _load_variant_config():
    """Load student's variant configuration (internal helper)."""
    config_path = PROJECT_ROOT / ".variant_config.json"
    if config_path.exists():
        with open(config_path) as f:
            return json.load(f)
    # Fall back to generating from get_variant.py
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "get_variant", str(PROJECT_ROOT / "scripts" / "get_variant.py")
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.get_my_variant()


def _element_to_column(elem):
    """Map an element symbol to its CSV column name."""
    if elem in ['Au', 'Ag']:
        return f"{elem}_ppm"
    else:
        return f"{elem}_pct"


@pytest.fixture(autouse=True)
def cleanup_plots():
    """Close all matplotlib figures after each test to prevent memory leaks."""
    yield
    plt.close("all")


@pytest.fixture(scope="session")
def assay_data_path():
    """Return Path object to the geochemical assays CSV."""
    return PROJECT_ROOT / "data" / "geochemical_assays.csv"


@pytest.fixture(scope="session")
def assay_dataframe(assay_data_path):
    """Load the geochemical assays CSV as a DataFrame."""
    return pd.read_csv(assay_data_path)


@pytest.fixture(scope="session")
def assay_csv_file(assay_data_path):
    """Return string path to the geochemical assays CSV."""
    return str(assay_data_path)


@pytest.fixture(scope="session")
def variant_config():
    """Load the student's variant configuration."""
    return _load_variant_config()


@pytest.fixture(scope="session")
def alternative_dataframe():
    """
    Provide an alternative DataFrame with different values to detect
    hardcoded return values. Uses a different seed and value range.
    """
    rng = np.random.RandomState(9999)
    n = 30
    return pd.DataFrame({
        'sample_id': [f'ALT-{i:04d}' for i in range(1, n + 1)],
        'hole_id': rng.choice(['DH-A1', 'DH-A2', 'DH-A3'], size=n).tolist(),
        'from_depth': (np.arange(n) * 3).tolist(),
        'to_depth': (np.arange(n) * 3 + rng.randint(1, 4, size=n)).tolist(),
        'lithology': rng.choice(
            ['Granite', 'Basalt', 'Schist', 'Quartzite'], size=n
        ).tolist(),
        'Au_ppm': np.round(rng.exponential(2.0, size=n), 3).tolist(),
        'Cu_pct': np.round(rng.uniform(0.01, 3.0, size=n), 3).tolist(),
        'Ag_ppm': np.round(rng.uniform(0.5, 20.0, size=n), 2).tolist(),
        'Fe_pct': np.round(rng.uniform(2.0, 15.0, size=n), 2).tolist(),
        'S_pct': np.round(rng.uniform(0.1, 5.0, size=n), 2).tolist(),
        'sample_quality': rng.choice(
            ['Good', 'Fair', 'Rejected'], size=n, p=[0.5, 0.35, 0.15]
        ).tolist(),
        'assay_date': ['2024-06-15'] * n,
    })


@pytest.fixture
def temp_output_dir(tmp_path):
    """Provide a temporary directory for output files."""
    return tmp_path
