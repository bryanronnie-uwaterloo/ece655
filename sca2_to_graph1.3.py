import os
import re
import pandas as pd
import matplotlib.pyplot as plt

# === CONFIGURATION ===
sca_folder = "/home/brjayasi/ece655/ieeeV2X_2/veins2/results"  # Folder where all .sca files are stored (UP1=5, UP2=3)

# Patterns for RSU-level metrics
pattern_rsu_apdr_app1 = re.compile(r"scalar\s+RSU_carInsertion_Scenario\.rsU\[0\]\.appl\s+aPDR[_-]?App1\s+([\d\.eE+-]+)", re.IGNORECASE)
pattern_rsu_apdr_app2 = re.compile(r"scalar\s+RSU_carInsertion_Scenario\.rsU\[0\]\.appl\s+aPDR[_-]?App2\s+([\d\.eE+-]+)", re.IGNORECASE)
pattern_rsu_received_app1 = re.compile(r"scalar\s+RSU_carInsertion_Scenario\.rsU\[0\]\.appl\s+totalReceivedWSMs_fromAllCars_app1\s+(\d+)", re.IGNORECASE)
pattern_rsu_received_app2 = re.compile(r"scalar\s+RSU_carInsertion_Scenario\.rsU\[0\]\.appl\s+totalReceivedWSMs_fromAllCars_app2\s+(\d+)", re.IGNORECASE)
pattern_rsu_generated_app1 = re.compile(r"scalar\s+RSU_carInsertion_Scenario\.rsU\[0\]\.appl\s+totalGeneratedWSMs_fromAllCars_app1\s+(\d+)", re.IGNORECASE)
pattern_rsu_generated_app2 = re.compile(r"scalar\s+RSU_carInsertion_Scenario\.rsU\[0\]\.appl\s+totalGeneratedWSMs_fromAllCars_app2\s+(\d+)", re.IGNORECASE)

# Patterns for per-car metrics
pattern_car_generated = re.compile(r"scalar\s+RSU_carInsertion_Scenario\.car\[\d+\]\.appl\s+generatedWSMs\s+(\d+)")

# === PARSE FILES ===
data = []
for filename in os.listdir(sca_folder):
    if filename.endswith(".sca"):
        # Extract aCWmin and numV from filename
        cw_match = re.search(r"CWmin=(\d+)", filename)
        v_match = re.search(r"numV=(\d+)", filename)
        
        if not cw_match or not v_match:
            continue
        
        aCWmin = int(cw_match.group(1))
        numV = int(v_match.group(1))
        
        # Read file content
        with open(os.path.join(sca_folder, filename)) as f:
            text = f.read()
            
            # Try RSU-level per-app aPDR first (if available)
            apdr1_match = pattern_rsu_apdr_app1.search(text)
            apdr2_match = pattern_rsu_apdr_app2.search(text)
            
            if apdr1_match and apdr2_match:
                aPDR1 = float(apdr1_match.group(1))
                aPDR2 = float(apdr2_match.group(1))
                data.append((aCWmin, numV, "App1", aPDR1))
                data.append((aCWmin, numV, "App2", aPDR2))
                print(f"{filename}: App1={aPDR1:.4f}, App2={aPDR2:.4f}")
                continue
            
            # Try to calculate from RSU totals
            recv1 = pattern_rsu_received_app1.search(text)
            recv2 = pattern_rsu_received_app2.search(text)
            gen1 = pattern_rsu_generated_app1.search(text)
            gen2 = pattern_rsu_generated_app2.search(text)
            
            if recv1 and gen1 and recv2 and gen2:
                received_app1 = int(recv1.group(1))
                generated_app1 = int(gen1.group(1))
                received_app2 = int(recv2.group(1))
                generated_app2 = int(gen2.group(1))
                
                aPDR1 = received_app1 / generated_app1 if generated_app1 > 0 else 0
                aPDR2 = received_app2 / generated_app2 if generated_app2 > 0 else 0
                
                data.append((aCWmin, numV, "App1", aPDR1))
                data.append((aCWmin, numV, "App2", aPDR2))
                print(f"{filename}: App1={aPDR1:.4f} ({received_app1}/{generated_app1}), App2={aPDR2:.4f} ({received_app2}/{generated_app2})")
                continue
            
            # If no app-specific data, note it
            print(f"{filename}: No app-specific aPDR data found - file may have only combined metrics")


# === CREATE DATAFRAME ===
df = pd.DataFrame(data, columns=["aCWmin", "numV", "app", "aPDR"])


