const logsContainer = document.getElementById('logsContainer');
let lastLogsContent = [];

async function fetchLogs() {
    if (!logsContainer) return;
    try {
        const response = await fetch('/logs');
        const data = await response.json();
        const logs = data.logs.filter(line => line.trim() !== '');

        // Check if logs changed by length
        if (logs.length !== lastLogsContent.length) {
            logsContainer.innerHTML = ''; // Re-render
            
            logs.forEach((line, index) => {
                const logDiv = document.createElement('div');
                logDiv.className = 'log-entry';
                
                // Highlight new items (if previous logs existed and this is a new log index)
                if (lastLogsContent.length > 0 && index >= lastLogsContent.length) {
                    logDiv.classList.add('new');
                    setTimeout(() => logDiv.classList.remove('new'), 2000);
                }
                
                let text = line.trim();
                const match = text.match(/at\s+(-?\d+\.\d+),(-?\d+\.\d+)/);
                if (match) {
                    const lat = match[1];
                    const lon = match[2];
                    const mapUrl = `https://www.google.com/maps?q=${lat},${lon}`;
                    const geotagLink = `<a href="${mapUrl}" target="_blank" style="color: #4CAF50; text-decoration: none;" title="View on Map">📍 ${lat}, ${lon}</a>`;
                    logDiv.innerHTML = text.replace(match[0], `at ${geotagLink}`);
                } else {
                    logDiv.textContent = text;
                }
                logsContainer.appendChild(logDiv);
            });
            
            if (logs.length > 0) {
                // Auto scroll to bottom
                logsContainer.scrollTop = logsContainer.scrollHeight;
            } else {
                logsContainer.innerHTML = '<div class="log-entry" style="text-align:center; color: #8b949e; border-left: none; background: transparent;">Awaiting detections...</div>';
            }
            lastLogsContent = logs;
        }
    } catch (e) {
        console.error("Failed to fetch logs:", e);
    }
}

// Initial fetch
fetchLogs();

// Poll every 1 second for snappy updates
setInterval(fetchLogs, 1000);

const startBtn = document.getElementById('startBtn');
const stopBtn = document.getElementById('stopBtn');
const clearBtn = document.getElementById('clearBtn');
const statusIndicator = document.getElementById('statusIndicator');
const statusDot = document.getElementById('statusDot');
const statusText = document.getElementById('statusText');

function updateStatusUI(isRunning) {
    if (isRunning) {
        if (startBtn) startBtn.disabled = true;
        if (stopBtn) stopBtn.disabled = false;
        statusIndicator.classList.remove('stopped');
        statusDot.classList.remove('stopped');
        statusText.textContent = "Live Monitoring";
    } else {
        if (startBtn) startBtn.disabled = false;
        if (stopBtn) stopBtn.disabled = true;
        statusIndicator.classList.add('stopped');
        statusDot.classList.add('stopped');
        statusText.textContent = "Tracker Stopped";
    }
}

async function checkStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        updateStatusUI(data.running);
    } catch (e) {}
}

if (startBtn) {
    startBtn.addEventListener('click', async () => {
        startBtn.disabled = true;
        try {
            await fetch('/api/start', { method: 'POST' });
            checkStatus();
        } catch (e) {
            startBtn.disabled = false;
        }
    });
}

if (stopBtn) {
    stopBtn.addEventListener('click', async () => {
        stopBtn.disabled = true;
        try {
            await fetch('/api/stop', { method: 'POST' });
            checkStatus();
        } catch (e) {
            stopBtn.disabled = false;
        }
    });
}

if (clearBtn) {
    clearBtn.addEventListener('click', async () => {
        try {
            await fetch('/api/clear_logs', { method: 'POST' });
        } catch (e) {
            console.error("Failed to clear logs", e);
        }
    });
}

// Poll status every 2 seconds
setInterval(checkStatus, 2000);
checkStatus();
