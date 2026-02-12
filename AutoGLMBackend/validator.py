def validate_steps(data):
    # Case 1: Agar model ne direct list [] bhej di ho
    if isinstance(data, list):
        steps = data
    # Case 2: Agar model ne dictionary {} bheji ho
    elif isinstance(data, dict):
        if "error" in data:
            return False, data["error"]
        steps = data.get("steps")
    else:
        return False, "INVALID_FORMAT"

    # Steps missing check
    if not steps:
        return False, "NO_STEPS"

    # Har ek step ki deep validation
    for step in steps:
        if not isinstance(step, dict):
            return False, "INVALID_STEP_FORMAT"
        
        action = step.get("action")
        
        # --- FIXED: Added "TAP" to the allowed list ---
        allowed_actions = ["OPEN_APP", "OPEN_URL", "WAIT", "SCREENSHOT", "TAKE_SCREENSHOT", "TYPE", "SEARCH", "TAP"]
        
        if action not in allowed_actions:
             return False, f"INVALID_ACTION: {action}"
        
        # 2. OPEN_APP Validation
        if action == "OPEN_APP":
            if not step.get("package") or not isinstance(step.get("package"), str):
                return False, "MISSING_OR_INVALID_PACKAGE_FOR_OPEN_APP"
            
        # 3. OPEN_URL Validation
        if action == "OPEN_URL":
            if not step.get("url") or not isinstance(step.get("url"), str):
                return False, "MISSING_OR_INVALID_URL_FOR_OPEN_URL"
            
        # 4. WAIT Validation
        if action == "WAIT":
            seconds = step.get("seconds")
            if seconds is None or not isinstance(seconds, (int, float)):
                return False, "MISSING_OR_INVALID_SECONDS_FOR_WAIT"

        # 5. TAP Validation (New)
        if action == "TAP":
            # TAP ke liye ya toh text hona chahiye ya phir x aur y coordinates
            has_text = "text" in step and step.get("text")
            has_coords = "x" in step and "y" in step
            if not (has_text or has_coords):
                return False, "TAP_REQUIRES_TEXT_OR_COORDINATES"

    return True, None