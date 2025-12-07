const FIREBASE_URL = "https://smarthome-8348f-default-rtdb.firebaseio.com";
let lastTimestamp = 0;
let pendingUpdate = false;

document.addEventListener('DOMContentLoaded', () => {
    setInterval(() => { if (!pendingUpdate) updateAllData(); }, 1000);
    updateAllData();
});

async function updateAllData() {
    try {
        const response = await fetch(`${FIREBASE_URL}/devices.json`);
        const data = await response.json();
        if (data && data.timestamp > lastTimestamp) {
            lastTimestamp = data.timestamp;
            updateDeviceState('pk_light', data.pk_light);
            updateDeviceState('pn1_light', data.pn1_light);
            updateDeviceState('pn1_fan', data.pn1_fan);
            updateDeviceState('pn2_light', data.pn2_light);
            updateDeviceState('ac', data.ac);
        }
        updateConnectionStatus(true);
        updateLastUpdateTime();
    } catch (error) {
        updateConnectionStatus(false);
    }
}

function updateDeviceState(elementId, state) {
    const element = document.getElementById(elementId);
    if (element && state !== undefined) element.checked = state;
}

document.getElementById('pk_light').addEventListener('change', (e) => updateDeviceOnFirebase('pk_light', e.target.checked));
document.getElementById('pn1_light').addEventListener('change', (e) => updateDeviceOnFirebase('pn1_light', e.target.checked));
document.getElementById('pn1_fan').addEventListener('change', (e) => updateDeviceOnFirebase('pn1_fan', e.target.checked));
document.getElementById('pn2_light').addEventListener('change', (e) => updateDeviceOnFirebase('pn2_light', e.target.checked));
document.getElementById('ac').addEventListener('change', (e) => updateDeviceOnFirebase('ac', e.target.checked));

async function updateDeviceOnFirebase(key, state) {
    try {
        pendingUpdate = true;
        const response = await fetch(`${FIREBASE_URL}/devices.json`);
        const currentData = await response.json() || {};
        currentData[key] = state;
        currentData.timestamp = Date.now();
        await fetch(`${FIREBASE_URL}/devices.json`, { method: 'PUT', body: JSON.stringify(currentData) });
        lastTimestamp = currentData.timestamp;
        setTimeout(() => { pendingUpdate = false; }, 500);
    } catch (error) {
        pendingUpdate = false;
    }
}

function updateConnectionStatus(connected) {
    const dot = document.getElementById('statusDot');
    const text = document.getElementById('statusText');
    dot.className = connected ? 'status-dot connected' : 'status-dot error';
    text.textContent = connected ? 'Đã kết nối' : 'Mất kết nối';
}

function updateLastUpdateTime() {
    document.getElementById('lastUpdate').textContent = new Date().toLocaleTimeString('vi-VN');
}
