#!/usr/bin/env python3
"""
Lab 2 Part 1.3: Analyze application-level Packet Delivery Ratio (aPDR) from simulation results.
Creates two graphs (one for App1, one for App2) showing aPDR vs aCWmin for different vehicle counts.
"""

import os
import re
import numpy as np
import matplotlib.pyplot as plt
from collections import defaultdict

def parse_sca_file(filepath):
    """Parse an OMNeT++ .sca file and extract aPDR statistics."""
    data = {
        'CWmin': None,
        'UP1': None,
        'UP2': None,
        'numV': None,
        'repetition': None,
        'aPDR_app1': None,
        'aPDR_app2': None,
        'totalGen_app1': None,
        'totalGen_app2': None,
        'totalRcv_app1': None,
        'totalRcv_app2': None
    }
    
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
            
            # Extract aPDR statistics for both apps
            elif 'rsU[0].appl aPDR_app1' in line:
                data['aPDR_app1'] = float(line.split()[-1])
            elif 'rsU[0].appl aPDR_app2' in line:
                data['aPDR_app2'] = float(line.split()[-1])
            elif 'rsU[0].appl totalGeneratedWSMs_app1' in line:
                data['totalGen_app1'] = int(line.split()[-1])
            elif 'rsU[0].appl totalGeneratedWSMs_app2' in line:
                data['totalGen_app2'] = int(line.split()[-1])
            elif 'rsU[0].appl totalReceivedWSMs_app1' in line:
                data['totalRcv_app1'] = int(line.split()[-1])
            elif 'rsU[0].appl totalReceivedWSMs_app2' in line:
                data['totalRcv_app2'] = int(line.split()[-1])
    
    return data

def collect_results(results_dir, config_name='Lab2_aPDR'):
    """Collect aPDR data from all result files."""
    # Structure: {numV: {CWmin: {'app1': [values], 'app2': [values]}}}
    results_app1 = defaultdict(lambda: defaultdict(list))
    results_app2 = defaultdict(lambda: defaultdict(list))
    
    # Find all .sca files for the specified configuration
    file_count = 0
    for filename in os.listdir(results_dir):
        if filename.startswith(config_name) and filename.endswith('.sca'):
            filepath = os.path.join(results_dir, filename)
            data = parse_sca_file(filepath)
            
            if data['CWmin'] is not None and data['numV'] is not None:
                if data['aPDR_app1'] is not None:
                    results_app1[data['numV']][data['CWmin']].append(data['aPDR_app1'])
                if data['aPDR_app2'] is not None:
                    results_app2[data['numV']][data['CWmin']].append(data['aPDR_app2'])
                file_count += 1
    
    print(f"✓ Parsed {file_count} result files")
    return results_app1, results_app2

