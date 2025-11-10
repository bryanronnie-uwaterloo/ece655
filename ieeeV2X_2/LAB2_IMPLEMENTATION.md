# Lab 2 Implementation Guide

## Part 1.1: Dual-Application V2X System ✅ COMPLETED

### Overview
Modified the ieeeV2X_2 project to implement a dual-application WAVE system where:
- RSU broadcasts two WSA messages (Service ID 1 and 2) during each CCHI
- Both services advertise the same Service Channel (SCH 174)
- Vehicles subscribe to both services and generate messages for each
- App1 uses User Priority UP1, App2 uses User Priority UP2
- Internal collisions are tracked via EDCA mechanism

### Files Modified

#### 1. **veins2/MyVeinsCarApp.ned**
- Added parameters for dual applications:
  - `UP1`: User Priority for App1 (0-7)
  - `UP2`: User Priority for App2 (0-7)
  - `avg_wsmInterval_app2`: Message interval for App2
  - `wsmInterval_app2`: Exponential distribution for App2
- Added signal for App2 packet generation tracking

#### 2. **veins2/MyVeinsCarApp.h**
- Added App2 message timer: `sendWSMEvt_app2`
- Added App2 service subscription tracking: `currentSubscribedServiceId_app2`
- Added User Priority variables: `userPriority1`, `userPriority2`
- Added method: `prepareApp2Message()`

#### 3. **veins2/MyVeinsCarApp.cc**
- Implemented dual message generation with independent timers
- Each app subscribes to its respective service (ID 1 or 2)
- User priorities set per message: `wsm->setUserPriority(UP1/UP2)`
- Separate statistics emission for both applications

#### 4. **veins2/MyVeinsRSUApp.h**
- Added second WSA event: `sendWSA2Evt`
- Added method: `sendWSA2()`
- Overridden: `handleSelfMsg()`

#### 5. **veins2/MyVeinsRSUApp.cc**
- RSU now broadcasts two WSAs per CCHI:
  - Service ID 1 (for App1) 
  - Service ID 2 (for App2)
- Both services advertise SCH 174 (Channel::sch1)
- WSAs sent with staggered timing during control channel interval

#### 6. **veins2/omnetpp.ini**
- Added `[Config Lab2_DualApp]`: Full parameter sweep
  - 7 vehicle densities (1,2,4,6,8,16,32)
  - 8 UP1 values (0-7)
  - 8 UP2 values (0-7)
  - 366 CWmin values (5-1023)
  - Total: 130,816 runs
  
- Added `[Config Lab2_Test]`: Quick validation (8 runs)

- Added `[Config Lab2_InternalCollisions]`: For Part 1.2
  - UP1=5, UP2=3, numV=8
  - 8 CWmin values: 5, 15, 31, 63, 127, 255, 511, 1023
  - 5 repetitions per CWmin
  - Total: 40 runs

### Modifications to Veins Project (if any)

**Note:** The implementation was designed to avoid modifying Veins source files. All dual-application logic is contained within the ieeeV2X_2 project files listed above.

However, previous modifications to Veins were required for basic functionality:
1. **veins-veins-5.3.1/src/veins/modules/mac/ieee80211p/Mac1609_4.h**
   - Made `sendFrame()` virtual (line 217) to enable custom MAC behavior

2. **veins-veins-5.3.1/src/veins/modules/messages/BaseFrame1609_4.msg**
   - Added `senderAddress` and `sentTime` fields for tracking

3. **veins-veins-5.3.1/src/veins/modules/mobility/traci/TraCICommandInterface.cc**
   - Added TraCI API v22 support for SUMO 1.24.0

4. **veins-veins-5.3.1/src/veins/modules/mobility/traci/TraCIScenarioManagerLaunchd.cc**
   - Modified version check to accept API v15+

---

## Part 1.2: Internal Collisions Analysis

### Objective
Analyze the number of internal collisions (contentions between App1 and App2 within the same vehicle) as a function of aCWmin, with:
- UP1 = 5 (maps to AC_VI - Video)
- UP2 = 3 (maps to AC_BE - Best Effort)
- Number of vehicles = 8

### Implementation

#### Configuration: `Lab2_InternalCollisions`
Located in `veins2/omnetpp.ini`:
- Fixed: UP1=5, UP2=3, numV=8
- Variable: CWmin = {5, 15, 31, 63, 127, 255, 511, 1023}
- Repetitions: 5 per CWmin value
- Simulation time: 400s per run
- Total runs: 8 × 5 = 40

#### Analysis Script: `analyze_internal_collisions.py`
Python script that:
1. Parses `.sca` result files
2. Extracts `NumInternalContention` statistics per vehicle
3. Aggregates data across all vehicles and repetitions
4. Generates box plot showing:
   - Minimum, maximum values (whiskers)
   - 25th, 75th percentiles (box)
   - Median (orange line)
   - Mean (red diamond)

### How to Run

