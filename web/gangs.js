var gg = null, gt = null, mp, ly;
var vp = {};
var all = false;

function kp(l, v, s) {
  return '<div class="card kpi" style="padding:16px"><div class="l">' + esc(l) + '</div><div class="v">' + v + '</div>' + (s ? '<div class="s">' + esc(s) + '</div>' : '') + '</div>';
}

function gchart(s) {
  var w = 600, h = 300, l = 34, b = 40, tp = 30;
  if (!s.slots.length) return '<p class="muted">' + esc(t('none_today')) + '</p>';
  var mx = Math.max(s.slot_t, Math.max.apply(null, s.slots.map(function (x) { return Math.max(x.t, x.arr); }))) * 1.15;
  var bw = (w - l - 6) / s.slots.length;
  function y(v) { return tp + (h - tp - b) * (1 - v / mx); }
  var o = '<svg viewBox="0 0 ' + w + ' ' + h + '" role="img" aria-label="' + esc(t('gate_title')) + '" style="width:100%;height:auto">';
  o += '<line x1="' + l + '" y1="' + y(s.slot_t) + '" x2="' + w + '" y2="' + y(s.slot_t) + '" stroke="#9A3B1F" stroke-dasharray="6 5"/><text x="' + l + '" y="' + (y(s.slot_t) - 6) + '" font-size="12" fill="#9A3B1F">' + n(s.slot_t) + ' t</text>';
  o += '<line x1="' + l + '" y1="' + (h - b) + '" x2="' + w + '" y2="' + (h - b) + '" stroke="#DCE3DC"/>';
  var st = Math.max(1, Math.ceil(s.slots.length / 8));
  s.slots.forEach(function (x, i) {
    var xx = l + i * bw + bw * 0.1;
    o += '<rect x="' + xx + '" y="' + y(x.t) + '" width="' + bw * 0.8 + '" height="' + (h - b - y(x.t)) + '" fill="#CFE3D5"><title>' + esc(x.slot + ': ' + n(x.t, 1) + ' t, ' + x.loads) + '</title></rect>';
    if (x.arr) o += '<rect x="' + xx + '" y="' + y(x.arr) + '" width="' + bw * 0.8 + '" height="' + (h - b - y(x.arr)) + '" fill="#1F5E3B"/>';
    if (i % st === 0) o += '<text x="' + (xx + bw * 0.4) + '" y="' + (h - b + 18) + '" font-size="12" fill="#56635A" text-anchor="middle">' + esc(x.slot) + '</text>';
  });
  return o + '</svg>';
}

function mapit() {
  if (mp) return;
  mp = L.map('map').setView([16.17, 74.9], 11);
  base(mp);
  ly = L.layerGroup().addTo(mp);
}

function draw() {
  if (!gg) return;
  document.getElementById('kp').innerHTML = kp(t('g_work'), n(gg.working) + ' <span class="muted">' + esc(t('of_n', { n: gg.total })) + '</span>') + kp(t('g_t'), n(gg.t) + ' t') + kp(t('g_km'), n(gg.km) + ' km') + kp(t('g_km0'), '<span style="color:#56635A">' + n(gg.km_base) + ' km</span>');
  document.getElementById('sl').textContent = t('slot_lim', { t: n(gt.slot_t), m: gt.slot_min });
  document.getElementById('gc').innerHTML = gchart(gt);
  var q = (document.getElementById('gq').value || '').toLowerCase();
  var h = '';
  var k = 0;
  gg.sheets.forEach(function (g) {
    var fs = g.jobs.map(function (j) { return j.farm + ' ' + j.village; }).join(' ');
    if (q && (g.code + ' ' + g.leader + ' ' + fs).toLowerCase().indexOf(q) < 0) return;
    k += 1;
    if (!all && !q && k > 20) return;
    var u = [];
    g.jobs.forEach(function (j) { var k = j.fname + ' · ' + j.village; if (u.indexOf(k) < 0) u.push(k); });
    h += '<tr><td><b>' + esc(g.code) + '</b></td><td>' + esc(g.leader) + (g.phone ? '<br><span class="muted">' + esc(g.phone) + '</span>' : '') + '</td><td>' + esc(u.join(', ')) + '</td><td class="r">' + n(g.t, 1) + '</td><td class="r">' + n(g.km, 1) + '</td><td>' + esc(g.slots.join(', ')) + '</td></tr>';
  });
  if (!q && k > 20) h += '<tr><td colspan="6"><button class="b2" type="button" onclick="all=!all;draw()">' + esc(all ? t('show_less') : t('show_all', { n: k })) + '</button></td></tr>';
  document.getElementById('gtb').innerHTML = h || '<tr><td colspan="6" class="muted">' + esc(t('none_today')) + '</td></tr>';
  ly.clearLayers();
  var m = gg.mill;
  L.circleMarker([m.lat, m.lon], { radius: 10, color: '#fff', weight: 3, fillColor: '#9A3B1F', fillOpacity: 1 }).bindTooltip(esc(m.name)).addTo(ly);
  gg.sheets.forEach(function (g) {
    var pts = [[g.lat, g.lon]].concat(g.jobs.map(function (j) { return [j.lat, j.lon]; }));
    L.polyline(pts, { color: '#2B5C8A', weight: 2, dashArray: '6 5' }).addTo(ly);
    var at = g.pos ? [g.pos.lat, g.pos.lon] : [g.lat, g.lon];
    L.circleMarker(at, { radius: 7, color: '#fff', weight: 2, fillColor: '#2B5C8A', fillOpacity: 1 }).bindTooltip(esc(g.code + ' · ' + g.leader + (g.pos ? ' · ' + tm(g.pos.at) : ''))).addTo(ly);
    g.jobs.forEach(function (j) { L.circleMarker([j.lat, j.lon], { radius: 5, color: '#1F7A4C', fillOpacity: 0.9 }).addTo(ly); });
  });
}

async function load() {
  mapit();
  var s = document.getElementById('day');
  if (!s.options.length) {
    var p = await get('/plan');
    s.innerHTML = p.days.map(function (d) { return '<option value="' + d.d + '">' + esc(wk(d.d)) + '</option>'; }).join('');
    var dk = await get('/desk');
    document.getElementById('agv').innerHTML = dk.vils.map(function (v) { return '<option>' + esc(v) + '</option>'; }).join('');
    var fs = await get('/farms');
    fs.features.forEach(function (f) {
      var p0 = f.properties;
      var c = f.geometry.type === 'Polygon' ? f.geometry.coordinates[0][0] : f.geometry.coordinates[0][0][0];
      if (!vp[p0.village]) vp[p0.village] = [c[1], c[0]];
    });
  }
  var d = s.value;
  var r = await Promise.all([get('/gangs?d=' + d), get('/gate?d=' + d)]);
  gg = r[0];
  gt = r[1];
  draw();
}

function on(m) {
  if (['plan', 'gangs', 'desk', 'cfg'].indexOf(m.t) >= 0) load();
}

document.getElementById('day').onchange = load;
document.getElementById('gq').oninput = draw;
document.getElementById('agf').onsubmit = async function (e) {
  e.preventDefault();
  var v = this.village.value;
  var c = vp[v] || [gg.mill.lat, gg.mill.lon];
  try {
    await send('/gangs', { code: this.code.value, leader: this.leader.value, phone: this.phone.value, cap: Number(this.cap.value), village: v, lat: c[0], lon: c[1] });
    document.getElementById('amsg').textContent = t('saved');
    this.reset();
    await load();
  } catch (x) { document.getElementById('amsg').textContent = x.message; }
};
