/**
 * Siemens HMI Unified - Visibility Script for Sluice Gate Status
 *
 * This script controls the visibility of an object based on the Opening/Closing status
 * of the sluice gate from the PLC structure.
 */

// ============================================================================
// RECOMMENDED VERSION - Production Ready with Error Handling
// ============================================================================

export function Graphic_view_3_Visible_Trigger(item) {
    try {
        // Use the correct tag paths from your SCL structure
        let tagSet = Tags([
            "HMI_Sluice_Gate.Status.Opening",
            "HMI_Sluice_Gate.Status.Closing"
        ]);

        let values = tagSet.Read();

        // Check if values exist and have good quality
        if (!values || values.length < 2) {
            return false; // Hide if tags cannot be read
        }

        // Convert to boolean explicitly (handles 0/1, true/false, etc.)
        let a = Boolean(values[0]);
        let b = Boolean(values[1]);

        // Object is visible if Opening OR Closing is active
        return a || b;

    } catch (error) {
        // In case of error, hide the object
        return false;
    }
}


// ============================================================================
// DEBUGGING VERSION - Use this to diagnose issues
// ============================================================================

export function Graphic_view_3_Visible_Trigger_Debug(item) {
    try {
        let tagSet = Tags([
            "HMI_Sluice_Gate.Status.Opening",
            "HMI_Sluice_Gate.Status.Closing"
        ]);

        let values = tagSet.Read();

        // Log values to diagnose (check in HMI diagnostics/trace)
        console.log("Opening value:", values[0], "Type:", typeof values[0]);
        console.log("Closing value:", values[1], "Type:", typeof values[1]);

        if (!values || values.length < 2) {
            console.log("ERROR: Cannot read tag values");
            return false;
        }

        let a = Boolean(values[0]);
        let b = Boolean(values[1]);

        console.log("Boolean a:", a, "Boolean b:", b, "Result:", (a || b));

        return a || b;

    } catch (error) {
        console.log("ERROR:", error);
        return false;
    }
}


// ============================================================================
// ALTERNATIVE VERSION 1 - Explicit Numeric Comparison
// ============================================================================

export function Graphic_view_3_Visible_Trigger_Numeric(item) {
    let tagSet = Tags([
        "HMI_Sluice_Gate.Status.Opening",
        "HMI_Sluice_Gate.Status.Closing"
    ]);

    let values = tagSet.Read();

    if (!values || values.length < 2) {
        return false;
    }

    // Explicitly check if values are 1 or true
    let opening = (values[0] === 1 || values[0] === true);
    let closing = (values[1] === 1 || values[1] === true);

    return opening || closing;
}


// ============================================================================
// ALTERNATIVE VERSION 2 - With Quality Check
// ============================================================================

export function Graphic_view_3_Visible_Trigger_WithQuality(item) {
    let tagSet = Tags([
        "HMI_Sluice_Gate.Status.Opening",
        "HMI_Sluice_Gate.Status.Closing"
    ]);

    let values = tagSet.Read();
    let qualities = tagSet.GetQualityCodes();

    // Check if both tags have good quality (quality code 0 = good)
    if (qualities[0] !== 0 || qualities[1] !== 0) {
        return false; // Hide if quality is bad
    }

    if (!values || values.length < 2) {
        return false;
    }

    return Boolean(values[0]) || Boolean(values[1]);
}


// ============================================================================
// ALTERNATIVE VERSION 3 - If using Device.Status instead of HMI_Sluice_Gate
// ============================================================================

export function Graphic_view_3_Visible_Trigger_Device(item) {
    try {
        // If your tags are actually under "Device" path
        let tagSet = Tags([
            "Device.Status.Opening",
            "Device.Status.Closing"
        ]);

        let values = tagSet.Read();

        if (!values || values.length < 2) {
            return false;
        }

        let a = Boolean(values[0]);
        let b = Boolean(values[1]);

        return a || b;

    } catch (error) {
        return false;
    }
}


// ============================================================================
// INSTRUCTIONS FOR USE:
// ============================================================================
/*
1. Copy the main function "Graphic_view_3_Visible_Trigger" into your HMI screen script

2. IMPORTANT: Verify the correct tag path in your HMI Tag table:
   - If tags are: HMI_Sluice_Gate.Status.Opening/Closing → use main version
   - If tags are: Device.Status.Opening/Closing → use Alternative Version 3

3. Bind this function to your object's Visibility property:
   - Select your object
   - Go to Properties → Events → Visible
   - Select this function

4. If it still shows the object in all scenarios:
   - Use the Debug version temporarily
   - Check Runtime Diagnostics in TIA Portal
   - Verify tag values are actually changing (0/1 or true/false)
   - Check tag quality is good (green in watch table)

5. Testing:
   - Simulate tags in HMI or PLC
   - Set Opening = 0, Closing = 0 → Object should be HIDDEN
   - Set Opening = 1, Closing = 0 → Object should be VISIBLE
   - Set Opening = 0, Closing = 1 → Object should be VISIBLE
   - Set Opening = 1, Closing = 1 → Object should be VISIBLE

6. Common Issues:
   - Tag path mismatch → copy exact path from tag table
   - Data type mismatch → use numeric comparison version
   - Tag not connected → check quality codes
   - Wrong binding → ensure function is bound to Visible property, not Value
*/
