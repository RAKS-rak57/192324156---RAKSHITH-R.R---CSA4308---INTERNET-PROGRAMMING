const $ = s => document.querySelector(s);
const status = () => $('#net').textContent = 'Browser network status: ' + (navigator.onLine ? 'online' : 'offline');
addEventListener('online', status);
addEventListener('offline', status);
status();

fetch('data.json').then(r => r.json()).then(items => {
  $('#list').replaceChildren(...items.map(t => Object.assign(document.createElement('li'), { textContent: t })));
}).catch(() => $('#list').textContent = 'No notices saved yet.');

if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('sw.js');
  navigator.serviceWorker.ready.then(() => $('#sw').textContent = 'Service worker: active');
}

$('#notify').onclick = async () => {
  if (await Notification.requestPermission() !== 'granted') {
    $('#msg').textContent = 'Notification permission not granted.';
    return;
  }
  const reg = await navigator.serviceWorker.ready;
  await reg.showNotification('Campus Notes', { body: 'New notice posted', icon: 'icons/icon-192.png' });
  $('#msg').textContent = 'Notification sent.';
};
