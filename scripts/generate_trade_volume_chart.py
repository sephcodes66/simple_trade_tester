import pandas as pd
import matplotlib.pyplot as plt
import os
import glob

def generate_trade_volume_chart():
    """
    Reads the latest regulatory report and generates a pie chart
    of trade volume by product.
    """
    # Find the latest MIFID report
    report_files = glob.glob("MIFID_report_*.csv")
    if not report_files:
        print("Error: No regulatory report file found.")
        print("Please run the regulatory tests first to generate a report: pytest tests/test_regulatory.py")
        return

    latest_report = max(report_files, key=os.path.getctime)
    print(f"Analyzing trade data from '{latest_report}'...")

    # Read the data using pandas
    df = pd.read_csv(latest_report)

    if df.empty:
        print("Report is empty. No trades to visualize.")
        return

    # Calculate volume per product
    volume_by_product = df.groupby('product')['quantity'].sum()

    # Create the pie chart
    plt.figure(figsize=(10, 8))
    plt.pie(volume_by_product, labels=volume_by_product.index, autopct='%1.1f%%',
            startangle=140, wedgeprops=dict(width=0.4))
    
    plt.title('Total Trade Volume by Product', fontsize=16, fontweight='bold')
    plt.ylabel('') # Hide the y-label

    # Save the figure
    output_path = "visualizations/trade_volume_by_product.png"
    plt.savefig(output_path)
    print(f"Trade volume chart saved to '{output_path}'")

if __name__ == "__main__":
    generate_trade_volume_chart()
