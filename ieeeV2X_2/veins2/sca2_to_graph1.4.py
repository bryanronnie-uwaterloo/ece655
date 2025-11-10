import os
import re
import pandas as pd
import matplotlib.pyplot as plt

# === CONFIGURATION ===
sca_folder = "results/results1.3"  # Folder where all .sca files are stored
pattern = re.compile(r"scalar\s+RSU_carInsertion_Scenario\.rsU\[0\]\.appl\s+aPDR\s+([\d\.eE+-]+)")

# === PARSE FILES ===
data = []
for filename in os.listdir(sca_folder):
    if filename.endswith(".sca"):
        # Extract aCWmin and numV from filename
        cw_match = re.search(r"CWmin=(\d+)", filename)
        v_match = re.search(r"numV=(\d+)", filename)
        app_match = re.search(r"App(\d+)", filename)  # if filenames differentiate apps
        
        if not cw_match or not v_match:
            continue
        
        aCWmin = int(cw_match.group(1))
        numV = int(v_match.group(1))
        app = app_match.group(1) if app_match else "App1"  # fallback if only one app in filename
        
        # Read file content
        with open(os.path.join(sca_folder, filename)) as f:
            text = f.read()
            match = pattern.search(text)
            if match:
                aPDR = float(match.group(1))
                data.append((aCWmin, numV, app, aPDR))
                print((filename, aCWmin, numV, app, aPDR))


# === CREATE DATAFRAME ===
df = pd.DataFrame(data, columns=["aCWmin", "numV", "app", "aPDR"])


# === COMPUTE AVERAGE ACROSS REPEATS ===
df_mean = df.groupby(["app", "numV", "aCWmin"])["aPDR"].mean().reset_index()

# === PLOTTING FUNCTION ===
def plot_app(app_name, df_mean):
    plt.figure(figsize=(10, 6))
    app_df = df_mean[df_mean["app"] == app_name]
    
    for numV, group in app_df.groupby("numV"):
        plt.plot(group["aCWmin"], group["aPDR"], marker="o", label=f"{numV} vehicles")

    plt.xlabel("aCWmin", fontsize=12)
    plt.ylabel("Application-level PDR (aPDR)", fontsize=12)
    plt.title(f"App-level PDR vs aCWmin ({app_name})", fontsize=13)
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend(title="Number of Vehicles")
    plt.tight_layout()
    plt.show()

# === PLOT FOR BOTH APPS ===
for app in df_mean["app"].unique():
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