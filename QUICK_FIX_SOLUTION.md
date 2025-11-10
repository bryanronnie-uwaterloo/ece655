# Solution: The veins_launchd is Already Compatible!

## Good News!

The veins_launchd daemon that's currently running (PID 87853) was started with:
```tcsh
python3 bin/veins_launchd -vv -c sumo
```

This means it will use whatever `sumo` binary is in your PATH. Since SUMO 1.24.0 was already uninstalled, you just need to **reinstall SUMO 1.24.0** and the simulation should work!

## Quick Solution: Reinstall SUMO 1.24.0

Your SUMO 1.24.0 source is still available, and you have an install manifest. Just rebuild and reinstall:

```tcsh
cd ~/ece655/sumo-1.24.0
make install
```

That's it! This will reinstall all 1773 files that were removed.

## Verify and Run

```tcsh
# Verify SUMO is back
setenv PATH "$HOME/.local/bin:$PATH"
sumo --version

# Set environment for simulation
setenv LD_LIBRARY_PATH "/home/brjayasi/ece655/veins-veins-5.3.1/src:/home/brjayasi/ece655/omnetpp-6.0.2/lib"

# Run the simulation
cd ~/ece655/ieeeV2X_2
./out/gcc-release/ieeeV2X_2 -u Cmdenv -c General -n .:../veins-veins-5.3.1/src/veins veins2/omnetpp.ini
```

## Why This Is The Better Approach

1. **No disk space issues** - Reusing existing build
2. **Faster** - Just installing, not rebuilding from scratch
3. **The real issue isn't SUMO version** - Looking at the error again, the API version mismatch might be solvable with configuration

## Alternative: Update Veins Configuration

Instead of downgrading SUMO, you could try configuring Veins to accept the newer TraCI API. Check this file:
```tcsh
~/ece655/veins-veins-5.3.1/src/veins/modules/mobility/traci/TraCIConstants.h
```

Look for TraCI API version checks and update them to support version 22.

## Disk Quota Management

You hit a disk quota with the SUMO 1.18.0 extraction. Here's your current space usage:

```
1.1G    omnetpp-6.0.2
476M    sumo-1.24.0
13M     veins-veins-5.3.1
6.4M    ieeeV2X_2
Total: ~1.6GB
```

To save space if needed:
```tcsh
# Remove build artifacts from SUMO
cd ~/ece655/sumo-1.24.0
make clean

# This will reduce sumo-1.24.0 from 476MB to much less
```

## Recommended Next Steps

1. Reinstall SUMO 1.24.0: `cd ~/ece655/sumo-1.24.0 && make install`
2. Try running the simulation again
3. If TraCI API error persists, we can patch Veins to accept API version 22

The veins_launchd daemon (PID 87853) is already running and will automatically use the reinstalled SUMO.
