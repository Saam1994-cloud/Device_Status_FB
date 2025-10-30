# FB_DeviceManager - Device Management Function Block

## Overview
The `FB_DeviceManager` is a general-purpose Function Block designed to manage industrial devices such as pumps, motors, and similar equipment. It provides comprehensive control with manual/automatic mode selection, worktime tracking, timeout monitoring, and inverter speed control.

## Files
- `UDT_Device.scl` - User Defined Type containing all device data structures
- `FB_DeviceManager.scl` - Function Block implementation with control logic

## Interface

### Inputs
| Name | Type | Description |
|------|------|-------------|
| `Ready` | Bool | Device ready signal (highest priority). No start command is issued if Ready = FALSE |
| `Remote` | Bool | Device in remote mode (for future use) |
| `Running` | Bool | Device running feedback from field |

### Outputs
| Name | Type | Description |
|------|------|-------------|
| `Out_Command` | Bool | Start command output to device |
| `Inverter_Speed` | Real | Speed setpoint output to inverter (0.0 when stopped) |

### InOut
| Name | Type | Description |
|------|------|-------------|
| `Device` | UDT_Device | Complete device data structure containing commands, status, monitoring, timeout, and worktime |

### Static Variables (Internal)
| Name | Type | Description |
|------|------|-------------|
| `Timeout_Error` | Bool | Timeout error flag (set to 1 for one scan when timeout occurs) |
| `TimeoutTimer` | TON | Internal 30-second timeout timer |
| `Start_Latched` | Bool | Latched start command for manual mode |
| `WorkTime_Cycle_Counter` | DInt | Scan cycle counter for worktime tracking |

## Device UDT Structure

### Command Structure
```
Device.Command
    ├── Automatic (Bool)         - Automatic mode selected
    ├── Manual (Bool)            - Manual mode selected
    ├── CmdStart_Auto (Bool)     - Start command in automatic mode
    ├── CmdStart_Man (Bool)      - Start command in manual mode (latched by FB)
    ├── Inv_Speed_Man (Real)     - Inverter speed setpoint in manual mode
    └── Inv_Speed_Auto (Real)    - Inverter speed setpoint in automatic mode
```

### Status Structure
```
Device.Status
    ├── Ready (Bool)             - Device ready status (mirrors input)
    ├── Started (Bool)           - Device started status
    ├── Running (Bool)           - Device running status (mirrors input)
    ├── Automatic (Bool)         - Device currently in automatic mode
    ├── Manual (Bool)            - Device currently in manual mode
    └── Selector (Bool)          - Mode selector position (reserved)
```

### Monitor Structure
```
Device.Monitor
    ├── Frequency_Fbk (Real)     - Frequency feedback from inverter
    ├── Current (Real)           - Current consumption
    ├── Power (Real)             - Power consumption
    └── Voltage (Real)           - Voltage measurement
```

### Timeout Structure
```
Device.Timeout
    ├── PT (Time)                - Preset time (T#30s)
    ├── ET (Time)                - Elapsed time
    ├── IN (Bool)                - Timer input
    └── Q (Bool)                 - Timer output
```

### Worktime Structure (Enhanced)
```
Device.Worktime
    ├── Reset (Bool)             - Reset partial worktime counter
    ├── Total                    - Total worktime (CANNOT be reset)
    │   ├── Sec (SInt)          - Seconds (0-59)
    │   ├── Min (SInt)          - Minutes (0-59)
    │   ├── Hour (DInt)         - Hours (unlimited)
    │   ├── Day (DInt)          - Days (unlimited, rolls over at 7)
    │   ├── Week (DInt)         - Weeks (unlimited, rolls over at 4)
    │   ├── Month (DInt)        - Months (unlimited, rolls over at 12)
    │   └── Year (DInt)         - Years (unlimited)
    └── Partial                  - Partial worktime (CAN be reset by operator)
        ├── Sec (SInt)          - Seconds (0-59)
        ├── Min (SInt)          - Minutes (0-59)
        ├── Hour (DInt)         - Hours (unlimited)
        ├── Day (DInt)          - Days (unlimited, rolls over at 7)
        ├── Week (DInt)         - Weeks (unlimited, rolls over at 4)
        ├── Month (DInt)        - Months (unlimited, rolls over at 12)
        └── Year (DInt)         - Years (unlimited)
```

## Functional Description

### 1. Mode Selection Logic
- **Manual Mode**: Set `Device.Command.Manual = TRUE` to activate manual mode
- **Automatic Mode**: Set `Device.Command.Automatic = TRUE` to activate automatic mode
- Modes are mutually exclusive (only one can be active at a time)
- Status structure reflects the current active mode

### 2. Start Command Logic
The `Out_Command` output is controlled based on the active mode:

#### Manual Mode
- Operator sets `Device.Command.CmdStart_Man = TRUE` (typically from HMI button press)
- FB latches the command internally, so the button can be released
- Command remains latched until:
  - `Ready` input becomes FALSE
  - Mode is switched to Automatic
- The latched value is written back to `Device.Command.CmdStart_Man`

#### Automatic Mode
- External logic sets `Device.Command.CmdStart_Auto = TRUE/FALSE`
- No latching occurs - command follows the input directly
- Allows automatic control from other FBs or logic

