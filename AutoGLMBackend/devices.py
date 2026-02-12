# Simple in-memory device registry
devices = {}

def register_device(device_id):
    if device_id not in devices:
        devices[device_id] = {"status": "online"}
    return devices[device_id]

def get_devices():
    return devices
