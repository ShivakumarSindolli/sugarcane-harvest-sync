var api = (window.API || '').replace(/\/$/, '');
var tr = {};
var lg = 'en';
var pg = document.body.dataset.pg;

function sv(k, v) {
  try { localStorage.setItem(k, v); } catch (e) {}
}

function gv(k) {
  try { return localStorage.getItem(k); } catch (e) { return null; }
}

function t(k, o) {
  var s = tr[k] || k;
  if (o) for (var x in o) s = s.split('{' + x + '}').join(o[x]);
  return s;
}

function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
    return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
  });
}

function n(x, d) {
  if (x == null || x === '') return '—';
  return Number(x).toLocaleString('en-IN', { maximumFractionDigits: d == null ? 0 : d });
}

function dd(s, y) {
  if (!s) return '—';
  if (!/^\d{4}-\d{2}-\d{2}$/.test(s)) return s;
  var d = new Date(s + 'T00:00:00');
  var o = { day: 'numeric', month: 'short' };
  if (y) o.year = 'numeric';
  return d.toLocaleDateString(lg === 'en' ? 'en-IN' : lg + '-IN', o);
}

function wk(s) {
  var d = new Date(s + 'T00:00:00');
  return d.toLocaleDateString(lg === 'en' ? 'en-IN' : lg + '-IN', { weekday: 'short', day: 'numeric', month: 'short' });
}

function tm(s) {
  if (!s) return '';
  var d = new Date(s);
  return d.toLocaleString(lg === 'en' ? 'en-IN' : lg + '-IN', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
}

function base(mp, ov) {
  var a = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: '© OpenStreetMap' });
  var b = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', { maxZoom: 19, attribution: 'Tiles © Esri, Maxar, Earthstar Geographics' });
  (gv('bm') === 'map' ? a : b).addTo(mp);
  var o = {};
  o[t('map_sat')] = b;
  o[t('map_road')] = a;
  L.control.layers(o, ov || null, { position: 'topright', collapsed: false }).addTo(mp);
  mp.on('baselayerchange', function (e) { sv('bm', e.layer === a ? 'map' : 'sat'); });
}

var sc = { 'Not ready': 'c-info', 'Approaching': 'c-wait', 'Ready': 'c-ok', 'Over-mature': 'c-old' };
var col = { 'Not ready': '#9FB6CF', 'Approaching': '#E0A82E', 'Ready': '#1F7A4C', 'Over-mature': '#5C2F1A' };

function chip(s) {
  return '<span class="chip ' + (sc[s] || 'c-grey') + '">' + esc(t(s)) + '</span>';
}

async function get(p) {
  var r = await fetch(api + '/api' + p);
  if (!r.ok) throw new Error((await r.json().catch(function () { return {}; })).detail || r.status);
  return r.json();
}

async function send(p, b, m) {
  var r = await fetch(api + '/api' + p, {
    method: m || 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(b || {})
  });
  var j = await r.json().catch(function () { return {}; });
  if (!r.ok) throw new Error(j.detail || r.status);
  return j;
}

function apply() {
  document.documentElement.lang = lg;
  document.querySelectorAll('[data-t]').forEach(function (e) { e.textContent = t(e.dataset.t); });
  document.querySelectorAll('[data-ph]').forEach(function (e) { e.placeholder = t(e.dataset.ph); });
  document.querySelectorAll('.lang button').forEach(function (b) { b.classList.toggle('on', b.dataset.l === lg); });
  if (window.draw) draw();
}

async function setl(l) {
  var r = await fetch('i18n/' + l + '.json');
  tr = await r.json();
  lg = l;
  sv('lg', l);
  apply();
}

