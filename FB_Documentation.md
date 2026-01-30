# FB_Device_WorkTime_Optimizer - Comprehensive Documentation

## Overview

The `FB_Device_WorkTime_Optimizer` is a sophisticated Siemens SCL Function Block designed to manage and optimize work time distribution across up to 6 devices. It provides intelligent scheduling, load balancing, fault handling, and comprehensive statistics tracking.

## Table of Contents

1. [Key Features](#key-features)
2. [Input Parameters](#input-parameters)
3. [Output Parameters](#output-parameters)
4. [Scheduling Modes](#scheduling-modes)
5. [Device States](#device-states)
6. [Error Codes](#error-codes)
7. [Load Balancing](#load-balancing)
8. [Usage Examples](#usage-examples)
9. [Performance Considerations](#performance-considerations)
10. [Troubleshooting](#troubleshooting)

---

## Key Features

### 1. **Flexible Scheduling**
- 4 different scheduling algorithms
- Configurable number of simultaneous devices (1-6)
- Priority-based or balanced workload distribution

### 2. **Intelligent Load Balancing**
- Automatic runtime equalization across devices
- Runtime deviation monitoring
- Utilization tracking per device

### 3. **Comprehensive State Management**
- 6 distinct device states (Idle, Requested, Running, Cooldown, Fault, Maintenance)
- Automatic state transitions
- Manual override capability

### 4. **Fault Handling**
- Individual device fault detection
- Automatic error recovery
- Error counting and logging

### 5. **Statistics Tracking**
- Total runtime per device
- Cycle counts
- System efficiency metrics
- Device utilization percentages

### 6. **Operational Modes**
- Automatic scheduling mode
- Manual control mode
- Hybrid mode support

### 7. **Configurable Timing**
- Adjustable work duration
- Minimum idle time between cycles
- Cooldown periods

---

## Input Parameters

### Control Inputs

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `Enable` | Bool | - | Master enable for the function block |
| `Reset` | Bool | - | Reset all statistics and return to initial state |
| `AutoMode` | Bool | TRUE | TRUE = Automatic scheduling, FALSE = Manual mode |

### Configuration Inputs

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| `MaxSimultaneousDevices` | Int | 2 | 1-6 | Number of devices that can run simultaneously |
| `SchedulingMode` | Int | 1 | 1-4 | Scheduling algorithm (see [Scheduling Modes](#scheduling-modes)) |
| `WorkDuration` | Time | T#30S | - | Default work duration per device cycle |
| `MinIdleTime` | Time | T#5S | - | Minimum idle time between consecutive device runs |
| `EnableLoadBalancing` | Bool | TRUE | - | Enable runtime balancing across devices |
| `MaxRuntimeDeviation` | Real | 10.0 | 0-100 | Maximum allowed runtime deviation percentage |

### Device-Specific Inputs

| Parameter | Type | Description |
|-----------|------|-------------|
| `DeviceRequest[1..6]` | Bool Array | External request to start device work (rising edge triggered) |
| `DeviceManualStart[1..6]` | Bool Array | Manual start command for each device |
| `DeviceManualStop[1..6]` | Bool Array | Manual stop command for each device |
| `DevicePriority[1..6]` | Int Array | Priority level for each device (0=lowest, 100=highest) |
| `DeviceAvailable[1..6]` | Bool Array | Device availability status (default: all TRUE) |
| `DeviceFault[1..6]` | Bool Array | Device fault status input |

---

## Output Parameters

### System Outputs

| Parameter | Type | Description |
|-----------|------|-------------|
| `SystemReady` | Bool | System is ready to accept new requests |
| `SystemError` | Bool | System error detected |
| `ErrorCode` | Word | Error code details (see [Error Codes](#error-codes)) |
| `ActiveDeviceCount` | Int | Number of currently running devices |
| `PendingRequestCount` | Int | Number of devices waiting to run |
| `TotalCyclesCompleted` | DInt | Total work cycles completed across all devices |
| `CurrentScheduleIndex` | Int | Index of device currently being scheduled |

### Device Outputs

| Parameter | Type | Description |
|-----------|------|-------------|
| `DeviceRun[1..6]` | Bool Array | Run command for each device |
| `DeviceBusy[1..6]` | Bool Array | Device is currently working |
| `DeviceIdle[1..6]` | Bool Array | Device is idle and ready |

### Internal Statistics (accessible via DB)

| Parameter | Type | Description |
|-----------|------|-------------|
| `DeviceRuntime[1..6]` | Time Array | Total runtime for each device |
| `DeviceCycleCount[1..6]` | DInt Array | Number of cycles completed per device |
| `DeviceErrorCount[1..6]` | Int Array | Error count per device |
| `DeviceUtilization[1..6]` | Real Array | Utilization percentage (0-100%) |
| `SystemEfficiency` | Real | Overall system efficiency |
| `RuntimeBalance` | Real | Runtime balance factor (0-100%, 100% = perfect balance) |

---

## Scheduling Modes

### Mode 1: Round Robin (`SCHED_ROUND_ROBIN`)

**Description:** Devices are selected in sequential order (1→2→3→4→5→6→1...)

**Best For:**
- Equal distribution of work
- Simple, predictable scheduling
- No priority requirements

**Advantages:**
- Guaranteed fairness
- Predictable sequence
- Lowest computational overhead

**Example:**
```scl
MaxSimultaneousDevices := 2;
SchedulingMode := 1;
```
If devices 1, 3, 5 request work, they'll be served in order: 1, 3, 5, 1, 3, 5...

---

### Mode 2: Least Used (`SCHED_LEAST_USED`)

**Description:** Always selects the device with the lowest total runtime

**Best For:**
- Even wear distribution
- Maximizing equipment lifespan
- Balancing maintenance schedules

**Advantages:**
- Automatic load balancing
- Prevents overuse of specific devices
- Extends equipment life

**Example:**
```scl
MaxSimultaneousDevices := 3;
SchedulingMode := 2;
```
Device runtimes: [100h, 95h, 110h, 98h, 105h, 92h]
Selection priority: Device 6 (92h) → Device 2 (95h) → Device 4 (98h)

---

### Mode 3: Priority Based (`SCHED_PRIORITY_BASED`)

**Description:** Selects devices based on priority value (highest first)

**Best For:**
- Critical vs. non-critical operations
- Emergency response systems
- Hierarchical process control

**Advantages:**
- Critical devices get preference
- Flexible priority assignment
- Emergency override capability

**Example:**
```scl
SchedulingMode := 3;
DevicePriority[1] := 100;  // Critical
DevicePriority[2] := 50;   // Normal
DevicePriority[3] := 50;   // Normal
DevicePriority[4] := 10;   // Low priority
```
Even if Device 4 requests first, Device 1 will be served first if it requests.

---

### Mode 4: Balanced Runtime (`SCHED_BALANCED_RUNTIME`)

**Description:** Combination of least-used scheduling with load balancing enforcement

**Best For:**
- Long-term operation optimization
- Maintenance planning
- Quality systems requiring even usage

**Advantages:**
- Active runtime balancing
- Deviation monitoring
- Alerts when imbalance exceeds threshold

**Example:**
```scl
SchedulingMode := 4;
EnableLoadBalancing := TRUE;
MaxRuntimeDeviation := 15.0;  // Allow max 15% deviation
```
If average runtime is 100h, devices must stay within 85h-115h range.

---

## Device States

Each device operates in one of 6 states:

| State | Value | Description | DeviceRun | DeviceBusy | DeviceIdle |
|-------|-------|-------------|-----------|------------|------------|
| **IDLE** | 0 | Device ready and waiting | FALSE | FALSE | TRUE |
| **REQUESTED** | 1 | Work requested, waiting for scheduler | FALSE | FALSE | FALSE |
| **RUNNING** | 2 | Device actively working | TRUE | TRUE | FALSE |
| **COOLDOWN** | 3 | Work complete, cooling down | FALSE | FALSE | FALSE |
| **FAULT** | 4 | Device in fault state | FALSE | FALSE | FALSE |
| **MAINTENANCE** | 5 | Device in maintenance mode | FALSE | FALSE | FALSE |

### State Transitions

```
IDLE ←→ REQUESTED → RUNNING → COOLDOWN → IDLE
  ↓                                         ↑
FAULT ←---------------------------→ (fault cleared)
  ↓
MAINTENANCE
```

### State Descriptions

#### IDLE (0)
- Device is ready to accept work requests
- No timers running
- Can transition to REQUESTED when work arrives

#### REQUESTED (1)
- Work has been requested
- Waiting in queue for scheduler
- Will transition to RUNNING when selected and slots available

#### RUNNING (2)
- Device is actively performing work
- `WorkDuration` timer is running
- Transitions to COOLDOWN when timer expires
- Can be manually stopped to COOLDOWN state

#### COOLDOWN (3)
- Work cycle completed
- `MinIdleTime` timer is running
- Prevents immediate restart
- Transitions to IDLE when cooldown complete

#### FAULT (4)
- Device fault detected via `DeviceFault` input
- Device is removed from scheduling
- Auto-recovery to IDLE when fault clears

#### MAINTENANCE (5)
- Reserved for planned maintenance
- Can be set externally
- Device is excluded from scheduling

---

## Error Codes

Error codes are bit-mapped Word values that can be combined:

| Error Code | Value | Description | Resolution |
|------------|-------|-------------|------------|
| `ERR_NONE` | 0x0000 | No error | - |
| `ERR_INVALID_MAX_DEVICES` | 0x0001 | MaxSimultaneousDevices out of range (1-6) | Set value between 1 and 6 |
| `ERR_INVALID_SCHEDULING_MODE` | 0x0002 | SchedulingMode out of range (1-4) | Set value between 1 and 4 |
| `ERR_DEVICE_FAULT` | 0x0010 | One or more devices in fault | Check DeviceFault inputs and device feedback |
| `ERR_SYSTEM_OVERLOAD` | 0x0020 | System overload detected | Reduce concurrent device count or request rate |
| `ERR_RUNTIME_IMBALANCE` | 0x0040 | Runtime imbalance exceeds threshold | Check device operation or adjust MaxRuntimeDeviation |
| `ERR_INITIALIZATION` | 0x0080 | Initialization error | Reset the function block |

### Error Code Examples

```scl
// Single error
ErrorCode = 16#0001  // Invalid max devices

// Multiple errors (bit-wise OR)
ErrorCode = 16#0011  // Invalid max devices + device fault

// Checking specific error
IF (ErrorCode AND 16#0010) <> 0 THEN
    // Device fault is present
END_IF;
```

---

## Load Balancing

### How It Works

Load balancing ensures even distribution of work across devices to:
- Extend equipment lifespan
- Prevent overuse of specific devices
- Enable predictable maintenance scheduling

### Key Parameters

1. **EnableLoadBalancing**: Master switch for load balancing
2. **MaxRuntimeDeviation**: Maximum allowed deviation (%) from average runtime

### Calculations

```
Average Runtime = (Sum of all device runtimes) / 6
Runtime Deviation = ((Max Runtime - Min Runtime) / Average Runtime) × 100%
Runtime Balance = 100% - Runtime Deviation
```

### Example

```
Device Runtimes:
Device 1: 100 hours
Device 2: 95 hours
Device 3: 110 hours
Device 4: 98 hours
Device 5: 105 hours
Device 6: 92 hours

Average = 600h / 6 = 100 hours
Max = 110 hours, Min = 92 hours
Deviation = (110 - 92) / 100 × 100% = 18%
Balance = 100% - 18% = 82%

If MaxRuntimeDeviation = 15%, an error will be triggered
```

### Balancing Strategies

**Mode 2 (Least Used):**
- Automatically favors devices with lower runtime
- Passive balancing - no warnings

**Mode 4 (Balanced Runtime):**
- Active balancing with deviation monitoring
- Generates error when imbalance exceeds threshold
- Best for strict balancing requirements

---

## Usage Examples

### Example 1: Basic Setup (2 Devices Simultaneously)

```scl
MyOptimizer(
    Enable := TRUE,
    AutoMode := TRUE,
    MaxSimultaneousDevices := 2,
    SchedulingMode := 1,  // Round robin
    DeviceRequest := MyDeviceRequests,
    DeviceAvailable := MyDeviceAvailable,
    DeviceFault := MyDeviceFaults,
    WorkDuration := T#30S,
    MinIdleTime := T#5S
);
```

### Example 2: Priority-Based Emergency System

```scl
// Set priorities
DevicePriority[1] := 100;  // Emergency pump
DevicePriority[2] := 75;   // Primary system
DevicePriority[3] := 75;   // Primary system
DevicePriority[4] := 50;   // Secondary
DevicePriority[5] := 50;   // Secondary
DevicePriority[6] := 25;   // Backup

MyOptimizer(
    Enable := TRUE,
    MaxSimultaneousDevices := 3,
    SchedulingMode := 3,  // Priority based
    DevicePriority := DevicePriority,
    // ... other parameters
);
```

### Example 3: Even Wear Distribution

```scl
MyOptimizer(
    Enable := TRUE,
    MaxSimultaneousDevices := 4,
    SchedulingMode := 4,  // Balanced runtime
    EnableLoadBalancing := TRUE,
    MaxRuntimeDeviation := 10.0,  // Max 10% deviation
    WorkDuration := T#1M,
    MinIdleTime := T#10S
);

// Monitor balance
IF MyOptimizer.RuntimeBalance < 90.0 THEN
    HMI_Warning_Imbalance := TRUE;
END_IF;
```

### Example 4: Manual Mode Operation

```scl
MyOptimizer(
    Enable := TRUE,
    AutoMode := FALSE,  // Manual mode
    DeviceManualStart[1] := HMI_Start_Device_1,
    DeviceManualStart[2] := HMI_Start_Device_2,
    DeviceManualStop[1] := HMI_Stop_Device_1,
    DeviceManualStop[2] := HMI_Stop_Device_2,
    // ... other parameters
);
```

### Example 5: Planned Maintenance

```scl
// Take device 3 offline for maintenance
DeviceAvailable[3] := FALSE;

// Or use the reserved maintenance state
MyOptimizer.DeviceState[3] := 5;  // MAINTENANCE state
```

### Example 6: Fast Cycling with Short Work Duration

```scl
MyOptimizer(
    Enable := TRUE,
    MaxSimultaneousDevices := 6,  // All devices can run
    SchedulingMode := 2,  // Least used
    WorkDuration := T#5S,  // Quick 5-second cycles
    MinIdleTime := T#1S,   // 1-second break
    EnableLoadBalancing := TRUE
);
```

---

## Performance Considerations

### Cycle Time

- **Assumed Cycle Time**: 100ms (configurable in code)
- **Statistics Update**: Every cycle
- **Timer Resolution**: Based on PLC cycle time

### CPU Load

| Scheduling Mode | Relative CPU Load | Notes |
|-----------------|-------------------|-------|
| Round Robin | Low | Simple index increment |
| Least Used | Medium | Compares 6 runtime values |
| Priority Based | Medium | Compares 6 priority values |
| Balanced Runtime | High | Runtime calculations + deviation monitoring |

### Memory Usage

- **Function Block**: ~2-3 KB
- **Instance Data**: ~1-2 KB per instance
- **Minimal impact** on PLC resources

### Optimization Tips

1. **Use Round Robin** for non-critical applications
2. **Limit concurrent devices** to reduce complexity
3. **Disable load balancing** if not needed
4. **Adjust MinIdleTime** based on actual device requirements
5. **Monitor ErrorCode** to catch configuration issues early

---

## Troubleshooting

### Problem: Devices not starting

**Possible Causes:**
1. `Enable = FALSE`
2. `MaxSimultaneousDevices` already reached
3. Device in FAULT state
4. `DeviceAvailable = FALSE`
5. `MinIdleTime` not elapsed

**Solution:**
```scl
// Check system status
IF NOT SystemReady THEN
    // Check error code
    IF (ErrorCode AND 16#0001) <> 0 THEN
        // Fix MaxSimultaneousDevices
    END_IF;
END_IF;

// Check individual device
IF NOT Device[1].Idle AND NOT Device[1].Busy THEN
    // Device is in REQUESTED, COOLDOWN, FAULT, or MAINTENANCE
    // Check DeviceState[1]
END_IF;
```

---

### Problem: Uneven runtime distribution

**Possible Causes:**
1. Using Round Robin instead of Least Used
2. Different priorities assigned
3. Some devices not available
4. Uneven work requests

**Solution:**
```scl
// Switch to balanced runtime mode
SchedulingMode := 4;
EnableLoadBalancing := TRUE;
MaxRuntimeDeviation := 15.0;

// Monitor balance
IF RuntimeBalance < 85.0 THEN
    // Investigate why specific devices are used more
END_IF;

// Check utilization per device
FOR i := 1 TO 6 DO
    IF DeviceUtilization[i] > 20.0 THEN
        // This device is used more than others
    END_IF;
END_FOR;
```

---

### Problem: ERR_RUNTIME_IMBALANCE error

**Possible Causes:**
1. MaxRuntimeDeviation set too low
2. Some devices unavailable for long periods
3. Priority-based scheduling creating imbalance

**Solution:**
```scl
// Option 1: Increase allowed deviation
MaxRuntimeDeviation := 20.0;

// Option 2: Switch to forced balancing
SchedulingMode := 4;  // Balanced runtime

// Option 3: Reset statistics
Reset := TRUE;  // Pulse to reset
```

---

### Problem: Low system efficiency

**Possible Causes:**
1. WorkDuration too short
2. MinIdleTime too long
3. Too few concurrent devices
4. Frequent faults

**Solution:**
```scl
// Increase efficiency by:
MaxSimultaneousDevices := 4;  // Run more devices
WorkDuration := T#45S;  // Longer work cycles
MinIdleTime := T#3S;    // Shorter idle time

// Monitor efficiency
IF SystemEfficiency < 50.0 THEN
    // Investigate bottlenecks
    IF PendingRequestCount > 3 THEN
        // Not enough concurrent devices
        MaxSimultaneousDevices := MaxSimultaneousDevices + 1;
    END_IF;
END_IF;
```

---

### Problem: Device stuck in RUNNING state

**Possible Causes:**
1. WorkDuration timer not configured
2. Device not advancing state machine
3. Cycle time issues

**Solution:**
```scl
// Manual recovery
DeviceManualStop[i] := TRUE;  // Force stop

// Or reset the device
DeviceFault[i] := TRUE;  // Set fault
// ... wait one cycle ...
DeviceFault[i] := FALSE;  // Clear fault
```

---

## Advanced Features

### Custom Statistics Tracking

Access internal statistics for custom monitoring:

```scl
// Create HMI display
FOR i := 1 TO 6 DO
    HMI_DeviceRuntime[i] := MyOptimizer.DeviceRuntime[i];
    HMI_DeviceCycles[i] := MyOptimizer.DeviceCycleCount[i];
    HMI_DeviceErrors[i] := MyOptimizer.DeviceErrorCount[i];
    HMI_DeviceUtilization[i] := MyOptimizer.DeviceUtilization[i];
END_FOR;

HMI_TotalCycles := MyOptimizer.TotalCyclesCompleted;
HMI_Efficiency := MyOptimizer.SystemEfficiency;
HMI_Balance := MyOptimizer.RuntimeBalance;
```

### Dynamic Scheduling Mode Change

```scl
// Switch modes based on conditions
IF EmergencyMode THEN
    SchedulingMode := 3;  // Priority based
    DevicePriority[1] := 100;  // Emergency device
ELSIF NormalOperation THEN
    SchedulingMode := 4;  // Balanced runtime
    EnableLoadBalancing := TRUE;
ELSIF MaintenanceMode THEN
    SchedulingMode := 1;  // Round robin
    MaxSimultaneousDevices := 1;  // One at a time
END_IF;
```

### Runtime-Based Maintenance Alerts

```scl
// Alert when device reaches maintenance threshold
CONST
    MAINTENANCE_THRESHOLD := T#1000H;  // 1000 hours
END_CONST;

FOR i := 1 TO 6 DO
    IF MyOptimizer.DeviceRuntime[i] > MAINTENANCE_THRESHOLD THEN
        MaintenanceRequired[i] := TRUE;
        // Optionally take device offline
        DeviceAvailable[i] := FALSE;
    END_IF;
END_FOR;
```

---

## Integration with HMI

### Recommended HMI Elements

1. **System Control Panel**
   - Enable/Disable button
   - Reset button
   - Auto/Manual mode selector
   - Max simultaneous devices slider (1-6)
   - Scheduling mode dropdown

2. **Device Status Display**
   - 6 device indicators showing state (color-coded)
   - Run/Busy/Idle/Fault indicators
   - Manual Start/Stop buttons per device
   - Runtime display per device
   - Cycle count per device

3. **Statistics Dashboard**
   - Total cycles completed
   - System efficiency gauge
   - Runtime balance gauge
   - Active device count
   - Pending requests count
   - Error code display

4. **Trend Displays**
   - Device utilization over time
   - Runtime balance trend
   - System efficiency trend
   - Cycle completion rate

### HMI Connection Example

```javascript
// WinCC Unified / TIA Portal HMI
// Read device status
var device1State = Tags["MyOptimizer"].DeviceState[1];
var device1Busy = Tags["MyOptimizer"].DeviceBusy[1];
var device1Runtime = Tags["MyOptimizer"].DeviceRuntime[1];

// Display state with color
if (device1State === 2) {
    deviceIndicator.BackgroundColor = "Green";  // Running
} else if (device1State === 4) {
    deviceIndicator.BackgroundColor = "Red";    // Fault
} else {
    deviceIndicator.BackgroundColor = "Gray";   // Other
}
```

---

## Version History

### v0.1 (Current)
- Initial release
- 4 scheduling modes
- 6 device support
- Load balancing
- Statistics tracking
- Fault handling
- Manual/Auto modes

---

## Support and Contact

For issues, improvements, or questions about this function block:
- Repository: Device_Status_FB
- Branch: claude/device-worktime-optimization-dCKcO

---

## License

This code is provided as-is for use in Siemens TIA Portal projects.

---

**End of Documentation**
