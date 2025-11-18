import { RetellWebClient } from "https://cdn.jsdelivr.net/npm/retell-client-js-sdk/+esm";

const retellWebClient = new RetellWebClient();
let callStartTime = null;
let timerInterval = null;

const startBtn = document.getElementById("startCallBtn");
const endBtn = document.getElementById("endCallBtn");
const statusText = document.getElementById("status");
const durationText = document.getElementById("duration");

// Format duration mm:ss
function formatDuration(seconds) {
  const mins = Math.floor(seconds / 60).toString().padStart(2, "0");
  const secs = (seconds % 60).toString().padStart(2, "0");
  return `${mins}:${secs}`;
}

// Start live duration timer
function startTimer() {
  callStartTime = Date.now();
  timerInterval = setInterval(() => {
    const elapsed = Math.floor((Date.now() - callStartTime) / 1000);
    durationText.textContent = formatDuration(elapsed);
  }, 1000);
}

// Stop duration timer
function stopTimer() {
  clearInterval(timerInterval);
  timerInterval = null;
}

// Start Call
startBtn.addEventListener("click", async () => {
  try {
    statusText.textContent = "Requesting new call...";
    const res = await fetch("http://127.0.0.1:8000/create-webcall", {
      method: "POST",
    });
    const data = await res.json();

    if (!data.call_id || !data.access_token) {
      throw new Error("Invalid response from backend");
    }
    console.log("🎯 Retell Call ID:", data);
    console.log("🎯 Retell Call ID:", data.call_id);
    statusText.textContent = "Connecting call...";
    await retellWebClient.startCall({
      callId: data.call_id,
      accessToken: data.access_token,
    });

    statusText.textContent = "✅ Call started!";
    startTimer();
    startBtn.disabled = true;
    endBtn.disabled = false;
  } catch (err) {
    console.error("Error:", err);
    statusText.textContent = "❌ " + err.message;
  }
});

// End Call
endBtn.addEventListener("click", async () => {
  try {
    await retellWebClient.stopCall();
    statusText.textContent = "📞 Call ended.";
    stopTimer();
    startBtn.disabled = false;
    endBtn.disabled = true;
  } catch (err) {
    console.error(err);
    statusText.textContent = "❌ Failed to end call: " + err.message;
  }
});