function hdr() {
  var ps = [['index.html', 'p_desk'], ['plan.html', 'p_plan'], ['gangs.html', 'p_gangs'], ['comm.html', 'p_comm']];
  var h = '<div class="bar"><span class="logo"><svg width="30" height="30" viewBox="0 0 36 36" aria-hidden="true"><rect width="36" height="36" rx="9" fill="#1F5E3B"/><path d="M12 28c0-8 2-14 6-20M18 8c4 6 6 12 6 20M14 18h8M13 23h10" stroke="#F3F5F1" stroke-width="2" fill="none" stroke-linecap="round"/></svg><span>Cane Sync · <span id="mname"></span></span></span><nav aria-label="Pages">';
  ps.forEach(function (p) {
    var on = p[0].indexOf(pg) === 0;
    h += '<a class="tab' + (on ? ' on' : '') + '" href="' + p[0] + '"' + (on ? ' aria-current="page"' : '') + ' data-t="' + p[1] + '"></a>';
  });
  h += '</nav><span class="sp"></span><span class="live" id="live"><i></i><span data-t="live"></span></span>';
  h += '<div class="lang" role="group" aria-label="Language"><button type="button" data-l="en">EN</button><button type="button" data-l="kn">ಕ</button><button type="button" data-l="hi">हि</button></div>';
  h += '<button type="button" class="icon" id="gear" aria-label="Settings"><svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="3" stroke="#3D4A41" stroke-width="2" fill="none"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1" stroke="#3D4A41" stroke-width="2" stroke-linecap="round"/></svg></button></div>';
  var e = document.createElement('header');
  e.innerHTML = h;
  document.body.prepend(e);
  e.querySelectorAll('.lang button').forEach(function (b) { b.onclick = function () { setl(b.dataset.l); }; });
  document.getElementById('gear').onclick = opts;
}

var ks = [['horizon', 'int'], ['wait_cap', 'int'], ['long_wait', 'int'], ['on_time', 'int'], ['due_days', 'int'], ['propose_days', 'int'], ['frp', 'num'], ['ht', 'num'], ['brix_ok', 'num'], ['brix_mid', 'num'], ['old_age', 'int'], ['yield_ha', 'num'], ['rain_mm', 'num'], ['truck_kmh', 'num'], ['cut_tph', 'num'], ['tractor_t', 'num'], ['truck_t', 'num'], ['work_h', 'num'], ['load_h', 'num'], ['fleet_tr', 'int'], ['fleet_tk', 'int'], ['night_hour', 'int'], ['min_ndvi', 'int'], ['wb_tol', 'num'], ['ready_age', 'int'], ['near_age', 'int'], ['season_start', 'txt'], ['season_end', 'txt'], ['last_sq_range', 'txt'], ['last_sq_idle', 'txt'], ['last_sq_queue', 'txt'], ['last_sq_wait', 'txt'], ['last_sq_loss', 'txt']];
var mk = [['name', 'txt'], ['tcd', 'num'], ['fee', 'num'], ['lat', 'num'], ['lon', 'num'], ['gate_open', 'int'], ['slot_min', 'int'], ['load_t', 'num']];

async function opts() {
  var d = document.getElementById('dlg');
  if (!d) {
    d = document.createElement('dialog');
    d.id = 'dlg';
    document.body.appendChild(d);
  }
  var c = await get('/cfg');
  var h = '<form class="dlg" method="dialog"><h2>' + esc(t('settings')) + '</h2><b>' + esc(t('s_mill')) + '</b><div class="g2">';
  mk.forEach(function (k) { h += '<label class="f">' + esc(t('m_' + k[0])) + '<input name="m_' + k[0] + '" value="' + esc(c.mill[k[0]]) + '"></label>'; });
  h += '</div><b>' + esc(t('s_policy')) + '</b><div class="g2">';
  ks.forEach(function (k) { h += '<label class="f">' + esc(t('c_' + k[0])) + '<input name="c_' + k[0] + '" value="' + esc(c.cfg[k[0]]) + '"></label>'; });
  h += '</div><p class="msg" id="smsg"></p><div style="display:flex;gap:10px;justify-content:flex-end"><button class="b2" value="x" type="submit">' + esc(t('close')) + '</button><button class="b" type="button" id="ssave">' + esc(t('save')) + '</button></div></form>';
  d.innerHTML = h;
  d.showModal();
  document.getElementById('ssave').onclick = async function () {
    var f = d.querySelector('form');
    var m = {}, g = {};
    function cv(v, ty) { return ty === 'txt' ? v : Number(v); }
    mk.forEach(function (k) { var v = f['m_' + k[0]].value; if (String(c.mill[k[0]]) !== v) m[k[0]] = cv(v, k[1]); });
    ks.forEach(function (k) { var v = f['c_' + k[0]].value; if (String(c.cfg[k[0]]) !== v) g[k[0]] = cv(v, k[1]); });
    try {
      if (Object.keys(g).length) await send('/cfg', g, 'PUT');
      if (Object.keys(m).length) await send('/mill', m, 'PUT');
      document.getElementById('smsg').textContent = t('saved');
    } catch (e) {
      document.getElementById('smsg').textContent = e.message;
    }
  };
}

