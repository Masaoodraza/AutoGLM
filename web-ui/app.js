const API_BASE = "http://localhost:5000";

async function fetchDevices() {
    const res = await fetch(`${API_BASE}/devices`);
    const data = await res.json();

    const container = document.getElementById("devices");
    container.innerHTML = "";

    Object.keys(data).forEach(id => {
        container.innerHTML += `<div> ${id} - ${data[id].status}</div>`;
    });
}

async function fetchTasks() {
    const res = await fetch(`${API_BASE}/tasks`);
    const data = await res.json();

    const container = document.getElementById("tasks");
    container.innerHTML = "";

    

    Object.keys(data).forEach(id => {
        const t = data[id];
        container.innerHTML += `
            <div>
                <b>${t.task_text}</b><br/>
                Status: ${t.status}
            </div><hr/>
        `;
    });
}

async function submitTask() {
    const input = document.getElementById("taskInput");
    const taskText = input.value;

    if (!taskText) return alert("Task required");

    const res = await fetch(`${API_BASE}/tasks`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ task_text: taskText })
    });

    const data = await res.json();

    if (data.error) {
        alert("Error: " + data.error);
    } else {
        input.value = "";
        fetchTasks();
    }
}

// Auto refresh every 3 seconds
setInterval(() => {
    fetchDevices();
    fetchTasks();
}, 3000);

// Initial load
fetchDevices();
fetchTasks();

const SpeechRecognition =
  window.SpeechRecognition || window.webkitSpeechRecognition;

const recognition = new SpeechRecognition();

recognition.lang = "en-US";
recognition.interimResults = true; // REQUIRED to detect ongoing speech
recognition.continuous = true;

const input = document.getElementById("taskInput");

let silenceTimer = null;
let isRecording = false;

// Start recording
function handlerecording() {
  if (isRecording) return;

  isRecording = true;
  recognition.start();
  console.log(" Listening...");
}

// When speech is detected
recognition.onresult = (event) => {
  clearTimeout(silenceTimer);

  const transcript = Array.from(event.results)
    .map(result => result[0].transcript)
    .join("");

  input.value = transcript;

  // Start silence timer (2 seconds)
  silenceTimer = setTimeout(() => {
    console.log("Silence detected, stopping...");
    recognition.stop();
    isRecording = false;
  }, 2000);
};

// When recognition ends naturally
recognition.onend = () => {
  console.log("Recognition ended");
  clearTimeout(silenceTimer);
  isRecording = false;
};

recognition.onerror = (event) => {
  console.error("Speech error:", event.error);
  isRecording = false;
};