# === COMPUTE AVERAGE ACROSS REPEATS ===
df_mean = df.groupby(["app", "numV", "aCWmin"])["aPDR"].mean().reset_index()

# Print summary
print(f"\nTotal rows parsed: {len(data)}")
if data:
    df_check = pd.DataFrame(data, columns=["aCWmin", "numV", "app", "aPDR"])
    print(f"Apps found: {df_check['app'].unique()}")
    print(f"NumV values: {sorted(df_check['numV'].unique())}")
    print(f"CWmin values: {sorted(df_check['aCWmin'].unique())}")

# === PLOTTING FUNCTION ===
def plot_app(app_name, df_mean):
    plt.figure(figsize=(10, 6))
    app_df = df_mean[df_mean["app"] == app_name]
    
    if app_df.empty:
        print(f"No data for {app_name}")
        return
    
    # Sort by numV for consistent colors/order
    for numV in sorted(app_df["numV"].unique()):
        group = app_df[app_df["numV"] == numV].sort_values("aCWmin")
        plt.plot(group["aCWmin"], group["aPDR"], marker="o", label=f"{numV} vehicles", linewidth=2)

    plt.xlabel("Minimum Contention Window (aCWmin)", fontsize=12)
    plt.ylabel("Application-level PDR (aPDR)", fontsize=12)
    plt.title(f"App-level PDR vs aCWmin ({app_name}, UP1=5, UP2=3)", fontsize=13)
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend(title="Number of Vehicles", loc='best')
    plt.tight_layout()
    
    # Save plot
    plt.savefig(f"aPDR_vs_CWmin_{app_name}.png", dpi=150)
    print(f"Saved plot: aPDR_vs_CWmin_{app_name}.png")
    plt.show()

# === PLOT FOR BOTH APPS ===
if df_mean.empty:
    print("\nERROR: No data was parsed. Please check:")
    print("1. That results/results1.3 contains .sca files")
    print("2. That your .sca files contain per-app aPDR metrics")
    print("3. Try looking at one .sca file to see what scalars are available")
else:
    for app in sorted(df_mean["app"].unique()):
        plot_app(app, df_mean)



# import re
# from pathlib import Path
# p = Path("results/results1.3")  # adjust as needed
# files = list(p.glob("*.sca"))
# # regexes
# r_rsu_recv_app1 = re.compile(r"scalar\s+RSU_carInsertion_Scenario\.rsU\[0\]\.appl\s+totalReceivedWSMs_fromAllCars_app1\s+(\d+)")
# r_rsu_sent_app1 = re.compile(r"scalar\s+RSU_carInsertion_Scenario\.rsU\[0\]\.appl\s+totalGeneratedWSMs_fromAllCars_app1\s+(\d+)")
# r_rsu_recv = re.compile(r"scalar\s+RSU_carInsertion_Scenario\.rsU\[0\]\.appl\s+totalReceivedWSMs_fromAllCars\s+(\d+)")
# r_rsu_sent = re.compile(r"scalar\s+RSU_carInsertion_Scenario\.rsU\[0\]\.appl\s+totalGeneratedWSMs_fromAllCars\s+(\d+)")
# r_car_gen = re.compile(r"scalar\s+RSU_carInsertion_Scenario\.car\[\d+\]\.appl\s+generatedWSMs(?:_app([12]))?\s+(\d+)")

# for f in files:
#     text = f.read_text()
#     # try RSU per-app totals first
#     recv1 = r_rsu_recv_app1.search(text)
#     sent1 = r_rsu_sent_app1.search(text)
#     if recv1 and sent1:
#         aPDR1 = int(recv1.group(1)) / int(sent1.group(1)) if int(sent1.group(1))>0 else None
#         print(f"{f.name} aPDR_app1 (RSU totals) = {aPDR1}")
#         continue
#     # else try global RSU totals (only gives combined)
#     recv = r_rsu_recv.search(text)
#     sent = r_rsu_sent.search(text)
#     if recv and sent:
#         aPDR = int(recv.group(1)) / int(sent.group(1)) if int(sent.group(1))>0 else None
#         print(f"{f.name} overall aPDR (RSU totals) = {aPDR}")
#     # else fall back to summing per-car generatedWSMs (possible per-app)
#     sent_app = { "1":0, "2":0 }
#     for m in r_car_gen.finditer(text):
#         app = m.group(1)
#         val = int(m.group(2))
#         if app:
#             sent_app[app] += val
#         else:
#             # if no app suffix, we don't know how to split between app1/app2
#             # but we can collect a total_sent if needed
#             pass
#     print(f"{f.name} per-car sent (app1,app2): {sent_app}")