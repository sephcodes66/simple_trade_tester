import json
import matplotlib.pyplot as plt
import os

def generate_performance_chart():
    """
    Reads the performance results and generates a bar chart.
    """
    results_file = "performance_results.json"
    if not os.path.exists(results_file):
        print(f"Error: Performance results file not found at '{results_file}'")
        print("Please run the performance tests first using: pytest -m performance")
        return

    with open(results_file, "r") as f:
        data = json.load(f)

    # Prepare data for plotting
    metrics = {
        "Order Ingestion": data.get("order_ingestion_throughput", 0),
        "Trade Execution": data.get("trade_execution_throughput", 0),
    }
    
    names = list(metrics.keys())
    values = list(metrics.values())

    # Create the plot
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(names, values, color=['#4c72b0', '#55a868'])

    # Add labels and titles for clarity
    ax.set_ylabel('Operations per Second (Throughput)')
    ax.set_title('System Performance Metrics', fontsize=16, fontweight='bold')
    ax.set_ylim(0, max(values) * 1.2) # Add some space at the top

    # Add the value on top of each bar
    for bar in bars:
        yval = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2.0, yval + 20, f'{yval:.0f}', ha='center', va='bottom')

    # Save the figure
    output_path = "visualizations/performance_chart.png"
    plt.savefig(output_path)
    print(f"Performance chart saved to '{output_path}'")

if __name__ == "__main__":
    generate_performance_chart()
