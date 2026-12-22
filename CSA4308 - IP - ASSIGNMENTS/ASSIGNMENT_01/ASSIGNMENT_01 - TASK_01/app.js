const $ = s => document.querySelector(s);

const canvas = $('#chart');
if (canvas) {
  const g = canvas.getContext('2d');
  [['Jan', 40], ['Feb', 65], ['Mar', 90], ['Apr', 70]].forEach(([m, v], i) => {
    g.fillStyle = '#2e7d32';
    g.fillRect(20 + i * 85, 135 - v, 50, v);
    g.fillStyle = '#000';
    g.fillText(m, 35 + i * 85, 150);
    g.fillText(v, 37 + i * 85, 128 - v);
  });
}

const shelf = $('#shelf');
if (shelf) {
  document.querySelectorAll('[draggable]').forEach(li => {
    li.id = 'book1';
    li.ondragstart = e => e.dataTransfer.setData('text', li.id);
  });
  shelf.ondragover = e => e.preventDefault();
  shelf.ondrop = e => {
    e.preventDefault();
    shelf.textContent = 'On shelf: ' + $('#' + e.dataTransfer.getData('text')).textContent;
  };
  $('#locate').onclick = () => navigator.geolocation.getCurrentPosition(
    p => $('#where').textContent = `Lat ${p.coords.latitude.toFixed(2)}, Lon ${p.coords.longitude.toFixed(2)}`,
    () => $('#where').textContent = 'Location not available');
}

const form = $('#join');
if (form) {
  const show = () => {
    const n = localStorage.getItem('member');
    if (n) $('#msg').textContent = 'Welcome, ' + n + '. Membership saved in this browser.';
  };
  form.onsubmit = e => {
    e.preventDefault();
    localStorage.setItem('member', form.elements.name.value);
    show();
  };
  show();
}