var pq = null;
var pcb = null;

async function pdlg(id, d, cb) {
  var g = document.getElementById('pdlg');
  if (!g) {
    g = document.createElement('dialog');
    g.id = 'pdlg';
    document.body.appendChild(g);
  }
  pcb = cb || null;
  pq = await get('/props/' + id + '/calc' + (d ? '?d=' + d : ''));
  prd();
  if (!g.open) g.showModal();
}

async function pre(tr, tk, d) {
  pq = await get('/props/' + pq.farm + '/calc?d=' + (d || pq.d) + '&tr=' + tr + '&tk=' + tk);
  prd();
}

function stp(k, v, mx, lb) {
  var a = k === 'tr' ? 'pre(' + (v - 1) + ',' + pq.tk + ')' : 'pre(' + pq.tr + ',' + (v - 1) + ')';
  var b = k === 'tr' ? 'pre(' + (v + 1) + ',' + pq.tk + ')' : 'pre(' + pq.tr + ',' + (v + 1) + ')';
  return '<div style="display:flex;align-items:center;gap:8px"><button class="b2" type="button" aria-label="' + esc(t('less') + ': ' + lb) + '" style="width:44px;min-height:44px;padding:0"' + (v <= 0 ? ' disabled' : '') + ' onclick="' + a + '">−</button><span style="width:28px;text-align:center;font-size:20px;font-weight:700">' + v + '</span><button class="b2" type="button" aria-label="' + esc(t('more') + ': ' + lb) + '" style="width:44px;min-height:44px;padding:0"' + (v >= mx ? ' disabled' : '') + ' onclick="' + b + '">+</button></div>';
}

