"""
Data Cleaning Module for Geochemical Analysis

Provides functions for handling missing data, outliers, validation, and export.
"""

import pandas as pd
import numpy as np


def handle_missing_values(df, strategy='drop', fill_value=None):
    """
    Handle missing values in the DataFrame.

    Args:
        df (pandas.DataFrame): DataFrame with potential missing values.
        strategy (str): Strategy to handle missing values ('drop', 'mean', 'median', 'forward_fill', 'backward_fill')
        fill_value: Specific value to fill with (if strategy is 'fill')

    Returns:
        pandas.DataFrame: DataFrame with missing values handled.
    """
    if strategy == 'drop':
        return df.dropna()
    elif strategy == 'mean':
        return df.fillna(df.mean())
    elif strategy == 'median':
        return df.fillna(df.median())
    elif strategy == 'forward_fill':
        return df.fillna(method='ffill')
    elif strategy == 'backward_fill':
        return df.fillna(method='bfill')
    elif strategy == 'fill' and fill_value is not None:
        return df.fillna(fill_value)
    else:
        return df


def remove_outliers(df, element, method='iqr', threshold=1.5):
    """
    Remove outliers from the DataFrame.

    Args:
        df (pandas.DataFrame): DataFrame containing element data.
        element (str): Column name to check for outliers.
        method (str): Method to detect outliers ('iqr' or 'zscore')
        threshold (float): Threshold for outlier detection

    Returns:
        pandas.DataFrame: DataFrame with outliers removed.
    """
    if element not in df.columns:
        return df

    if method == 'iqr':
        Q1 = df[element].quantile(0.25)
        Q3 = df[element].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - threshold * IQR
        upper_bound = Q3 + threshold * IQR
        return df[(df[element] >= lower_bound) & (df[element] <= upper_bound)]
    elif method == 'zscore':
        mean = df[element].mean()
        std = df[element].std()
        z_scores = np.abs((df[element] - mean) / std)
        return df[z_scores <= threshold]
    else:
        return df


def validate_data_quality(df):
    """
    Validate the quality of the dataset.

    Args:
        df (pandas.DataFrame): DataFrame to validate.

    Returns:
        dict: Dictionary with quality metrics.
    """
    total_cells = df.size
    missing_cells = df.isna().sum().sum()
    complete_cells = total_cells - missing_cells
    completeness = (complete_cells / total_cells) * 100 if total_cells > 0 else 0

    result = {
        'total_rows': len(df),
        'total_columns': len(df.columns),
        'total_cells': total_cells,
        'missing_cells': missing_cells,
        'complete_cells': complete_cells,
        'completeness_percent': completeness,
        'columns_with_missing': df.columns[df.isna().any()].tolist()
    }

    return result


def standardize_lithology_names(df):
    """
    Standardize lithology names in the DataFrame.

    Args:
        df (pandas.DataFrame): DataFrame with lithology column.

    Returns:
        pandas.DataFrame: DataFrame with standardized lithology names.
    """
    df = df.copy()

    if 'lithology' in df.columns:
        # Standardize common variations
        df['lithology'] = df['lithology'].str.lower().str.strip()
        df['lithology'] = df['lithology'].replace({
            'granite': 'Granite',
            'basalt': 'Basalt',
            'schist': 'Schist',
            'sandstone': 'Sandstone',
            'limestone': 'Limestone',
            'quartzite': 'Quartzite',
            'gneiss': 'Gneiss',
            'dolomite': 'Dolomite'
        })

    return df


def filter_by_depth_range(df, min_depth=0, max_depth=float('inf')):
    """
    Filter DataFrame by depth range.

    Args:
        df (pandas.DataFrame): DataFrame with depth columns.
        min_depth (float): Minimum depth value.
        max_depth (float): Maximum depth value.

    Returns:
        pandas.DataFrame: Filtered DataFrame.
    """
    result = df.copy()

    # Try to find depth columns
    from_col = None
    to_col = None

    for col in df.columns:
        if 'from' in col.lower() and 'depth' in col.lower():
            from_col = col
        if 'to' in col.lower() and 'depth' in col.lower():
            to_col = col

    if from_col and to_col:
        result = result[(result[from_col] >= min_depth) & (result[to_col] <= max_depth)]

    return result


def export_clean_data(df, filename, format='csv'):
    """
    Export cleaned data to a file.

    Args:
        df (pandas.DataFrame): DataFrame to export.
        filename (str): Path to output file.
        format (str): Output format ('csv', 'xlsx', 'json')

    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        if format == 'csv':
            df.to_csv(filename, index=False)
        elif format == 'xlsx':
            df.to_excel(filename, index=False)
        elif format == 'json':
            df.to_json(filename, orient='records')
        else:
            return False
        return True
    except Exception:
        return False