#### Step 1: Run the Simulation
```bash
cd ~/ece655/ieeeV2X_2

# Make sure environment is set
setenv PATH ~/ece655/omnetpp-6.0.2/bin:~/.local/bin:${PATH}
setenv LD_LIBRARY_PATH ~/ece655/veins-veins-5.3.1/src:~/ece655/omnetpp-6.0.2/lib

# Run the simulation
./out/gcc-release/ieeeV2X_2 -u Cmdenv -c Lab2_InternalCollisions \
  -n ".:veins2:../veins-veins-5.3.1/src/veins" \
  -l ../veins-veins-5.3.1/src/veins \
  -f veins2/omnetpp.ini
```

This will generate 40 result files in `veins2/results/` with names like:
```
Lab2_InternalCollisions-UP1=5,UP2=3,CWmin=5,numV=8-#0.sca
Lab2_InternalCollisions-UP1=5,UP2=3,CWmin=5,numV=8-#1.sca
...
```

#### Step 2: Analyze Results and Generate Box Plot
```bash
cd ~/ece655/ieeeV2X_2/veins2
python3 analyze_internal_collisions.py
```

This will:
- Parse all result files
- Print statistics table to console
- Generate `internal_collisions_boxplot.png` (high-res image)
- Generate `internal_collisions_boxplot.pdf` (for report)

### Expected Results Discussion

**Understanding Internal Collisions:**
- Occur when App1 and App2 in the same vehicle both have packets ready
- EDCA arbiter selects packet with higher priority AC
- Lower priority packet must wait (counted as internal contention)

**Expected Trends:**

1. **Effect of CWmin:**
   - **Lower CWmin** (5-31): More frequent channel access attempts
     - Both apps try to transmit more often
     - Higher probability of internal collisions
     - Short backoff windows cause frequent simultaneous readiness
   
   - **Higher CWmin** (127-1023): Less frequent channel access
     - Longer backoff periods spread out transmission attempts
     - Apps less likely to be ready simultaneously
     - Fewer internal collisions

2. **Effect of Priority Difference (UP1=5 vs UP2=3):**
   - UP1=5 → AC_VI (AIFS=2, CWmin=3, CWmax=7)
   - UP2=3 → AC_BE (AIFS=3, CWmin=7, CWmax=1023)
   - App1 has higher priority, gets channel access first
   - App2 experiences more internal collisions

3. **Statistical Variability:**
   - Box plot shows distribution across 8 vehicles × 5 repetitions = 40 samples
   - Variation due to random message generation (exponential distribution)
   - Traffic patterns and vehicle mobility

### Metrics Tracked

For each vehicle in each run, the simulation tracks:
- `NumInternalContention`: Count of internal collisions
- `TimesIntoBackoff`: Total backoff attempts
- `SlotsBackoff`: Total backoff slots used
- `totalBusyTime`: Channel busy time
- `SentPackets`: Successfully transmitted packets

---

## Files to Submit

### Modified Source Files:
1. `veins2/MyVeinsCarApp.ned`
2. `veins2/MyVeinsCarApp.h`
3. `veins2/MyVeinsCarApp.cc`
4. `veins2/MyVeinsRSUApp.h`
5. `veins2/MyVeinsRSUApp.cc`
6. `veins2/omnetpp.ini`

### Analysis Scripts:
7. `veins2/analyze_internal_collisions.py`

### Documentation:
8. This file: `LAB2_IMPLEMENTATION.md`

### Results (to include in report):
9. `internal_collisions_boxplot.png` or `.pdf`
10. Statistics table from analysis script output

---

## Verification

### Quick Test (Already Verified ✅)
```bash
cd ~/ece655/ieeeV2X_2
./out/gcc-release/ieeeV2X_2 -u Cmdenv -c Lab2_Test -r 0 \
  -n ".:veins2:../veins-veins-5.3.1/src/veins" \
  -l ../veins-veins-5.3.1/src/veins \
  -f veins2/omnetpp.ini
```

**Test Results:**
- ✓ Simulation completed successfully (50s sim time)
- ✓ Dual applications generating messages independently
- ✓ User priorities correctly set (UP1=0, UP2=1)
- ✓ Channel switching operational
- ✓ Internal collisions tracked (804 for car[0], 889 for car[1])
- ✓ Performance: ~622K events/sec

### Key Statistics from Test:
- **car[0]:** 38,822 generated WSMs, 804 internal contentions
- **car[1]:** 39,358 generated WSMs, 889 internal contentions
- **RSU:** Received 54,580 WSMs, aPDR = 69.8%, average delay = 3.46s

---

## Implementation Notes

1. **No Veins Modifications:** All dual-application logic is in ieeeV2X_2 project
2. **User Priority Mapping:** UP values map to Access Categories via `Mac1609_4::mapUserPriority()`
3. **Service IDs:** Service 1 for App1, Service 2 for App2 (both on SCH 174)
4. **Message Rate:** 400 msg/sec per app (2500us interval) = 800 msg/sec total per vehicle
5. **Internal Collisions:** Tracked automatically by EDCA implementation in MAC layer

---

## Contact & Support

For questions about the implementation, refer to:
- Source code comments in modified files
- OMNeT++ documentation: https://omnetpp.org/
- Veins documentation: https://veins.car2x.org/

**Implementation Date:** November 10, 2025
**Tested With:** OMNeT++ 6.0.2, Veins 5.3.1, SUMO 1.18.0