function prd() {
  var q = pq;
  var g = document.getElementById('pdlg');
  var td = new Date().toISOString().slice(0, 10);
  var fm = [];
  if (q.tr) fm.push(q.tr + ' × ' + q.rd + ' × ' + n(q.trc) + ' t');
  if (q.tk) fm.push(q.tk + ' × ' + q.rd + ' × ' + n(q.tkc) + ' t');
  var h = '<form class="dlg" method="dialog"><div style="display:flex;justify-content:space-between;gap:12px"><div class="col" style="gap:2px"><h2>' + esc(t('pd_title')) + '</h2><span class="muted">' + esc(q.name + ' · ' + q.village + ' · ' + t('km_n', { n: n(q.km, 1) })) + '</span></div></div>';
  h += '<div class="g2"><label class="f">' + esc(t('date')) + '<input type="date" id="pdd" min="' + td + '" value="' + esc(q.d) + '"></label><div class="col" style="gap:4px"><span style="font-size:13px;font-weight:600">' + esc(t('pd_rem')) + '</span><span style="font-size:18px;font-weight:700">' + n(q.rem) + ' t</span></div></div>';
  h += '<b>' + esc(t('pd_veh')) + '</b>';
  h += '<div class="card" style="padding:12px 14px;display:flex;justify-content:space-between;align-items:center;gap:12px"><div class="col" style="gap:0"><b>' + esc(t('tractors')) + '</b><span class="muted">' + esc(t('pd_free', { t: n(q.trc), n: q.free_tr })) + '</span></div>' + stp('tr', q.tr, q.free_tr, t('tractors')) + '</div>';
  h += '<div class="card" style="padding:12px 14px;display:flex;justify-content:space-between;align-items:center;gap:12px"><div class="col" style="gap:0"><b>' + esc(t('trucks')) + '</b><span class="muted">' + esc(t('pd_free', { t: n(q.tkc), n: q.free_tk })) + '</span></div>' + stp('tk', q.tk, q.free_tk, t('trucks')) + '</div>';
  h += '<div style="background:#F3F5F1;border-radius:12px;padding:14px 16px;display:flex;flex-direction:column;gap:8px">';
  [[t('pd_trip', { k: n(q.km, 1) }), t('h_n', { n: n(q.trip_h, 1) })], [t('pd_load'), t('h_n', { n: n(q.load_h, 1) })], [t('pd_gang'), n(q.fd) + ' t'], [t('pd_rounds'), q.rd], [t('pd_cap') + (fm.length ? ' (' + fm.join(' + ') + ')' : ''), n(q.cap) + ' t']].forEach(function (r) {
    h += '<div style="display:flex;justify-content:space-between;gap:12px"><span class="muted" style="font-size:14px">' + esc(r[0]) + '</span><b>' + esc(r[1]) + '</b></div>';
  });
  h += '<div style="border-top:1px solid #DCE3DC;padding-top:10px;display:flex;justify-content:space-between;align-items:baseline;gap:12px"><b>' + esc(t('pd_exp')) + '</b><span style="display:flex;flex-direction:column;align-items:flex-end"><span style="font-size:26px;font-weight:700;color:#1F5E3B">' + n(q.t, 1) + ' t</span><span class="muted">' + esc(q.t < q.cap - 0.05 ? t(q.t >= q.rem - 0.05 ? 'pd_by_rem' : 'pd_by_gang') : '') + '</span></span></div></div>';
  h += '<p class="muted" style="margin:0">' + esc(t('pd_hint')) + '</p><p class="msg" id="pdm"></p>';
  h += '<div style="display:flex;gap:10px"><button class="b" type="button" id="pds" style="flex:1"' + (q.t < 0.5 ? ' disabled' : '') + '>' + esc(t('send_prop')) + '</button><button class="b2" type="submit" value="x">' + esc(t('cancel')) + '</button></div></form>';
  g.innerHTML = h;
  document.getElementById('pdd').onchange = function (e) { pre(q.tr, q.tk, e.target.value); };
  document.getElementById('pds').onclick = async function () {
    var m = document.getElementById('pdm');
    try {
      var r = await send('/props/' + q.farm, { d: q.d, tr: q.tr, tk: q.tk });
      m.textContent = t('proposed', { d: dd(r.d) });
      setTimeout(function () { g.close(); }, 700);
      if (pcb) pcb(r);
    } catch (x) { m.textContent = x.message; }
  };
}

var wsk;

function live() {
  var u = (api || location.origin).replace(/^http/, 'ws') + '/ws';
  wsk = new WebSocket(u);
  var e = document.getElementById('live');
  wsk.onopen = function () { e.classList.add('ok'); };
  wsk.onclose = function () { e.classList.remove('ok'); setTimeout(live, 3000); };
  wsk.onmessage = function (m) {
    var x = JSON.parse(m.data);
    if (window.on) on(x);
  };
}

async function boot() {
  hdr();
  await setl(gv('lg') || 'en');
  get('/cfg').then(function (c) { document.getElementById('mname').textContent = c.mill.name; });
  live();
  if (window.load) await load();
}

document.addEventListener('DOMContentLoaded', boot);
