# Siemens Device Status and Work Time Optimization

This repository contains Siemens TIA Portal components for device management, including HMI visibility scripts and PLC function blocks for optimizing device work time.

## Repository Contents

### 1. PLC Function Blocks (SCL)

- **FB_Device_WorkTime_Optimizer.scl** - Main function block for managing and optimizing work time across 6 devices
- **UDT_Device_Status.scl** - User Defined Type for device status tracking
- **Example_Usage.scl** - Complete implementation examples and usage guide
- **FB_Documentation.md** - Comprehensive documentation for the optimizer function block

### 2. HMI Scripts (JavaScript)

- **HMI_Visibility_Scripts.js** - Visibility triggers for sluice gate status display

---

## FB_Device_WorkTime_Optimizer - Quick Start

The Device Work Time Optimizer is a sophisticated function block that manages up to 6 devices with intelligent scheduling, load balancing, and comprehensive statistics.

### Key Features

✓ **4 Scheduling Modes**: Round Robin, Least Used, Priority-Based, Balanced Runtime
✓ **Configurable Simultaneous Devices**: Run 1-6 devices at the same time
✓ **Load Balancing**: Automatic runtime equalization across devices
✓ **Fault Handling**: Individual device fault detection and recovery
✓ **Statistics Tracking**: Runtime, cycle counts, utilization, efficiency
✓ **Manual/Auto Modes**: Full automatic scheduling or manual control
✓ **Flexible Timing**: Configurable work duration and idle times

### Basic Usage

```scl
// Declare instance
VAR
    DeviceOptimizer : FB_Device_WorkTime_Optimizer;
END_VAR

// Call in your program
DeviceOptimizer(
    Enable := TRUE,
    AutoMode := TRUE,
    MaxSimultaneousDevices := 2,      // Run 2 devices at once
    SchedulingMode := 2,               // Least used scheduling
    DeviceRequest := MyDeviceRequests, // Your work requests
    DeviceAvailable := MyDeviceStatus,
    DeviceFault := MyDeviceFaults,
    WorkDuration := T#30S,             // 30 second work cycles
    MinIdleTime := T#5S                // 5 second break between cycles
);
```

See **Example_Usage.scl** for complete implementation examples.
See **FB_Documentation.md** for detailed documentation.

---

## HMI Visibility Script - Original Problem

### Problem Description

The original script was showing the object in all scenarios instead of only when the gate is Opening OR Closing.

## Root Causes Identified

1. **Tag Path Mismatch**: Used `Device.Status.*` instead of `HMI_Sluice_Gate.Status.*`
2. **Data Type Issues**: Boolean tags from PLC often come as 0/1 numeric values
3. **No Error Handling**: Missing null checks and quality validation

## Solution

The corrected script is in `HMI_Visibility_Scripts.js` with multiple versions:

- **Main Version**: Production-ready with error handling (recommended)
- **Debug Version**: Includes console logging for troubleshooting
- **Numeric Comparison Version**: Explicit 0/1 checking
- **Quality Check Version**: Validates tag quality before reading
- **Device Path Version**: Alternative if using `Device.*` tag structure

## How to Use

1. Open your HMI project in TIA Portal
2. Navigate to your screen with the visibility object
3. Copy the appropriate function from `HMI_Visibility_Scripts.js`
4. Paste it into your screen's script section
5. Bind the function to your object's **Visible** property (not Value!)
6. **Verify the exact tag names** from your HMI Tag table

## Tag Structure Expected

```
HMI_Sluice_Gate.Status.Opening  (BOOL or INT 0/1)
HMI_Sluice_Gate.Status.Closing  (BOOL or INT 0/1)
```

## Expected Behavior

| Opening | Closing | Object Visible |
|---------|---------|----------------|
| 0       | 0       | NO (Hidden)    |
| 1       | 0       | YES            |
| 0       | 1       | YES            |
| 1       | 1       | YES            |

## Troubleshooting

If the object is still visible in all scenarios:

1. **Use the Debug version** - Check console output in HMI Runtime Diagnostics
2. **Verify tag paths** - Copy exact names from your Tag table
3. **Check tag quality** - Ensure tags show green/good quality
4. **Test with simulation** - Manually toggle tag values
5. **Verify binding** - Function must be on Visible property, not another event

## Related Objects

You mentioned having 3 objects total:
- Fully Opened (working)
- Fully Closed (working)
- Opening/Closing (this script fixes it)

Make sure each object has its own visibility condition and they don't overlap.

## Questions?

If the script still doesn't work, check:
- Are you using the correct tag paths?
- What data type are the tags (BOOL vs INT)?
- Can you see the tags updating in the watch table?

---

## File Structure

```
Device_Status_FB/
├── FB_Device_WorkTime_Optimizer.scl  # Main PLC function block
├── UDT_Device_Status.scl             # Device status data type
├── Example_Usage.scl                 # Implementation examples
├── FB_Documentation.md               # Complete documentation
├── HMI_Visibility_Scripts.js         # HMI visibility scripts
└── README.md                         # This file
```

## Getting Started

1. **For PLC Development**:
   - Import `FB_Device_WorkTime_Optimizer.scl` into TIA Portal
   - Import `UDT_Device_Status.scl`
   - Review `Example_Usage.scl` for implementation patterns
   - Read `FB_Documentation.md` for detailed configuration

2. **For HMI Development**:
   - Use scripts from `HMI_Visibility_Scripts.js`
   - Follow the HMI section above for visibility triggers

## License

This code is provided for use in Siemens TIA Portal projects.
