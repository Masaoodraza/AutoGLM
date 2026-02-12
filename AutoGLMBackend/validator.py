def validate_steps(data):
    # Handle if data is a list instead of a dict
    if isinstance(data, list):
        steps = data
    elif isinstance(data, dict):
        if "error" in data:
            return False, data["error"]
        steps = data.get("steps")
    else:
        return False, "INVALID_FORMAT"

    if not steps:
        return False, "NO_STEPS"

    for step in steps:
        if not isinstance(step, dict):
            return False, "INVALID_STEP_FORMAT"
        if step.get("action") not in ["OPEN_APP", "OPEN_URL", "WAIT"]:
            return False, "INVALID_ACTION"

    return True, None