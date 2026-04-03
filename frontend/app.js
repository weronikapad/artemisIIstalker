

const API_URL = 'http://localhost:5000/api/artemis';
const REFRESH_INTERVAL_MS = 30000;

async function fetchAndUpdate() {
  try {
    const response = await fetch(API_URL);
    if (!response.ok) throw new Error(`Server returned ${response.status}`);
    const data = await response.json();
    updateUI(data);
  } catch (error) {
    console.warn('[app] Could not reach backend:', error.message);
    
  }
}

function updateUI(data) {
  // Nav MET clock
  setText('nav-met', data.mission_elapsed_time || '—');

  // Trajectory page stats
  setText('dist-earth', formatNumber(data.distance_from_earth_km));
  setText('dist-moon',  formatNumber(data.distance_to_moon_km));
  setText('velocity',   data.speed_km_per_s?.toFixed(2) || '—');
  setText('phase-label', data.phase || '—');
  setText('phase-card',  data.phase || '—');
  setText('data-source-label', data.data_source || '—');

  // Update trajectory arc progress based on distance
  
  if (data.distance_from_earth_km && data.distance_to_moon_km) {
    const total = data.distance_from_earth_km + data.distance_to_moon_km;
    const progress = Math.min(Math.max(data.distance_from_earth_km / total, 0.02), 0.97);
    window._progress = progress;
  }
}

function setText(id, value) {
  const el = document.getElementById(id);
  if (el) el.textContent = value;
}

function formatNumber(num) {
  if (num === null || num === undefined) return '—';
  return Math.round(num).toLocaleString();
}



const LAUNCH_TIME_UTC = new Date('2026-04-01T22:35:00Z');

function tickMET() {
  const now     = new Date();
  const elapsed = Math.max(0, Math.floor((now - LAUNCH_TIME_UTC) / 1000));
  const hours   = Math.floor(elapsed / 3600);
  const minutes = Math.floor((elapsed % 3600) / 60);
  const seconds = elapsed % 60;
  const met     = `MET +${hours}h ${String(minutes).padStart(2,'0')}m ${String(seconds).padStart(2,'0')}s`;
  setText('nav-met', met);
}



fetchAndUpdate();
setInterval(fetchAndUpdate, REFRESH_INTERVAL_MS);
setInterval(tickMET, 1000);