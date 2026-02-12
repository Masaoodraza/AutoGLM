import os
import uuid
import json
import re
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Local module imports
from devices import register_device, get_devices
from tasks import add_task, get_pending_tasks_for_device, assign_task_to_device, update_task_status, tasks
from auto_glm import interpret_task
from validator import validate_steps

load_dotenv()

app = Flask(__name__)
CORS(app)

# Device registration
@app.route("/register", methods=["POST"])
def register():
    print("Endpoint register HIT")
    data = request.json
    device_id = data.get("device_id")
    if not device_id:
        return jsonify({"error": "device_id missing"}), 400
    register_device(device_id)
    return jsonify({"message": "Device registered", "device_id": device_id})

# Get all tasks
@app.route("/tasks", methods=["GET"])
def list_tasks():
    return jsonify(tasks)

# Submit and interpret a task
@app.route("/tasks", methods=["POST"])
def create_task():
    task_text = request.json.get("task_text")
    if not task_text:
        return jsonify({"error": "task_text missing"}), 400
        
    task_id = str(uuid.uuid4())

    try:
        glm_response = interpret_task(task_text)
        
        print("\n")
        content = glm_response["choices"][0]["message"]["content"]
        
        # Strip markdown code blocks if present
        cleaned = re.sub(r"```json|```", "", content).strip()
        parsed = json.loads(cleaned)
        print("Response received from autoglm parsed:", parsed)

        # Validation check
        valid, error = validate_steps(parsed)
        if not valid:
            return jsonify({"error": error}), 400

        # --- FIX FOR LIST VS DICT ERROR ---
        # Agar parsed khud ek list hai, to wahi steps hain. 
        # Agar dictionary hai, to usme se "steps" key nikaalo.
        # --- main.py update inside create_task ---
        if isinstance(parsed, list):
            final_steps = parsed
        else:
            final_steps = parsed.get("steps", [])

        tasks[task_id] = {
            "device_id": None,
            "task_text": task_text,
            "steps": final_steps,  # Ensure this is a clean list
            "status": "READY"
        }
        print(f"Task Created with {len(final_steps)} steps.") # Debugging ke liye

        return jsonify({"task_id": task_id})

    except Exception as e:
        print(f"Error in create_task: {e}")
        return jsonify({"error": str(e)}), 500

# Device polls for pending tasks
@app.route("/tasks/poll", methods=["POST"])
def poll_tasks():
    data = request.json
    device_id = data.get("device_id")
    if not device_id:
        return jsonify({"error": "device_id missing"}), 400
        
    pending_tasks = get_pending_tasks_for_device(device_id)
    
    # Assign first pending task
    if pending_tasks:
        task = pending_tasks[0]
        assign_task_to_device(task["task_id"], device_id)
        return jsonify(task)
        
    return jsonify({"message": "No pending tasks"})

# Update task status
@app.route("/tasks/status", methods=["POST"])
def task_status():
    data = request.json
    task_id = data.get("task_id")
    status = data.get("status")
    if not task_id or not status:
        return jsonify({"error": "task_id or status missing"}), 400
        
    update_task_status(task_id, status)
    return jsonify({"message": "Task status updated"})

# Get devices list
@app.route("/devices", methods=["GET"])
def devices_list():
    return jsonify(get_devices())

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)