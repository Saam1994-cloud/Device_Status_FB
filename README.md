# Siemens HMI Unified - Sluice Gate Visibility Script

This repository contains the corrected visibility script for controlling object visibility based on sluice gate status in Siemens HMI Unified.

## Problem Description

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