def create_apdr_graphs(results_app1, results_app2, output_prefix='apdr'):
    """Create two graphs showing aPDR vs CWmin for different vehicle counts."""
    
    if not results_app1 or not results_app2:
        print("No data found to plot!")
        return
    
    # Get sorted vehicle counts and CWmin values
    numV_values = sorted(results_app1.keys())
    cwmin_values = sorted(set(cwmin for numv_data in results_app1.values() for cwmin in numv_data.keys()))
    
    # Define colors for different vehicle counts
    colors = plt.cm.tab10(np.linspace(0, 1, len(numV_values)))
    markers = ['o', 's', '^', 'D', 'v', '<', '>', 'p']
    
    # Create two subplots side by side
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    # Plot App1 (UP1=5, AC_VI - Video)
    for idx, numV in enumerate(numV_values):
        cwmin_plot = []
        apdr_mean = []
        apdr_std = []
        
        for cwmin in cwmin_values:
            if cwmin in results_app1[numV] and results_app1[numV][cwmin]:
                data = np.array(results_app1[numV][cwmin])
                cwmin_plot.append(cwmin)
                apdr_mean.append(data.mean())
                apdr_std.append(data.std())
        
        if cwmin_plot:
            ax1.errorbar(cwmin_plot, apdr_mean, yerr=apdr_std, 
                        label=f'numV={numV}', marker=markers[idx % len(markers)], 
                        color=colors[idx], markersize=8, linewidth=2, capsize=4)
    
    ax1.set_xlabel('aCWmin (Contention Window Minimum)', fontsize=12, fontweight='bold')
    ax1.set_ylabel('aPDR (Packet Delivery Ratio)', fontsize=12, fontweight='bold')
    ax1.set_title('App1 aPDR vs aCWmin (UP1=5, AC_VI)', fontsize=13, fontweight='bold', pad=15)
    ax1.set_xscale('log', base=2)
    ax1.set_xticks(cwmin_values)
    ax1.set_xticklabels([str(x) for x in cwmin_values])
    ax1.set_ylim([0, 1.05])
    ax1.grid(True, alpha=0.3, linestyle='--')
    ax1.legend(loc='best', fontsize=10, ncol=2)
    
    # Plot App2 (UP2=3, AC_BE - Best Effort)
    for idx, numV in enumerate(numV_values):
        cwmin_plot = []
        apdr_mean = []
        apdr_std = []
        
        for cwmin in cwmin_values:
            if cwmin in results_app2[numV] and results_app2[numV][cwmin]:
                data = np.array(results_app2[numV][cwmin])
                cwmin_plot.append(cwmin)
                apdr_mean.append(data.mean())
                apdr_std.append(data.std())
        
        if cwmin_plot:
            ax2.errorbar(cwmin_plot, apdr_mean, yerr=apdr_std,
                        label=f'numV={numV}', marker=markers[idx % len(markers)],
                        color=colors[idx], markersize=8, linewidth=2, capsize=4)
    
    ax2.set_xlabel('aCWmin (Contention Window Minimum)', fontsize=12, fontweight='bold')
    ax2.set_ylabel('aPDR (Packet Delivery Ratio)', fontsize=12, fontweight='bold')
    ax2.set_title('App2 aPDR vs aCWmin (UP2=3, AC_BE)', fontsize=13, fontweight='bold', pad=15)
    ax2.set_xscale('log', base=2)
    ax2.set_xticks(cwmin_values)
    ax2.set_xticklabels([str(x) for x in cwmin_values])
    ax2.set_ylim([0, 1.05])
    ax2.grid(True, alpha=0.3, linestyle='--')
    ax2.legend(loc='best', fontsize=10, ncol=2)
    
    plt.tight_layout()
    
    # Save figures
    png_file = f'{output_prefix}_comparison.png'
    pdf_file = f'{output_prefix}_comparison.pdf'
    plt.savefig(png_file, dpi=300, bbox_inches='tight')
    plt.savefig(pdf_file, dpi=300, bbox_inches='tight')
    print(f"\n✓ Graphs saved to: {png_file} and {pdf_file}")
    
    plt.show()
    
    # Print statistics table
    print("\n=== App1 (UP1=5) aPDR Statistics ===")
    print(f"{'numV':<8} {'CWmin':<10} {'Count':<8} {'Mean':<10} {'StdDev':<10} {'Min':<10} {'Max':<10}")
    print("-" * 70)
    for numV in numV_values:
        for cwmin in cwmin_values:
            if cwmin in results_app1[numV] and results_app1[numV][cwmin]:
                data = np.array(results_app1[numV][cwmin])
                print(f"{numV:<8} {cwmin:<10} {len(data):<8} {data.mean():<10.4f} "
                      f"{data.std():<10.4f} {data.min():<10.4f} {data.max():<10.4f}")
    
    print("\n=== App2 (UP2=3) aPDR Statistics ===")
    print(f"{'numV':<8} {'CWmin':<10} {'Count':<8} {'Mean':<10} {'StdDev':<10} {'Min':<10} {'Max':<10}")
    print("-" * 70)
    for numV in numV_values:
        for cwmin in cwmin_values:
            if cwmin in results_app2[numV] and results_app2[numV][cwmin]:
                data = np.array(results_app2[numV][cwmin])
                print(f"{numV:<8} {cwmin:<10} {len(data):<8} {data.mean():<10.4f} "
                      f"{data.std():<10.4f} {data.min():<10.4f} {data.max():<10.4f}")

def main():
    """Main analysis function."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    results_dir = os.path.join(script_dir, 'results')
    
    if not os.path.exists(results_dir):
        print(f"Error: Results directory not found: {results_dir}")
        return
    
    print(f"Analyzing results from: {results_dir}")
    print("Configuration: Lab2_aPDR (UP1=5, UP2=3)")
    print("-" * 70)
    
    # Collect results
    results_app1, results_app2 = collect_results(results_dir, 'Lab2_aPDR')
    
    if not results_app1 or not results_app2:
        print("\nError: No result files found!")
        print("Make sure to run the simulation first:")
        print("  cd ~/ece655/ieeeV2X_2")
        print("  ./out/gcc-release/ieeeV2X_2 -u Cmdenv -c Lab2_aPDR \\")
        print("    -n '.:veins2:../veins-veins-5.3.1/src/veins' \\")
        print("    -l ../veins-veins-5.3.1/src/veins -f veins2/omnetpp.ini")
        return
    
    print(f"✓ Found data for {len(results_app1)} vehicle counts")
    
    # Create graphs
    output_prefix = os.path.join(script_dir, 'apdr')
    create_apdr_graphs(results_app1, results_app2, output_prefix)

if __name__ == '__main__':
    main()
