# SUMO Uninstall and Reinstall Guide

This guide will help you uninstall SUMO 1.24.0 and install SUMO 1.18.0 (compatible with Veins 5.3.1).

## Step 1: Uninstall SUMO 1.24.0

### Option A: Using install_manifest.txt (Recommended)

The SUMO build created an install manifest that lists all 1773 installed files. Use it to cleanly uninstall:

```tcsh
cd ~/ece655/sumo-1.24.0
cat install_manifest.txt | xargs rm -f
```

### Option B: Manual Cleanup

If Option A doesn't work or you want to ensure everything is removed:

```tcsh
# Remove binaries
rm -f ~/.local/bin/sumo*

# Remove shared data
rm -rf ~/.local/share/sumo

# Remove headers
rm -rf ~/.local/include/libsumo

# Remove any libraries
rm -f ~/.local/lib/libsumo*

# Optional: Remove the source directory if you don't need it
rm -rf ~/ece655/sumo-1.24.0
```

## Step 2: Download SUMO 1.18.0

```tcsh
cd ~/ece655
wget https://github.com/eclipse/sumo/archive/refs/tags/v1_18_0.tar.gz
tar -xzf v1_18_0.tar.gz
cd sumo-1_18_0
```

If wget doesn't work, download manually:
- Visit: https://github.com/eclipse/sumo/releases/tag/v1_18_0
- Download "Source code (tar.gz)"
- Extract to `~/ece655/`

## Step 3: Install SUMO 1.18.0

### Configure and Build

```tcsh
cd ~/ece655/sumo-1_18_0

# Configure with same options as before
cmake -DUSE_FOX=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=$HOME/.local

# Build (this will take several minutes)
make -j4

# Install
make install
```

### Verify Installation

```tcsh
# Add to PATH (already done in previous session)
setenv PATH "$HOME/.local/bin:$PATH"

# Check version
sumo --version
```

You should see output like:
```
Eclipse SUMO sumo Version v1_18_0
```

## Step 4: Restart veins_launchd

After installing SUMO 1.18.0, restart the veins_launchd daemon:

```tcsh
# Kill existing daemon
ps aux | grep veins_launchd | grep -v grep
kill -9 <PID>

# Start with new SUMO version
cd ~/ece655/veins-veins-5.3.1
python3 bin/veins_launchd -vv -c $HOME/.local/bin/sumo &
```

## Step 5: Verify Setup and Run Simulation

```tcsh
# Set environment
setenv PATH "/home/brjayasi/ece655/omnetpp-6.0.2/bin:$HOME/.local/bin:$PATH"
setenv LD_LIBRARY_PATH "/home/brjayasi/ece655/veins-veins-5.3.1/src:/home/brjayasi/ece655/omnetpp-6.0.2/lib"

# Run the simulation
cd ~/ece655/ieeeV2X_2
./out/gcc-release/ieeeV2X_2 -u Cmdenv -c General -n .:../veins-veins-5.3.1/src/veins veins2/omnetpp.ini
```

## Alternative: Quick Uninstall Command

If you just want to quickly uninstall the current SUMO:

```tcsh
cd ~/ece655/sumo-1.24.0 && \
cat install_manifest.txt | while read file; do \
    rm -f "$file" 2>/dev/null; \
done && \
echo "SUMO 1.24.0 uninstalled"
```

## Troubleshooting

### If Build Fails

Make sure all dependencies are still installed:
```tcsh
# Check for required packages
cmake --version
g++ --version
python3 --version
```

### If Version Still Shows 1.24.0

Clear any cached PATH:
```tcsh
rehash
which sumo
sumo --version
```

### If veins_launchd Can't Find SUMO

```tcsh
# Verify SUMO is in PATH
echo $PATH | grep ".local/bin"

# If not, add it:
setenv PATH "$HOME/.local/bin:$PATH"
```

## Notes

- **Why SUMO 1.18.0?** This version uses TraCI API version 20, which is compatible with Veins 5.3.1
- **Veins Compatibility:** According to the README, Veins 5.3.1 was tested with SUMO 1.0.1, but 1.18.0 is more recent and should work
- **Alternative:** If 1.18.0 still has issues, try SUMO 1.0.1 or 0.32.0 as mentioned in the error message

## Version Compatibility Matrix

| Veins Version | Compatible SUMO Versions | TraCI API |
|---------------|-------------------------|-----------|
| 5.3           | 1.8.0 - 1.19.0          | 20        |
| 5.2           | 1.2.0 - 1.10.0          | 20        |
| 5.1           | 1.0.1, 1.2.0, 1.5.0     | 20        |

For best compatibility with ieeeV2X_2 project and Veins 5.3.1, SUMO 1.18.0 is recommended.
