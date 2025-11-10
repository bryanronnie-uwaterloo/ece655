# Lab 2 Quick Start Guide

## Current Status ✅
- Part 1.1: Dual-application V2X system **COMPLETE**
- Part 1.2: Internal collisions tracking **READY TO RUN**
- Part 1.3: Separate aPDR analysis **COMPLETE & TESTED** ✨

**Latest Update:** Fixed signal handling and UP parameter caching. Test run successful with separate aPDR tracking for App1 (aPDR=99.4%) and App2 (aPDR=99.4%).

## Quick Commands

### Run Part 1.2 (Internal Collisions)
```bash
cd ~/ece655/ieeeV2X_2
setenv PATH ~/ece655/omnetpp-6.0.2/bin:~/.local/bin:${PATH}
setenv LD_LIBRARY_PATH ~/ece655/veins-veins-5.3.1/src:~/ece655/omnetpp-6.0.2/lib

./out/gcc-release/ieeeV2X_2 -u Cmdenv -c Lab2_InternalCollisions \
  -n ".:veins2:../veins-veins-5.3.1/src/veins" \
  -l ../veins-veins-5.3.1/src/veins \
  -f veins2/omnetpp.ini

# Analyze (after completion)
cd veins2
python3 analyze_internal_collisions.py
```
**Runs:** 40 (8 CWmin × 5 reps)  
**Time:** ~1-2 hours  
**Output:** Box plot showing internal collisions vs CWmin

### Run Part 1.3 (aPDR Analysis)
```bash
cd ~/ece655/ieeeV2X_2
setenv PATH ~/ece655/omnetpp-6.0.2/bin:~/.local/bin:${PATH}
setenv LD_LIBRARY_PATH ~/ece655/veins-veins-5.3.1/src:~/ece655/omnetpp-6.0.2/lib

./out/gcc-release/ieeeV2X_2 -u Cmdenv -c Lab2_aPDR \
  -n ".:veins2:../veins-veins-5.3.1/src/veins" \
  -l ../veins-veins-5.3.1/src/veins \
  -f veins2/omnetpp.ini

# Analyze (after completion)
cd veins2
python3 analyze_apdr.py
```
**Runs:** 168 (7 numV × 8 CWmin × 3 reps)  
**Time:** ~6-8 hours  
**Output:** Two graphs (App1 & App2) showing aPDR vs CWmin

## Files for Submission

### Source Code (Modified):
1. `veins2/MyVeinsCarApp.ned`
2. `veins2/MyVeinsCarApp.h`
3. `veins2/MyVeinsCarApp.cc`
4. `veins2/MyVeinsRSUApp.h`
5. `veins2/MyVeinsRSUApp.cc`
6. `veins2/omnetpp.ini`

### Analysis Scripts:
7. `veins2/analyze_internal_collisions.py`
8. `veins2/analyze_apdr.py`

### Documentation:
9. `LAB2_IMPLEMENTATION.md` - Complete implementation details
10. `LAB2_PART1.3_GUIDE.md` - Part 1.3 specific guide

### Results (Generated):
11. `internal_collisions_boxplot.pdf`
12. `apdr_comparison.pdf`

## Monitor Progress
```bash
# Part 1.2
watch -n 10 'ls ~/ece655/ieeeV2X_2/veins2/results/Lab2_InternalCollisions*.sca | wc -l'

# Part 1.3
watch -n 10 'ls ~/ece655/ieeeV2X_2/veins2/results/Lab2_aPDR*.sca | wc -l'
```

## Configurations Summary

| Config | Purpose | Runs | Key Parameters |
|--------|---------|------|----------------|
| Lab2_Test | Quick validation | 8 | numV=2, UP1={0,3}, UP2={1,4}, CWmin={15,31} |
| Lab2_InternalCollisions | Part 1.2 | 40 | numV=8, UP1=5, UP2=3, CWmin={5..1023}, repeat=5 |
| Lab2_aPDR | Part 1.3 | 168 | numV={1..32}, UP1=5, UP2=3, CWmin={5..1023}, repeat=3 |

## Need Help?
- Full details: `LAB2_IMPLEMENTATION.md`
- Part 1.3 details: `LAB2_PART1.3_GUIDE.md`
- Check logs: `tail -f nohup.out` (if running in background)
