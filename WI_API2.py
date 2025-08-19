#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
With Intelligence API Client
---------------------------
Retrieves fund data and performance metrics from the With Intelligence API.

Author: Brett Wilzbach
Date: August 2025
"""

import os
import math
import requests
import pandas as pd
from datetime import datetime

# API Configuration
BASE_URL = "https://api-pam.pageant.digital/api/v1"
LOGIN_URL = f"{BASE_URL}/login"

# Credentials (from environment variables with fallbacks)
EMAIL = os.getenv("WI_EMAIL", "jdarr@cannaellc.com")
PASSWORD = os.getenv("WI_PASSWORD", "QuantCredit25!@#")  # Fallback for testing
X_TOKEN = os.getenv("WI_X_TOKEN", "R4108Vkiu09C9Bau6G7jx9yP0lpCUf5s")
X_API_KEY = os.getenv("WI_X_API_KEY", "xySBkpCDm80nkOxHxU9k7AXqRciSz79fKyqYBb0")
WEBSITE = os.getenv("WI_WEBSITE", "hedgemap")


def format_currency(value):
    """Format a numeric value as currency with appropriate scale (M, B).
    Note: Input values are already in millions."""
    if value is None:
        return "N/A"
    try:
        value = float(value)
        if math.isnan(value) or math.isinf(value):
            return "N/A"
        sign = "-" if value < 0 else ""
        n = abs(value)
    except (ValueError, TypeError):
        return "N/A"
    
    # Values are already in millions, so adjust the thresholds
    if n >= 1_000:  # 1000 million = 1 billion
        return f"{sign}${n/1_000:.2f}B"
    else:  # Display in millions
        return f"{sign}${n:.1f}M"


def format_percent(value):
    """Format a numeric value as a percentage with 2 decimal places."""
    if value is None:
        return "N/A"
    try:
        value = float(value)
        if math.isnan(value) or math.isinf(value):
            return "N/A"
        return f"{value*100:.2f}%"
    except (ValueError, TypeError):
        return "N/A"


def login(email, password):
    """Authenticate with the With Intelligence API and return auth token."""
    headers = {"X-Token": X_TOKEN, "website": WEBSITE}
    r = requests.post(
        LOGIN_URL, 
        headers=headers, 
        data={"username": email, "password": password}
    )
    r.raise_for_status()
    data = r.json()
    return data["api_key"]


def get_headers(auth_token):
    """Create request headers with authentication token."""
    return {
        "X-Token": X_TOKEN,
        "x-api-key": X_API_KEY,
        "X-AUTH-TOKEN": auth_token,
        "website": WEBSITE,
    }


def get_fund_info(fund_id, headers):
    """Get basic fund information."""
    url = f"{BASE_URL}/funds/{fund_id}"
    r = requests.get(url, headers=headers, timeout=30)
    r.raise_for_status()
    return r.json()


def get_fund_stats(fund_id, headers):
    """Get fund performance statistics."""
    url = f"{BASE_URL}/funds/{fund_id}/stats"
    r = requests.get(url, headers=headers, timeout=30)
    r.raise_for_status()
    
    response_data = r.json()
    
    # API uses 'items' for paginated data
    if 'items' in response_data:
        return response_data['items']
    elif 'data' in response_data:
        return response_data['data']
    else:
        return []


def calculate_ytd_return(stats_df, year=None):
    """Calculate YTD return from monthly returns for a given year."""
    if year is None:
        year = datetime.now().year
    
    # Filter for the current year
    year_df = stats_df[stats_df['date'].str.contains(str(year))]
    
    if year_df.empty:
        return None
    
    # Convert performance to float and calculate compound return
    # Create a copy to avoid SettingWithCopyWarning
    year_df = year_df.copy()
    year_df['performance_float'] = year_df['performance'].astype(float)
    compound_return = 1.0
    
    # Sort by date ascending to compound correctly
    for perf in year_df.sort_values('date')['performance_float']:
        compound_return *= (1 + perf)
    
    return (compound_return - 1) * 100


def get_fund_performance_df(fund_id):
    """Get fund performance data as a pandas DataFrame."""
    print(f"Authenticating as {EMAIL}...")
    auth_token = login(EMAIL, PASSWORD)
    headers = get_headers(auth_token)
    
    # Get fund info
    fund = get_fund_info(fund_id, headers)
    fund_name = fund.get("name", f"Fund {fund_id}")
    
    # Get fund stats
    stats = get_fund_stats(fund_id, headers)
    
    if not stats:
        print(f"No performance data available for fund {fund_id}")
        return None
    
    # Create DataFrame from stats
    df = pd.DataFrame(stats)
    
    # Extract nested AUM/NAV data if available
    # Create a new column to avoid SettingWithCopyWarning
    df = df.assign(nav=None)
    for i, row in df.iterrows():
        fund_aum = row.get('fund_aum')
        if isinstance(fund_aum, dict):
            strategy_aum = fund_aum.get('strategy_aum')
            if isinstance(strategy_aum, dict):
                df.at[i, 'nav'] = strategy_aum.get('nav')
    
    # Add fund name column
    df['fund_name'] = fund_name
    
    # Select and reorder columns
    cols = ['fund_name', 'date', 'performance', 'nav', 'aum']
    available_cols = [col for col in cols if col in df.columns]
    
    result_df = df[available_cols].copy()
    
    # Calculate YTD return
    current_year = datetime.now().year
    ytd_return = calculate_ytd_return(result_df, current_year)
    
    print(f"\nFund: {fund_name}")
    print(f"Records: {len(result_df)} monthly data points")
    
    return result_df


def main(fund_id=18240, show_summary=True, save_csv=True):
    """Main function to retrieve and display fund performance data."""
    try:
        df = get_fund_performance_df(fund_id)
        
        if df is not None and not df.empty:
            # Format columns for display
            display_df = df.copy()
            if 'performance' in display_df.columns:
                display_df['return'] = display_df['performance'].apply(
                    lambda x: format_percent(x)
                )
            if 'nav' in display_df.columns:
                display_df['nav'] = display_df['nav'].apply(format_currency)
            if 'aum' in display_df.columns:
                display_df['aum'] = display_df['aum'].apply(format_currency)
            
            # Select display columns
            display_cols = ['fund_name', 'date', 'return', 'nav', 'aum']
            available_display_cols = [col for col in display_cols if col in display_df.columns]
            
            # Configure pandas display options for better formatting
            pd.set_option('display.max_columns', None)
            pd.set_option('display.width', 120)
            pd.set_option('display.precision', 2)
            
            # Format date column to be more readable
            if 'date' in display_df.columns:
                display_df['date'] = display_df['date'].apply(
                    lambda x: x.split('T')[0] if isinstance(x, str) and 'T' in x else x
                )
            
            # Show just the most recent 10 records for efficiency
            print("\nMost Recent Performance Data:")
            sorted_df = display_df.sort_values('date', ascending=False)
            print(sorted_df[available_display_cols].head(10).to_string(index=False))
            
            # Add Key Facts section
            print("\nKey Facts:")
            latest_data = sorted_df.iloc[0] if not sorted_df.empty else None
            
            # Calculate YTD return
            current_year = datetime.now().year
            ytd_return = None
            if 'performance' in df.columns:
                ytd_return = calculate_ytd_return(df, current_year)
                
            if latest_data is not None:
                print(f"Monthly Return: {latest_data.get('return', 'N/A')}")
                print(f"YTD {current_year} Return: {ytd_return:.2f}%" if ytd_return is not None else "YTD Return: N/A")
                print(f"AUM: {latest_data.get('aum', 'N/A')}")
                print(f"Last Update: {latest_data.get('date', 'N/A')}")
            
            # Calculate and show summary statistics
            print("\nSummary Statistics:")
            if 'performance' in df.columns:
                perf = pd.to_numeric(df['performance'], errors='coerce')
                print(f"Average Monthly Return: {perf.mean()*100:.2f}%")
                print(f"Best Month: {perf.max()*100:.2f}%")
                print(f"Worst Month: {perf.min()*100:.2f}%")
                print(f"Standard Deviation: {perf.std()*100:.2f}%")
                print(f"Annualized Return: {(((1 + perf.mean()) ** 12) - 1) * 100:.2f}%")
                
            print(f"\nTotal records: {len(display_df)}")
            
            # Format dates in the original dataframe for CSV export
            export_df = df.copy()
            if 'date' in export_df.columns:
                export_df['date'] = export_df['date'].apply(
                    lambda x: x.split('T')[0] if isinstance(x, str) and 'T' in x else x
                )
                
            # Save to CSV with clean dates
            csv_filename = f"fund_{fund_id}_performance.csv"
            export_df.to_csv(csv_filename, index=False)
            print(f"\nFull data saved to {csv_filename}")
            
            return df
        
    except Exception as e:
        print(f"Error: {e}")
        return None


if __name__ == "__main__":
    main(fund_id=18240)
