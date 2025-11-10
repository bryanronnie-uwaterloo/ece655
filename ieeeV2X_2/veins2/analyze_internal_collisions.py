#!/usr/bin/env python3
"""
Lab 2 Part 1.2: Analyze internal collisions (internal contentions) from simulation results.
Creates a box plot showing internal collisions per vehicle vs aCWmin.
"""

import os
import re
import numpy as np
import matplotlib.pyplot as plt
from collections import defaultdict

def parse_sca_file(filepath):
    """Parse an OMNeT++ .sca file and extract internal collision statistics."""
    data = {
        'run': None,
        'CWmin': None,
        'UP1': None,
        'UP2': None,
        'numV': None,
        'repetition': None,
        'vehicles': {}
    }
    
    current_vehicle = None
    
    with open(filepath, 'r') as f:
        for line in f:
            line = line.strip()
            
            # Extract iteration variables
            if line.startswith('itervar CWmin'):
                data['CWmin'] = int(line.split()[-1])
            elif line.startswith('itervar UP1'):
                data['UP1'] = int(line.split()[-1])
            elif line.startswith('itervar UP2'):
                data['UP2'] = int(line.split()[-1])
            elif line.startswith('itervar numV'):
                data['numV'] = int(line.split()[-1])
            elif line.startswith('attr repetition'):
                data['repetition'] = int(line.split()[-1])
            
            # Track current vehicle
            if 'car[' in line and '.nic.mac1609_4 NumInternalContention' in line:
                match = re.search(r'car\[(\d+)\]', line)
                if match:
                    vehicle_id = int(match.group(1))
                    # Extract the scalar value
                    value = float(line.split()[-1])
                    data['vehicles'][vehicle_id] = value
    
    return data

def collect_results(results_dir, config_name='Lab2_InternalCollisions'):
    """Collect internal collision data from all result files."""
    results = defaultdict(list)  # CWmin -> list of internal collision counts per vehicle
    
    # Find all .sca files for the specified configuration
    for filename in os.listdir(results_dir):
        if filename.startswith(config_name) and filename.endswith('.sca'):
            filepath = os.path.join(results_dir, filename)
            data = parse_sca_file(filepath)
            
            if data['CWmin'] is not None and data['vehicles']:
                # Collect internal collisions from all vehicles in this run
                for vehicle_id, collisions in data['vehicles'].items():
                    results[data['CWmin']].append(collisions)
    
    return results

def create_boxplot(results, output_file='internal_collisions_boxplot.png'):
    """Create box plot of internal collisions vs CWmin."""
    if not results:
        print("No data found to plot!")
        return
    
    # Sort CWmin values
    cwmin_values = sorted(results.keys())
    data_to_plot = [results[cwmin] for cwmin in cwmin_values]
    
    # Calculate statistics for display
    print("\n=== Internal Collisions Statistics ===")
    print(f"{'CWmin':<10} {'Count':<8} {'Min':<10} {'Max':<10} {'Mean':<10} {'Median':<10} {'StdDev':<10}")
    print("-" * 70)
    
    for cwmin in cwmin_values:
        data = np.array(results[cwmin])
        print(f"{cwmin:<10} {len(data):<8} {data.min():<10.2f} {data.max():<10.2f} "
              f"{data.mean():<10.2f} {np.median(data):<10.2f} {data.std():<10.2f}")
    
    # Create figure
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Create box plot
    bp = ax.boxplot(data_to_plot, 
                     labels=[str(cwmin) for cwmin in cwmin_values],
                     patch_artist=True,
                     showmeans=True,
                     meanprops=dict(marker='D', markerfacecolor='red', markeredgecolor='red', markersize=6))
    
    # Customize colors
    for patch in bp['boxes']:
        patch.set_facecolor('lightblue')
        patch.set_alpha(0.7)
    
    # Labels and title
    ax.set_xlabel('aCWmin (Contention Window Minimum)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Number of Internal Collisions per Vehicle', fontsize=12, fontweight='bold')
    ax.set_title('Internal Collisions vs aCWmin (UP1=5, UP2=3, numV=8)', 
                 fontsize=14, fontweight='bold', pad=20)
    
    # Grid
    ax.grid(True, axis='y', alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)
    
    # Add legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='lightblue', alpha=0.7, label='IQR (25th-75th percentile)'),
        plt.Line2D([0], [0], color='orange', linewidth=2, label='Median'),
        plt.Line2D([0], [0], marker='D', color='w', markerfacecolor='red', 
                   markersize=8, label='Mean'),
        plt.Line2D([0], [0], color='black', linewidth=1, label='Min/Max')
    ]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=10)
    
    # Adjust layout
    plt.tight_layout()
    
    # Save figure
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"\n✓ Box plot saved to: {output_file}")
    
    # Also save as PDF for report
    pdf_file = output_file.replace('.png', '.pdf')
    plt.savefig(pdf_file, dpi=300, bbox_inches='tight')
    print(f"✓ Box plot saved to: {pdf_file}")
    
    plt.show()

def main():
    """Main analysis function."""
    # Determine results directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    results_dir = os.path.join(script_dir, 'results')
    
    if not os.path.exists(results_dir):
        print(f"Error: Results directory not found: {results_dir}")
        return
    
    print(f"Analyzing results from: {results_dir}")
    print("Configuration: Lab2_InternalCollisions (UP1=5, UP2=3, numV=8)")
    print("-" * 70)
    
    # Collect results
    results = collect_results(results_dir, 'Lab2_InternalCollisions')
    
    if not results:
        print("\nError: No result files found!")
        print("Make sure to run the simulation first:")
        print("  cd ~/ece655/ieeeV2X_2")
        print("  ./out/gcc-release/ieeeV2X_2 -u Cmdenv -c Lab2_InternalCollisions \\")
        print("    -n '.:veins2:../veins-veins-5.3.1/src/veins' \\")
        print("    -l ../veins-veins-5.3.1/src/veins -f veins2/omnetpp.ini")
        return
    
    print(f"\n✓ Found data for {len(results)} different CWmin values")
    total_samples = sum(len(v) for v in results.values())
    print(f"✓ Total samples collected: {total_samples}")
    
    # Create box plot
    output_file = os.path.join(script_dir, 'internal_collisions_boxplot.png')
    create_boxplot(results, output_file)

if __name__ == '__main__':
    main()
