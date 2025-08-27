#!/usr/bin/env python3
"""
Expense Analyzer - Parses expense data and creates monthly summaries with plots
"""

import re
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
from collections import defaultdict
import locale
import numpy as np
import os

# Set locale for Swedish month names
try:
    locale.setlocale(locale.LC_TIME, 'sv_SE.UTF-8')
except locale.Error:
    try:
        locale.setlocale(locale.LC_TIME, 'sv_SE')
    except locale.Error:
        print("Warning: Could not set Swedish locale, using default")

def parse_expense_data(directory_path):
    """Parse all expense data files in the directory and return monthly totals"""
    monthly_expenses = defaultdict(float)
    
    # Check if directory exists
    if not os.path.isdir(directory_path):
        print(f"Error: Directory '{directory_path}' not found")
        return monthly_expenses
    
    # Get all files in the directory
    data_files = [f for f in os.listdir(directory_path) if os.path.isfile(os.path.join(directory_path, f))]
    
    if not data_files:
        print(f"No files found in directory '{directory_path}'")
        return monthly_expenses
    
    print(f"Found {len(data_files)} files to process:")
    for file in data_files:
        print(f"  - {file}")
    
    # Process each file
    for filename in data_files:
        file_path = os.path.join(directory_path, filename)
        print(f"\nProcessing file: {filename}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                current_month = None
                current_year = None
                file_expenses = defaultdict(float)
                
                # Swedish month mappings
                month_mapping = {
                    'januari': 1, 'februari': 2, 'mars': 3, 'april': 4,
                    'maj': 5, 'juni': 6, 'juli': 7, 'augusti': 8,
                    'september': 9, 'oktober': 10, 'november': 11, 'december': 12
                }
                
                for line_num, line in enumerate(file, 1):
                    line = line.strip()
                    if not line:
                        continue
                        
                    # Check if line is a month header
                    month_match = re.match(r'^([A-Za-zåäöÅÄÖ]+)\s+(\d{4})$', line)
                    if month_match:
                        month_name = month_match.group(1).lower()
                        current_year = int(month_match.group(2))
                        
                        if month_name in month_mapping:
                            current_month = month_mapping[month_name]
                        else:
                            print(f"  Warning: Unknown month '{month_name}' in line {line_num}")
                            current_month = None
                        continue
                    
                    # Parse expense line
                    if current_month is not None and current_year is not None:
                        # Pattern: Store Name + Amount + "krmottaget" + Date
                        expense_match = re.search(r'(\d+[,.]?\d*)\s*krmottaget', line)
                        if expense_match:
                            amount_str = expense_match.group(1).replace(',', '.')
                            try:
                                amount = float(amount_str)
                                month_key = f"{current_year}-{current_month:02d}"
                                file_expenses[month_key] += amount
                            except ValueError:
                                print(f"  Warning: Could not parse amount '{amount_str}' in line {line_num}: {line}")
                
                # Add file expenses to total
                for month_key, amount in file_expenses.items():
                    monthly_expenses[month_key] += amount
                
                print(f"  Processed {len(file_expenses)} month entries from {filename}")
                
        except Exception as e:
            print(f"  Error processing file {filename}: {e}")
            continue
    
    return monthly_expenses

def create_monthly_plot(monthly_expenses):
    """Create a bar plot of monthly expenses grouped by month with custom orange-to-green gradient colors per year"""
    if not monthly_expenses:
        print("No data to plot")
        return
    
    # Group expenses by month and year
    month_data = defaultdict(dict)
    all_years = set()
    
    for month_key, amount in monthly_expenses.items():
        year, month = month_key.split('-')
        month_num = int(month)
        all_years.add(int(year))
        month_data[month_num][int(year)] = amount
    
    # Sort years and months
    sorted_years = sorted(all_years)
    sorted_months = sorted(month_data.keys())
    
    # Month names for x-axis
    month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                  'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    
    # Create the plot
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # Color palette for different years - custom gradient from orange to green
    colors = plt.cm.RdYlGn_r(np.linspace(0, 1, len(sorted_years)))
    
    # Set up bar positions
    x = np.arange(len(sorted_months))
    width = 0.8 / len(sorted_years)  # Adjust bar width based on number of years
    
    # Plot bars for each year
    bars = []
    for i, year in enumerate(sorted_years):
        year_amounts = []
        for month in sorted_months:
            year_amounts.append(month_data[month].get(year, 0))
        
        bar = ax.bar(x + i * width, year_amounts, width, 
                     label=str(year), color=colors[i], alpha=0.8)
        bars.append(bar)
    
    # Customize the plot
    ax.set_title('Monthly Expenses by Year', fontsize=16, fontweight='bold')
    ax.set_xlabel('Month', fontsize=12)
    ax.set_ylabel('Total Expenses (SEK)', fontsize=12)
    ax.set_xticks(x + width * (len(sorted_years) - 1) / 2)
    ax.set_xticklabels([month_names[month-1] for month in sorted_months])
    
    # Add legend
    ax.legend(title='Year', bbox_to_anchor=(1.05, 1), loc='upper left')
    
    # Add value labels on bars
    for bar_group in bars:
        for bar in bar_group:
            height = bar.get_height()
            if height > 0:  # Only show labels for non-zero values
                ax.text(bar.get_x() + bar.get_width()/2., height + max([max(month_data[month].values()) for month in sorted_months])*0.01,
                        f'{height:.0f}', ha='center', va='bottom', fontsize=8)
    
    # Grid and styling
    ax.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    
    # Save the plot
    plt.savefig('output/monthly_expenses.png', dpi=300, bbox_inches='tight')
    print("Plot saved as 'output/monthly_expenses.png'")
    
    # Show the plot
    plt.show()

def create_line_plot(monthly_expenses):
    """Create a line plot of monthly expenses with one line per year"""
    if not monthly_expenses:
        print("No data to plot")
        return
    
    # Group expenses by month and year
    month_data = defaultdict(dict)
    all_years = set()
    
    for month_key, amount in monthly_expenses.items():
        year, month = month_key.split('-')
        month_num = int(month)
        all_years.add(int(year))
        month_data[month_num][int(year)] = amount
    
    # Sort years and months
    sorted_years = sorted(all_years)
    sorted_months = sorted(month_data.keys())
    
    # Month names for x-axis
    month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                  'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    
    # Create the plot
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # Color palette for different years - custom gradient from orange to green
    colors = plt.cm.RdYlGn_r(np.linspace(0, 1, len(sorted_years)))
    
    # Plot line for each year
    for i, year in enumerate(sorted_years):
        year_amounts = []
        for month in sorted_months:
            year_amounts.append(month_data[month].get(year, 0))
        
        # Only plot years that have data for multiple months
        if sum(1 for amount in year_amounts if amount > 0) > 1:
            ax.plot(range(len(sorted_months)), year_amounts, 
                   marker='o', linewidth=2, markersize=6,
                   label=str(year), color=colors[i], alpha=0.8)
    
    # Customize the plot
    ax.set_title('Monthly Expenses by Year - Line Chart', fontsize=16, fontweight='bold')
    ax.set_xlabel('Month', fontsize=12)
    ax.set_ylabel('Total Expenses (SEK)', fontsize=12)
    ax.set_xticks(range(len(sorted_months)))
    ax.set_xticklabels([month_names[month-1] for month in sorted_months])
    
    # Add legend
    ax.legend(title='Year', bbox_to_anchor=(1.05, 1), loc='upper left')
    
    # Grid and styling
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    
    # Save the plot
    plt.savefig('output/monthly_expenses_line.png', dpi=300, bbox_inches='tight')
    print("Line plot saved as 'output/monthly_expenses_line.png'")
    
    # Show the plot
    plt.show()

def print_monthly_summary(monthly_expenses):
    """Print a summary of monthly expenses"""
    if not monthly_expenses:
        print("No expense data found")
        return
    
    print("\n=== MONTHLY EXPENSES SUMMARY ===")
    print(f"{'Month':<15} {'Total (SEK)':<15} {'Count':<10}")
    print("-" * 40)
    
    # Sort months chronologically
    sorted_months = sorted(monthly_expenses.keys())
    
    total_all_months = 0
    for month_key in sorted_months:
        amount = monthly_expenses[month_key]
        total_all_months += amount
        
        # Format month display
        year, month = month_key.split('-')
        month_num = int(month)
        month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                      'July', 'August', 'September', 'October', 'November', 'December']
        month_display = f"{month_names[month_num-1]} {year}"
        
        print(f"{month_display:<15} {amount:>12.2f} kr")
    
    print("-" * 40)
    print(f"{'TOTAL':<15} {total_all_months:>12.2f} kr")
    print(f"{'AVERAGE':<15} {total_all_months/len(monthly_expenses):>12.2f} kr/month")

def main():
    """Main function to run the expense analyzer"""
    directory_path = 'data'
    
    try:
        print("Parsing expense data from directory...")
        monthly_expenses = parse_expense_data(directory_path)
        
        if not monthly_expenses:
            print("No expense data found in the directory")
            return
        
        print(f"\nSuccessfully parsed {len(monthly_expenses)} months of data from all files")
        
        # Print summary
        print_monthly_summary(monthly_expenses)
        
        # Create and display both plots
        print("\nCreating visualizations...")
        
        # Bar chart
        print("Creating bar chart...")
        create_monthly_plot(monthly_expenses)
        
        # Line chart
        print("Creating line chart...")
        create_line_plot(monthly_expenses)
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
