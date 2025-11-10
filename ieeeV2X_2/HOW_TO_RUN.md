# How to Run the ieeeV2X_2 Project

This document provides step-by-step instructions to run the ieeeV2X_2 V2X simulation project.

## Prerequisites

- OMNeT++ 6.0.2 (installed at `/home/brjayasi/ece655/omnetpp-6.0.2`)
- SUMO 1.24.0 (installed at `/home/brjayasi/.local/bin/sumo`)
- Veins 5.3.1 (installed at `/home/brjayasi/ece655/veins-veins-5.3.1`)

## Known Issue: TraCI API Version Mismatch

**Current Status:** The simulation fails with the following error:
```
TraCI server reports unsupported TraCI API version: 22. We recommend using Sumo version 1.0.1 or 0.32.0
```

**Problem:** Veins 5.3.1 expects SUMO version 1.0.1 or 0.32.0, but SUMO 1.24.0 is installed.

**Solutions:**
1. **Option A (Recommended):** Download and use a newer version of Veins compatible with SUMO 1.24.0
   - Visit: https://veins.car2x.org/download/
   - Download Veins 5.4 or later which supports newer SUMO versions

2. **Option B:** Downgrade SUMO to version 1.0.1 or 0.32.0 (not recommended as you lose newer features)

## Setup Instructions

### 1. Set Up Environment (for tcsh shell)

```tcsh
# Add OMNeT++ to PATH
setenv PATH "/home/brjayasi/ece655/omnetpp-6.0.2/bin:$PATH"

# Add SUMO to PATH
setenv PATH "$HOME/.local/bin:$PATH"

# Set library path
setenv LD_LIBRARY_PATH "/home/brjayasi/ece655/veins-veins-5.3.1/src:/home/brjayasi/ece655/omnetpp-6.0.2/lib"
```

### 2. Required Modifications to Veins (Already Applied)

As per the README, the following modifications have been made:

**a) Made `sendFrame` virtual in Mac1609_4.h:**
- File: `/home/brjayasi/ece655/veins-veins-5.3.1/src/veins/modules/mac/ieee80211p/Mac1609_4.h`
- Line 217 changed from:
  ```cpp
  void sendFrame(Mac80211Pkt* frame, omnetpp::simtime_t delay, Channel channelNr, MCS mcs, double txPower_mW);
  ```
  to:
  ```cpp
  virtual void sendFrame(Mac80211Pkt* frame, omnetpp::simtime_t delay, Channel channelNr, MCS mcs, double txPower_mW);
  ```

**b) Added two data members to BaseFrame1609_4.msg:**
- File: `/home/brjayasi/ece655/veins-veins-5.3.1/src/veins/modules/messages/BaseFrame1609_4.msg`
- Added:
  ```cpp
  LAddress::L2Type senderAddress = -1;     //sender of frame (-1 for any) 
  simtime_t sentTime = SIMTIME_ZERO;       //the time this frame is sent at MAC level
  ```

### 3. Build Veins

```tcsh
cd /home/brjayasi/ece655/veins-veins-5.3.1
./configure
make MODE=release -j4
```

### 4. Build ieeeV2X_2 Project

```tcsh
cd /home/brjayasi/ece655/ieeeV2X_2
opp_makemake -f --deep -O out -KVEINS_PROJ=../veins-veins-5.3.1 -DVEINS_IMPORT -I. -I'$(VEINS_PROJ)/src' -Isrc -L'$(VEINS_PROJ)/src' -lveins'$(D)'
make MODE=release -j4
```

### 5. Start veins_launchd Daemon

The daemon is already running (PID 87853). To start it manually:

```tcsh
cd /home/brjayasi/ece655/veins-veins-5.3.1
python3 bin/veins_launchd -vv -c /home/brjayasi/.local/bin/sumo &
```

To check if it's running:
```tcsh
ps aux | grep veins_launchd | grep -v grep
```

To kill it if needed:
```tcsh
kill -9 <PID>
```

### 6. Run the Simulation (Once Version Mismatch is Resolved)

```tcsh
cd /home/brjayasi/ece655/ieeeV2X_2
./out/gcc-release/ieeeV2X_2 -u Cmdenv -c General -n .:../veins-veins-5.3.1/src/veins veins2/omnetpp.ini
```

Or for GUI mode:
```tcsh
./out/gcc-release/ieeeV2X_2 -u Qtenv -c General -n .:../veins-veins-5.3.1/src/veins veins2/omnetpp.ini
```

## Simulation Parameters

The simulation configuration is in `veins2/omnetpp.ini`. Key parameters:

- **dataSize**: 2000 bit (packet size)
- **avgWsm**: 2000 us (average message interval)
- **numVehicles**: 1, 2, 4, 6, 8, 16, 32 (number of vehicles)
- **CWmin**: 5..1024 (contention window minimum)
- **Simulation time**: 200 seconds

## Troubleshooting

### Library Not Found Errors
Make sure `LD_LIBRARY_PATH` is set correctly:
```tcsh
setenv LD_LIBRARY_PATH "/home/brjayasi/ece655/veins-veins-5.3.1/src:/home/brjayasi/ece655/omnetpp-6.0.2/lib"
```

### veins_launchd Port Already in Use
```tcsh
lsof -ti:9999
kill -9 <PID>
```

### TraCI API Version Mismatch
This is the current blocker. Upgrade Veins to a version compatible with SUMO 1.24.0.

## Next Steps

1. Download Veins 5.4 or later from https://veins.car2x.org/download/
2. Extract to `/home/brjayasi/ece655/`
3. Apply the same modifications from the README
4. Rebuild both Veins and ieeeV2X_2
5. Run the simulation

## Additional Resources

- Veins Documentation: https://veins.car2x.org/documentation/
- OMNeT++ Manual: https://doc.omnetpp.org/
- SUMO Documentation: https://sumo.dlr.de/docs/

