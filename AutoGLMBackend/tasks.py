tasks = {}  # task_id -> {device_id, task_text, status}

def add_task(task_id, task_text):
    tasks[task_id] = {
        "device_id": None,
        "task_text": task_text,
        "status": "pending"
    }
    return tasks[task_id]

def assign_task_to_device(task_id, device_id):
    if task_id in tasks:
        tasks[task_id]["device_id"] = device_id
        tasks[task_id]["status"] = "assigned"

def get_pending_tasks_for_device(device_id):
    return [
        {**tid_data, "task_id": tid}
        for tid, tid_data in tasks.items()
        if tid_data.get("status") == "READY"  # Only check status, not device_id
    ]

def update_task_status(task_id, status):
    if task_id in tasks:
        tasks[task_id]["status"] = status