import os
import re
import pandas as pd
import matplotlib.pyplot as plt

# === CONFIGURATION ===
sca_folder = "/home/brjayasi/ece655/ieeeV2X_2/veins2/results"  # Folder where all .sca files are located
# sca_folder = "/mnt/data"  # Folder containing all .sca files
pattern = re.compile(r"scalar\s+RSU_carInsertion_Scenario\.car\[(\d+)\]\.nic\.mac1609_4\s+collisions:count\s+(\d+)")

# === PARSE ALL FILES ===
data = []
for filename in os.listdir(sca_folder):
    if filename.endswith(".sca"):
        # Extract aCWmin value from filename (e.g., CWmin=50)
        match = re.search(r"CWmin=(\d+)", filename)
        if not match:
            continue
        aCWmin = int(match.group(1))

        # Read the file and extract collisions
        with open(os.path.join(sca_folder, filename)) as f:
            text = f.read()
            for car_id, count in pattern.findall(text):
                data.append((aCWmin, int(car_id), int(count)))

# === CREATE DATAFRAME ===
df = pd.DataFrame(data, columns=["aCWmin", "vehicle", "collisions"])
df.sort_values("aCWmin", inplace=True)

# === COMPUTE MEANS ACROSS REPEATS ===
mean_collisions = df.groupby("aCWmin")["collisions"].mean().reset_index()

# === PREPARE BOX PLOT DATA ===
grouped_data = [group["collisions"].values for _, group in df.groupby("aCWmin")]
aCWmin_values = sorted(df["aCWmin"].unique())

# === PLOT ===
plt.figure(figsize=(11, 6))

# Boxplot
plt.boxplot(grouped_data, labels=aCWmin_values, showmeans=True, patch_artist=True,
            boxprops=dict(facecolor="#b3cde3", color="#1f77b4"),
            medianprops=dict(color="red"), meanprops=dict(marker="o", color="black"))

# Average trend line
plt.plot(range(1, len(aCWmin_values) + 1), mean_collisions["collisions"],
         marker="o", linestyle="-", color="black", linewidth=1.8, label="Average across repeats")

plt.xlabel("aCWmin", fontsize=12)
plt.ylabel("Number of Internal Collisions per Vehicle", fontsize=12)
plt.title("Internal Collisions vs aCWmin (numV = 8, UP1=5, UP2=3, repeats=3)", fontsize=13)
plt.grid(True, linestyle="--", alpha=0.6)
plt.legend()
plt.tight_layout()
plt.show()