#### Ready Priority
- `Ready` input has the **highest priority**
- If `Ready = FALSE`, no start command is issued regardless of mode
- All start command latches are cleared when Ready is lost

### 3. Timeout Error Monitoring
- Timeout monitoring starts when `Out_Command = TRUE` and `Running = FALSE`
- If `Running` feedback is not received within **30 seconds**, `Timeout_Error` is set to TRUE for **one scan**
- External logic should capture this pulse and create a persistent alarm
- When alarm is cleared externally, set `Ready = TRUE` again to allow restart
- Timer automatically resets when `Running = TRUE` or `Out_Command = FALSE`

### 4. Worktime Tracking
The FB tracks device running time in two independent counters:

#### Total Worktime
- Accumulates time whenever `Running = TRUE`
- **Cannot be reset** by operator
- Maintains complete lifetime operating hours
- Rolls over: Sec→Min→Hour→Day→Week→Month→Year

#### Partial Worktime
- Accumulates time whenever `Running = TRUE`
- **Can be reset** by setting `Device.Worktime.Reset = TRUE` (rising edge trigger)
- Useful for maintenance intervals or shift tracking
- Rolls over: Sec→Min→Hour→Day→Week→Month→Year

#### Timing Notes
- The FB assumes a **1ms cycle time** for accurate time tracking
- Adjust `WorkTime_Cycle_Counter` threshold if your PLC cycle time differs
- Current implementation: 1000 cycles = 1 second (1ms × 1000)

### 5. Inverter Speed Control
The `Inverter_Speed` output is controlled as follows:

| Condition | Output Value |
|-----------|--------------|
| `Ready = FALSE` | 0.0 |
| `Out_Command = FALSE` | 0.0 |
| Manual mode + Command active | `Device.Command.Inv_Speed_Man` |
| Automatic mode + Command active | `Device.Command.Inv_Speed_Auto` |

- Operator sets `Inv_Speed_Man` from HMI in manual mode
- External logic sets `Inv_Speed_Auto` in automatic mode
- Speed always returns to 0.0 when device is not commanded to run

## Usage Example

### PLC Code Example
```scl
// Declare instance
VAR
    Pump_001 : "FB_DeviceManager";
    Pump_001_Data : "UDT_Device";
    Pump_Ready : Bool;
    Pump_Running_Feedback : Bool;
    Pump_Command_Output : Bool;
    Pump_Speed_Output : Real;
END_VAR

// Call the FB
#Pump_001(
    Ready := #Pump_Ready,
    Remote := TRUE,
    Running := #Pump_Running_Feedback,
    Out_Command => #Pump_Command_Output,
    Inverter_Speed => #Pump_Speed_Output,
    Device := #Pump_001_Data
);

// Check for timeout error
IF #Pump_001.Timeout_Error THEN
    // Set alarm in alarm management system
    "Alarm_DB".Pump_001_Timeout := TRUE;
END_IF;

// Clear alarm on reset button
IF "HMI_Reset_Button" AND NOT #Pump_001.Timeout_Error THEN
    "Alarm_DB".Pump_001_Timeout := FALSE;
END_IF;

// Ready signal includes alarm check
#Pump_Ready := "Field_Ready_Signal" AND NOT "Alarm_DB".Pump_001_Timeout;
```

### HMI Integration

#### Manual Mode Operation
```
1. Select Manual Mode: Set Device.Command.Manual = TRUE
2. Set Speed: Write desired speed to Device.Command.Inv_Speed_Man
3. Start Device: Set Device.Command.CmdStart_Man = TRUE (momentary button)
4. Monitor Status: Read Device.Status.Running
5. Stop Device: Set Device.Command.Manual = FALSE or Ready = FALSE
```

#### Automatic Mode Operation
```
1. Select Auto Mode: Set Device.Command.Automatic = TRUE
2. External logic controls: Device.Command.CmdStart_Auto and Device.Command.Inv_Speed_Auto
3. Monitor Status: Read Device.Status.Running
```

#### Worktime Display
```
Display Total Worktime:
    Device.Worktime.Total.Year years,
    Device.Worktime.Total.Month months,
    Device.Worktime.Total.Week weeks,
    Device.Worktime.Total.Day days,
    Device.Worktime.Total.Hour hours,
    Device.Worktime.Total.Min minutes

Display Partial Worktime: (same structure)

Reset Partial: Momentary button sets Device.Worktime.Reset = TRUE
```

## Important Notes

1. **Ready Signal Priority**: Always ensure the Ready signal properly reflects all safety and alarm conditions

2. **Timeout Error Handling**: The `Timeout_Error` flag is only set for **one scan**. External logic MUST capture and latch this signal for alarm management

3. **Manual Mode Latch**: The FB automatically latches manual start commands. Do NOT implement additional latching in HMI or external logic

4. **Cycle Time Dependency**: Worktime tracking accuracy depends on consistent PLC scan time. Adjust the counter threshold if needed

5. **Mode Switching**: When switching modes, existing start commands in the previous mode are automatically cleared

6. **Speed Limits**: Implement speed limit checking (0-100% or 0-50Hz) in HMI or calling logic before writing to Inv_Speed_Man/Auto

## Version History
- **v0.1** (2025-10-30): Initial release with full functionality

## Author
Created for industrial pump and motor control applications.
