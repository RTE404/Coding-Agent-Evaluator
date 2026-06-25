const API_BASE = 'http://localhost:8000';

const leaderboardContent = document.getElementById('leaderboard-content');
const chartsGrid = document.getElementById('charts-grid');
const runBtn = document.getElementById('run-btn');
const terminalModal = document.getElementById('terminal-modal');
const closeTerminalBtn = document.getElementById('close-terminal');
const terminalOutput = document.getElementById('terminal-output');

// Tab Switching Logic
const tabs = document.querySelectorAll('.tab');
tabs.forEach(tab => {
  tab.addEventListener('click', () => {
    // Remove active class from all tabs
    tabs.forEach(t => t.classList.remove('active'));
    // Add active class to clicked tab
    tab.classList.add('active');
    
    // Hide all sections
    document.getElementById('leaderboard-tab').style.display = 'none';
    document.getElementById('charts-tab').style.display = 'none';
    
    // Show target section
    const targetId = tab.getAttribute('data-target');
    document.getElementById(targetId).style.display = 'block';
  });
});

// Load initial data
async function loadDashboardData() {
  try {
    const res = await fetch(`${API_BASE}/api/data`);
    const data = await res.json();
    
    // Render Leaderboard
    if (data.leaderboard) {
      const html = marked.parse(data.leaderboard);
      leaderboardContent.innerHTML = html;
    } else {
      leaderboardContent.innerHTML = '<p>No leaderboard found. Run an evaluation!</p>';
    }

    // Render Charts
    if (data.charts && data.charts.length > 0) {
      chartsGrid.innerHTML = '';
      data.charts.forEach(chartUrl => {
        const filename = chartUrl.split('/').pop();
        const title = filename.replace('.png', '').replace(/_/g, ' ');

        const card = document.createElement('div');
        card.className = 'resource-card';
        card.innerHTML = `
          <div class="resource-card-preview">
            <img src="${API_BASE}${chartUrl}" alt="${title}">
          </div>
          <div class="resource-card-title">${title}</div>
          <div class="resource-card-category">Analytics Chart</div>
        `;
        chartsGrid.appendChild(card);
      });
    } else {
      chartsGrid.innerHTML = '<p>No charts found.</p>';
    }

  } catch (error) {
    console.error("Failed to load data:", error);
    leaderboardContent.innerHTML = '<p style="color:var(--color-vermillion);">Failed to connect to backend.</p>';
  }
}

// Run Evaluation via SSE
runBtn.addEventListener('click', () => {
  terminalModal.classList.remove('hidden');
  terminalOutput.innerHTML = 'Starting evaluation...\n';
  
  // Disable button
  runBtn.disabled = true;
  runBtn.textContent = "Running...";
  runBtn.style.opacity = 0.5;

  const eventSource = new EventSource(`${API_BASE}/api/stream-run`);

  eventSource.onmessage = (event) => {
    if (event.data === '[PROCESS_COMPLETE]') {
      eventSource.close();
      terminalOutput.innerHTML += '\n\n[SUCCESS] Evaluation Complete! Refreshing dashboard...\n';
      
      // Re-enable button and reload data
      runBtn.disabled = false;
      runBtn.innerHTML = '⚡ Run Evaluation';
      runBtn.style.opacity = 1;
      
      loadDashboardData();
    } else {
      terminalOutput.innerHTML += event.data + '\n';
      // Auto-scroll to bottom
      terminalOutput.scrollTop = terminalOutput.scrollHeight;
    }
  };

  eventSource.onerror = (err) => {
    console.error("EventSource failed:", err);
    eventSource.close();
    terminalOutput.innerHTML += '\n[ERROR] Connection lost or process failed.\n';
    runBtn.disabled = false;
    runBtn.innerHTML = '⚡ Run Evaluation';
    runBtn.style.opacity = 1;
  };
});

// Close Terminal
closeTerminalBtn.addEventListener('click', () => {
  terminalModal.classList.add('hidden');
});

// Initialize
loadDashboardData();
