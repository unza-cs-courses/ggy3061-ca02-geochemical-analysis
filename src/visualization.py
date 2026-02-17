"""
Visualization Module for Geochemical Analysis

Provides functions for creating plots and dashboards.
"""

import matplotlib.pyplot as plt
import matplotlib.figure
import pandas as pd
import numpy as np


def plot_element_histogram(df, element, bins=30):
    """
    Create a histogram of element concentrations.

    Args:
        df (pandas.DataFrame): DataFrame containing element data.
        element (str): Column name for the element.
        bins (int): Number of bins for the histogram.

    Returns:
        matplotlib.figure.Figure: Figure object.
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    if element in df.columns and len(df) > 0:
        data = df[element].dropna()
        if len(data) > 0:
            ax.hist(data, bins=bins, edgecolor='black', alpha=0.7)
            ax.set_xlabel(element)
            ax.set_ylabel('Frequency')
            ax.set_title(f'Distribution of {element}')
        else:
            ax.text(0.5, 0.5, 'No data available', ha='center', va='center')
    else:
        ax.text(0.5, 0.5, 'Element not found', ha='center', va='center')

    plt.close()
    return fig


def plot_correlation_matrix(df, elements):
    """
    Create a correlation matrix heatmap.

    Args:
        df (pandas.DataFrame): DataFrame containing data.
        elements (list): List of element column names.

    Returns:
        matplotlib.figure.Figure: Figure object.
    """
    fig, ax = plt.subplots(figsize=(10, 8))

    if len(df) > 0:
        # Filter to only elements that exist in the dataframe
        valid_elements = [e for e in elements if e in df.columns]

        if len(valid_elements) > 0:
            corr_matrix = df[valid_elements].corr()
            im = ax.imshow(corr_matrix, cmap='coolwarm', aspect='auto')
            ax.set_xticks(np.arange(len(valid_elements)))
            ax.set_yticks(np.arange(len(valid_elements)))
            ax.set_xticklabels(valid_elements, rotation=45, ha='right')
            ax.set_yticklabels(valid_elements)
            ax.set_title('Element Correlation Matrix')
            fig.colorbar(im, ax=ax)
        else:
            ax.text(0.5, 0.5, 'No valid elements found', ha='center', va='center')
    else:
        ax.text(0.5, 0.5, 'No data available', ha='center', va='center')

    plt.tight_layout()
    plt.close()
    return fig


def plot_depth_profile(df, element):
    """
    Create a depth profile plot showing element concentration vs depth.

    Args:
        df (pandas.DataFrame): DataFrame containing depth and element data.
        element (str): Column name for the element.

    Returns:
        matplotlib.figure.Figure: Figure object.
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    if len(df) > 0 and element in df.columns:
        # Find depth column
        depth_col = None
        for col in df.columns:
            if 'depth' in col.lower() and 'from' in col.lower():
                depth_col = col
                break

        if depth_col:
            data = df[[depth_col, element]].dropna()
            if len(data) > 0:
                ax.scatter(data[element], data[depth_col], alpha=0.6)
                ax.set_xlabel(element)
                ax.set_ylabel('Depth (m)')
                ax.set_title(f'{element} vs Depth')
                ax.invert_yaxis()  # Depth increases downward
            else:
                ax.text(0.5, 0.5, 'No data available', ha='center', va='center')
        else:
            ax.scatter(range(len(df)), df[element].dropna(), alpha=0.6)
            ax.set_xlabel('Sample Index')
            ax.set_ylabel(element)
            ax.set_title(f'Distribution of {element}')
    else:
        ax.text(0.5, 0.5, 'Data not available', ha='center', va='center')

    plt.close()
    return fig


def create_summary_dashboard(df, elements):
    """
    Create a summary dashboard with multiple plots.

    Args:
        df (pandas.DataFrame): DataFrame containing data.
        elements (list): List of element column names.

    Returns:
        matplotlib.figure.Figure: Figure object containing subplots.
    """
    n_elements = len(elements)
    n_cols = min(2, n_elements)
    n_rows = (n_elements + n_cols - 1) // n_cols

    fig, axes = plt.subplots(n_rows, n_cols, figsize=(14, 5 * n_rows))

    if n_rows == 1 and n_cols == 1:
        axes = [axes]
    elif n_rows == 1:
        axes = axes.flatten()
    else:
        axes = axes.flatten()

    for idx, element in enumerate(elements):
        ax = axes[idx] if idx < len(axes) else None

        if ax is None:
            continue

        if len(df) > 0 and element in df.columns:
            data = df[element].dropna()
            if len(data) > 0:
                ax.hist(data, bins=20, edgecolor='black', alpha=0.7)
                ax.set_xlabel(element)
                ax.set_ylabel('Frequency')
                ax.set_title(f'{element} Distribution')
            else:
                ax.text(0.5, 0.5, 'No data', ha='center', va='center')
        else:
            ax.text(0.5, 0.5, 'Element not found', ha='center', va='center')

    # Hide empty subplots
    for idx in range(len(elements), len(axes)):
        axes[idx].axis('off')

    plt.tight_layout()
    plt.close()
    return fig
