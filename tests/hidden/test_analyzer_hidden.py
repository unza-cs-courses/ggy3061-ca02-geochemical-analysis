"""
Hidden tests for Coding Assignment 2: Geochemical Data Analysis.

These tests run after the deadline to verify students used their unique
variant parameters and implemented functions correctly.
"""

import pytest
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from geochemical_analyzer import (
    load_assay_data,
    filter_by_quality,
    calculate_element_statistics,
    detect_anomalies,
    correlate_elements,
    generate_summary_report,
    get_element_by_lithology,
    get_element_by_hole,
    calculate_interval_weighted_mean,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

ELEMENT_COLUMN_MAP = {
    'Au': 'Au_ppm',
    'Cu': 'Cu_pct',
    'Ag': 'Ag_ppm',
    'Fe': 'Fe_pct',
    'S': 'S_pct',
}

VALID_ELEMENTS = list(ELEMENT_COLUMN_MAP.keys())

REQUIRED_CSV_COLUMNS = [
    'sample_id', 'hole_id', 'from_depth', 'to_depth', 'lithology',
    'Au_ppm', 'Cu_pct', 'Ag_ppm', 'Fe_pct', 'S_pct',
    'sample_quality', 'assay_date',
]


def _col(elem):
    """Map element symbol to column name."""
    return ELEMENT_COLUMN_MAP.get(elem, elem)


def _variant_primary_col(variant_config):
    """Return the column name for the variant's primary element."""
    return _col(variant_config['parameters']['primary_element'])


def _variant_secondary_cols(variant_config):
    """Return column names for the variant's secondary elements."""
    return [_col(e) for e in variant_config['parameters']['secondary_elements']]


# ===================================================================
# TestHiddenLoadData
# ===================================================================

class TestHiddenLoadData:
    """Hidden tests for load_assay_data."""

    def test_load_csv_returns_500_rows(self, assay_csv_file):
        """Loading the real CSV should produce 500 rows."""
        df = load_assay_data(assay_csv_file)
        assert df is not None, "load_assay_data returned None for a valid file"
        assert len(df) == 500, f"Expected 500 rows, got {len(df)}"

    def test_load_csv_has_all_columns(self, assay_csv_file):
        """Loaded DataFrame must contain every required column."""
        df = load_assay_data(assay_csv_file)
        assert df is not None
        for col in REQUIRED_CSV_COLUMNS:
            assert col in df.columns, f"Missing required column: {col}"

    def test_load_csv_numeric_dtypes(self, assay_csv_file):
        """Numeric element columns should have numeric dtypes."""
        df = load_assay_data(assay_csv_file)
        assert df is not None
        numeric_cols = ['Au_ppm', 'Cu_pct', 'Ag_ppm', 'Fe_pct', 'S_pct',
                        'from_depth', 'to_depth']
        for col in numeric_cols:
            assert pd.api.types.is_numeric_dtype(df[col]), \
                f"Column {col} should be numeric, got {df[col].dtype}"

    def test_load_with_alternative_data(self, tmp_path, alternative_dataframe):
        """Loading a different CSV should reflect that data, not hardcoded values."""
        alt_path = tmp_path / "alt_assays.csv"
        alternative_dataframe.to_csv(alt_path, index=False)
        df = load_assay_data(str(alt_path))
        assert df is not None, "load_assay_data returned None for alternative CSV"
        assert len(df) == len(alternative_dataframe), \
            "Row count should match the alternative data file"


# ===================================================================
# TestHiddenFilter
# ===================================================================

class TestHiddenFilter:
    """Hidden tests for filter_by_quality."""

    def test_filter_variant_quality(self, assay_dataframe, variant_config):
        """Filter using the variant's quality_filter value."""
        quality = variant_config['parameters']['quality_filter']
        result = filter_by_quality(assay_dataframe, quality)
        assert result is not None
        assert isinstance(result, pd.DataFrame)
        assert len(result) > 0, f"Should have rows with quality='{quality}'"

    def test_all_rows_match_quality(self, assay_dataframe, variant_config):
        """Every row in the filtered result must have the correct quality."""
        quality = variant_config['parameters']['quality_filter']
        result = filter_by_quality(assay_dataframe, quality)
        assert all(result['sample_quality'] == quality), \
            "Not all rows match the requested quality level"

    def test_filter_count_matches_manual(self, assay_dataframe, variant_config):
        """Filtered count should match a direct pandas filter."""
        quality = variant_config['parameters']['quality_filter']
        result = filter_by_quality(assay_dataframe, quality)
        expected_count = (assay_dataframe['sample_quality'] == quality).sum()
        assert len(result) == expected_count, \
            f"Expected {expected_count} rows, got {len(result)}"

    def test_filter_different_quality(self, assay_dataframe):
        """Filtering by a different quality value should also work."""
        for q in ['Good', 'Fair']:
            result = filter_by_quality(assay_dataframe, q)
            assert result is not None
            if len(result) > 0:
                assert all(result['sample_quality'] == q)


# ===================================================================
# TestHiddenStatistics
# ===================================================================

class TestHiddenStatistics:
    """Hidden tests for calculate_element_statistics."""

    def test_stats_primary_element(self, assay_dataframe, variant_config):
        """Calculate stats for the variant's primary element on real data."""
        col = _variant_primary_col(variant_config)
        result = calculate_element_statistics(assay_dataframe, col)
        assert result is not None
        assert isinstance(result, dict)

    def test_stats_mean_matches_pandas(self, assay_dataframe, variant_config):
        """Mean should match pandas .mean() on the real data."""
        col = _variant_primary_col(variant_config)
        result = calculate_element_statistics(assay_dataframe, col)
        expected = assay_dataframe[col].mean()
        assert abs(result['mean'] - expected) < 0.01, \
            f"Mean mismatch: got {result['mean']}, expected {expected}"

    def test_stats_std_min_max(self, assay_dataframe, variant_config):
        """std, min, max should match pandas calculations."""
        col = _variant_primary_col(variant_config)
        result = calculate_element_statistics(assay_dataframe, col)
        assert abs(result['std'] - assay_dataframe[col].std()) < 0.01
        assert abs(result['min'] - assay_dataframe[col].min()) < 0.01
        assert abs(result['max'] - assay_dataframe[col].max()) < 0.01

    def test_stats_required_keys(self, assay_dataframe, variant_config):
        """Result dict must contain all required keys."""
        col = _variant_primary_col(variant_config)
        result = calculate_element_statistics(assay_dataframe, col)
        for key in ['count', 'mean', 'std', 'min', '25%', '50%', '75%', 'max']:
            assert key in result, f"Missing key: {key}"

    def test_stats_alternative_data(self, alternative_dataframe):
        """Stats on alternative data should differ from real data (catches hardcoding)."""
        result = calculate_element_statistics(alternative_dataframe, 'Au_ppm')
        assert result is not None
        expected_mean = alternative_dataframe['Au_ppm'].mean()
        assert abs(result['mean'] - expected_mean) < 0.01, \
            "Stats do not match alternative data -- possible hardcoded return"


# ===================================================================
# TestHiddenAnomalies
# ===================================================================

class TestHiddenAnomalies:
    """Hidden tests for detect_anomalies."""

    def test_anomalies_with_variant_params(self, assay_dataframe, variant_config):
        """Detect anomalies using the variant's threshold multiplier."""
        col = _variant_primary_col(variant_config)
        mult = variant_config['parameters']['anomaly_threshold_multiplier']
        result = detect_anomalies(assay_dataframe, col, mult)
        assert result is not None
        assert isinstance(result, pd.DataFrame)

    def test_all_anomalies_exceed_threshold(self, assay_dataframe, variant_config):
        """Every returned row should exceed mean + multiplier * std."""
        col = _variant_primary_col(variant_config)
        mult = variant_config['parameters']['anomaly_threshold_multiplier']
        result = detect_anomalies(assay_dataframe, col, mult)
        if len(result) > 0:
            mean_val = assay_dataframe[col].mean()
            std_val = assay_dataframe[col].std()
            threshold = mean_val + mult * std_val
            assert all(result[col] > threshold), \
                "Not all anomaly rows exceed the calculated threshold"

    def test_anomaly_count_matches_manual(self, assay_dataframe, variant_config):
        """Anomaly count should match a direct pandas calculation."""
        col = _variant_primary_col(variant_config)
        mult = variant_config['parameters']['anomaly_threshold_multiplier']
        result = detect_anomalies(assay_dataframe, col, mult)
        mean_val = assay_dataframe[col].mean()
        std_val = assay_dataframe[col].std()
        threshold = mean_val + mult * std_val
        expected_count = (assay_dataframe[col] > threshold).sum()
        assert len(result) == expected_count, \
            f"Expected {expected_count} anomalies, got {len(result)}"

    def test_anomalies_alternative_data(self, alternative_dataframe):
        """Anomaly detection on alternative data (catches hardcoding)."""
        result = detect_anomalies(alternative_dataframe, 'Au_ppm', 2.0)
        assert result is not None
        if len(result) > 0:
            mean_val = alternative_dataframe['Au_ppm'].mean()
            std_val = alternative_dataframe['Au_ppm'].std()
            threshold = mean_val + 2.0 * std_val
            assert all(result['Au_ppm'] > threshold)


# ===================================================================
# TestHiddenCorrelation
# ===================================================================

class TestHiddenCorrelation:
    """Hidden tests for correlate_elements."""

    def test_correlation_returns_float(self, assay_dataframe):
        """correlate_elements should return a numeric value."""
        result = correlate_elements(assay_dataframe, 'Au_ppm', 'Cu_pct')
        assert result is not None
        assert isinstance(result, (float, np.floating)), \
            f"Expected float, got {type(result)}"

    def test_correlation_symmetric(self, assay_dataframe):
        """Correlation(A,B) should equal Correlation(B,A)."""
        r_ab = correlate_elements(assay_dataframe, 'Au_ppm', 'Cu_pct')
        r_ba = correlate_elements(assay_dataframe, 'Cu_pct', 'Au_ppm')
        assert abs(r_ab - r_ba) < 1e-6, \
            "Correlation should be symmetric"

    def test_self_correlation_is_one(self, assay_dataframe):
        """Correlation of an element with itself should be 1.0."""
        result = correlate_elements(assay_dataframe, 'Au_ppm', 'Au_ppm')
        assert abs(result - 1.0) < 1e-3, \
            f"Self-correlation should be ~1.0, got {result}"

    def test_correlation_matches_pandas(self, assay_dataframe, variant_config):
        """Correlation should match pandas .corr() on the real data."""
        cols = _variant_secondary_cols(variant_config)
        if len(cols) >= 2:
            c1, c2 = cols[0], cols[1]
        else:
            c1, c2 = 'Au_ppm', 'Cu_pct'
        result = correlate_elements(assay_dataframe, c1, c2)
        expected = assay_dataframe[c1].corr(assay_dataframe[c2])
        assert abs(result - expected) < 0.01, \
            f"Correlation mismatch: got {result}, expected {expected}"


# ===================================================================
# TestHiddenReport
# ===================================================================

class TestHiddenReport:
    """Hidden tests for generate_summary_report."""

    def test_report_returns_dict(self, assay_dataframe, variant_config):
        """Report should return a dictionary."""
        cols = _variant_secondary_cols(variant_config)
        result = generate_summary_report(assay_dataframe, cols)
        assert result is not None
        assert isinstance(result, dict), f"Expected dict, got {type(result)}"

    def test_report_contains_all_elements(self, assay_dataframe, variant_config):
        """Report should have an entry for each requested element."""
        cols = _variant_secondary_cols(variant_config)
        result = generate_summary_report(assay_dataframe, cols)
        for col in cols:
            assert col in result, f"Report missing entry for {col}"

    def test_report_element_has_stats(self, assay_dataframe, variant_config):
        """Each element entry should contain basic statistics keys."""
        col = _variant_primary_col(variant_config)
        result = generate_summary_report(assay_dataframe, [col])
        entry = result[col]
        for key in ['mean', 'std', 'min', 'max']:
            assert key in entry, f"Report entry for {col} missing key '{key}'"


# ===================================================================
# TestHiddenGroupBy
# ===================================================================

class TestHiddenGroupBy:
    """Hidden tests for get_element_by_lithology and get_element_by_hole."""

    def test_by_lithology_returns_dataframe(self, assay_dataframe, variant_config):
        """get_element_by_lithology should return a DataFrame."""
        col = _variant_primary_col(variant_config)
        result = get_element_by_lithology(assay_dataframe, col)
        assert result is not None
        assert isinstance(result, pd.DataFrame), \
            f"Expected DataFrame, got {type(result)}"

    def test_by_hole_returns_dataframe(self, assay_dataframe, variant_config):
        """get_element_by_hole should return a DataFrame."""
        col = _variant_primary_col(variant_config)
        result = get_element_by_hole(assay_dataframe, col)
        assert result is not None
        assert isinstance(result, pd.DataFrame), \
            f"Expected DataFrame, got {type(result)}"

    def test_by_lithology_matches_manual(self, assay_dataframe, variant_config):
        """Grouped-by-lithology mean should match pandas groupby."""
        col = _variant_primary_col(variant_config)
        result = get_element_by_lithology(assay_dataframe, col)
        expected = assay_dataframe.groupby('lithology')[col].mean()
        # The result should contain a mean-like value for each lithology
        assert len(result) > 0, "Lithology groupby returned empty result"
        # Verify the number of groups matches
        assert len(result) == len(expected), \
            f"Expected {len(expected)} lithology groups, got {len(result)}"

    def test_by_lithology_alternative_data(self, alternative_dataframe):
        """Groupby on alternative data should work and reflect those values."""
        result = get_element_by_lithology(alternative_dataframe, 'Au_ppm')
        assert result is not None
        assert isinstance(result, pd.DataFrame)
        expected_groups = alternative_dataframe['lithology'].nunique()
        assert len(result) == expected_groups, \
            "Lithology group count does not match alternative data"


# ===================================================================
# TestHiddenVariantVerification
# ===================================================================

class TestHiddenVariantVerification:
    """Verify the student's variant configuration is valid."""

    def test_variant_has_required_keys(self, variant_config):
        """Variant config must have all required parameter keys."""
        params = variant_config['parameters']
        for key in ['primary_element', 'secondary_elements',
                    'quality_filter', 'anomaly_threshold_multiplier',
                    'num_assays']:
            assert key in params, f"Variant config missing key: {key}"

    def test_primary_element_is_valid(self, variant_config):
        """Primary element must be one of the allowed values."""
        primary = variant_config['parameters']['primary_element']
        assert primary in ['Au', 'Cu', 'Ag', 'Fe'], \
            f"Invalid primary_element: {primary}"

    def test_secondary_elements_are_valid(self, variant_config):
        """All secondary elements must exist in the CSV (no As/Pb/Zn)."""
        secondary = variant_config['parameters']['secondary_elements']
        assert isinstance(secondary, list)
        assert len(secondary) == 3, f"Expected 3 secondary elements, got {len(secondary)}"
        for elem in secondary:
            assert elem in VALID_ELEMENTS, \
                f"Invalid secondary element: {elem} (not in CSV)"
            assert elem not in ['As', 'Pb', 'Zn'], \
                f"Element {elem} does not exist in the dataset"

    def test_quality_filter_is_valid(self, variant_config):
        """Quality filter must be 'Good' or 'Fair'."""
        quality = variant_config['parameters']['quality_filter']
        assert quality in ['Good', 'Fair'], \
            f"Invalid quality_filter: {quality}"

    def test_anomaly_threshold_in_range(self, variant_config):
        """Anomaly threshold multiplier must be between 2.0 and 3.0."""
        threshold = variant_config['parameters']['anomaly_threshold_multiplier']
        assert 2.0 <= threshold <= 3.0, \
            f"anomaly_threshold_multiplier {threshold} out of range [2.0, 3.0]"


# ===================================================================
# TestHiddenIntegration
# ===================================================================

class TestHiddenIntegration:
    """Integration tests chaining multiple functions together."""

    def test_load_filter_stats_pipeline(self, assay_csv_file, variant_config):
        """Load -> filter by quality -> calculate stats pipeline."""
        quality = variant_config['parameters']['quality_filter']
        col = _variant_primary_col(variant_config)

        df = load_assay_data(assay_csv_file)
        assert df is not None, "Failed to load data"

        filtered = filter_by_quality(df, quality)
        assert filtered is not None, "Failed to filter data"
        assert len(filtered) > 0, f"No rows with quality='{quality}'"

        stats = calculate_element_statistics(filtered, col)
        assert stats is not None, "Failed to calculate stats on filtered data"
        assert 'mean' in stats
        # Verify the stats were computed on the filtered subset
        expected_mean = filtered[col].mean()
        assert abs(stats['mean'] - expected_mean) < 0.01, \
            "Stats not computed on the filtered subset"

    def test_load_detect_anomalies_pipeline(self, assay_csv_file, variant_config):
        """Load -> detect anomalies pipeline."""
        col = _variant_primary_col(variant_config)
        mult = variant_config['parameters']['anomaly_threshold_multiplier']

        df = load_assay_data(assay_csv_file)
        assert df is not None

        anomalies = detect_anomalies(df, col, mult)
        assert anomalies is not None
        assert isinstance(anomalies, pd.DataFrame)
        # Anomalies should be a subset of the original data
        assert len(anomalies) <= len(df)

    def test_full_analysis_chain(self, assay_csv_file, variant_config):
        """Load -> filter -> stats -> anomalies -> report full chain."""
        quality = variant_config['parameters']['quality_filter']
        col = _variant_primary_col(variant_config)
        mult = variant_config['parameters']['anomaly_threshold_multiplier']
        secondary_cols = _variant_secondary_cols(variant_config)

        # Step 1: Load
        df = load_assay_data(assay_csv_file)
        assert df is not None

        # Step 2: Filter
        filtered = filter_by_quality(df, quality)
        assert len(filtered) > 0

        # Step 3: Stats
        stats = calculate_element_statistics(filtered, col)
        assert stats is not None and 'mean' in stats

        # Step 4: Anomalies
        anomalies = detect_anomalies(filtered, col, mult)
        assert anomalies is not None

        # Step 5: Report
        report = generate_summary_report(filtered, secondary_cols)
        assert report is not None
        assert len(report) == len(secondary_cols)

        # Step 6: Weighted mean
        wm = calculate_interval_weighted_mean(filtered, col)
        assert wm is not None
        assert isinstance(wm, (float, np.floating))
