from flask import Flask, request, jsonify
from flask_cors import CORS
import os, json, uuid

app = Flask(__name__)
CORS(app)

DEVICES_FILE = "devices.json"
TASKS_FILE = "tasks.json"

# Load devices
if os.path.exists(DEVICES_FILE):
    with open(DEVICES_FILE, "r") as f:
        devices = json.load(f)
else:
    devices = {}

# Load tasks
if os.path.exists(TASKS_FILE):
    with open(TASKS_FILE, "r") as f:
        tasks = json.load(f)
else:
    tasks = {}

# ---------------- Device Registration ----------------
@app.route("/register_device", methods=["POST"])
def register_device():
    data = request.json
    device_id = data.get("device_id")
    device_name = data.get("device_name", "Unknown Device")

    if not device_id:
        return jsonify({"error": "device_id required"}), 400

    devices[device_id] = {"name": device_name, "status": "idle"}
    save_devices()
    return jsonify({"message": "Device registered successfully"})


# ---------------- Submit Task ----------------
@app.route("/submit_task", methods=["POST"])
def submit_task():
    data = request.json
    task_text = data.get("task")

    if not task_text:
        return jsonify({"error": "task required"}), 400

    # Simulate AutoGLM structured steps
    structured_steps = simulate_autoglm(task_text)

    task_id = str(uuid.uuid4())
    tasks[task_id] = {
        "text": task_text,
        "status": "pending",
        "device_id": None,
        "result": None,
        "steps": structured_steps
    }
    save_tasks()
    return jsonify({"task_id": task_id, "status": "pending"})


# ---------------- Assign Task ----------------
@app.route("/get_task/<device_id>", methods=["GET"])
def get_task(device_id):
    if device_id not in devices:
        return jsonify({"error": "device not registered"}), 400

    for task_id, task in tasks.items():
        if task["status"] == "pending":
            task["status"] = "assigned"
            task["device_id"] = device_id
            devices[device_id]["status"] = "busy"
            save_tasks()
            save_devices()
            return jsonify({"task_id": task_id, "steps": task["steps"]})

    return jsonify({"message": "No tasks available"})


# ---------------- Report Task Result ----------------
@app.route("/task_result/<task_id>", methods=["POST"])
def task_result(task_id):
    data = request.json
    status = data.get("status", "completed")
    result = data.get("result")
    device_id = data.get("device_id")

    if task_id not in tasks:
        return jsonify({"error": "Invalid task_id"}), 400

    tasks[task_id]["status"] = status
    tasks[task_id]["result"] = result

    if device_id in devices:
        devices[device_id]["status"] = "idle"

    save_tasks()
    save_devices()
    return jsonify({"message": "Task updated successfully"})


# ---------------- Simulate AutoGLM ----------------
def simulate_autoglm(task_text):
    """
    Demo: Convert natural language tasks into structured steps.
    """
    task_text = task_text.lower()

    if "chrome" in task_text and "ind vs nz" in task_text:
        return [
            {"action": "OPEN_APP", "package": "com.android.chrome"},
            {"action": "OPEN_URL", "url": "https://www.google.com/search?q=Ind+vs+NZ+score"}
        ]
    elif "youtube" in task_text and "pop song" in task_text:
        return [
            {"action": "OPEN_APP", "package": "com.google.android.youtube"},
            {"action": "OPEN_URL", "url": "https://www.youtube.com"}
        ]
    elif "calculator" in task_text and "123" in task_text:
        return [
            {"action": "OPEN_APP", "package": "com.android.calculator2"},
        ]
    elif "weather" in task_text and "delhi" in task_text:
        return [
            {"action": "OPEN_APP", "package": "com.android.chrome"},
            {"action": "OPEN_URL", "url": "https://www.google.com/search?q=Delhi+weather"}
        ]
    else:
        return [{"action": "UNKNOWN", "info": task_text}]


# ---------------- Helpers ----------------
def save_devices():
    with open(DEVICES_FILE, "w") as f:
        json.dump(devices, f, indent=2)

def save_tasks():
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f, indent=2)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
