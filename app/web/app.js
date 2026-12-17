var u = (window.API_BASE || '').replace(/\/$/, '');
var cs = { 'Not ready': '#c5d3e6', 'Approaching': '#f0c04a', 'Ready': '#1f7a4c', 'Over-mature': '#5c2f1a' };
var mp, pl, fl, lc, sel;
var fs = [];
var imp = false;
var gld = false;
var sh = [];
var py_l = { scheduled: 'Scheduled', cut: 'Cut', weighed: 'Weighed, unpaid', paid: 'Paid' };

function slg(s) {
  return s.toLowerCase().replace(' ', '-');
}

function fmt(d) {
  return new Date(d + 'T00:00').toLocaleDateString('en-IN', { day: 'numeric', month: 'short' });
}

function kpi(l, v, c) {
  return '<div class="kpi"><div class="label">' + l + '</div><div class="val">' + v + '</div>' + (c ? '<div class="cmp">' + c + '</div>' : '') + '</div>';
}

async function req(p, o) {
  var r = await fetch(u + p, o);
  if (!r.ok) {
    var e = await r.json();
    throw new Error(e.detail || r.statusText);
  }
  return r.json();
}

async function pst(p, b) {
  return req(p, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(b || {})
  });
}

function go_map() {
  mp = L.map('leaflet', { preferCanvas: true }).setView([16.17, 74.83], 13);
  var s1 = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '&copy; OpenStreetMap contributors'
  });
  var s2 = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
    maxZoom: 19,
    attribution: 'Tiles &copy; Esri, Maxar, Earthstar Geographics'
  }).addTo(mp);
  lc = L.control.layers({ 'Satellite': s2, 'Map': s1 }, {}, { collapsed: false }).addTo(mp);
  mp.createPane('fields').style.zIndex = 410;
  mp.createPane('plots').style.zIndex = 420;
}

async function get_f() {
  var gj = await req('/fields');
  fl = L.geoJSON(gj, {
    pane: 'fields',
    style: { color: '#f4f4f4', weight: 1, opacity: 0.8, fill: true, fillOpacity: 0 },
    onEachFeature: function(f, l) {
      l.on('click', function() {
        if (f.properties.plot_id) {
          sh_p(f.properties.plot_id);
        } else {
          sh_f(f.properties);
        }
      });
    }
  }).addTo(mp);
  lc.addOverlay(fl, 'Detected fields');
}

function sh_f(p) {
  sel = null;
  document.getElementById('detail').innerHTML =
    '<h2>Field ' + p.field_id + '<span class="pill unregistered">Not registered</span></h2>' +
    '<dl>' +
    '<dt>Area</dt><dd>' + p.area_ha + ' ha</dd>' +
    '<dt>Mean NDVI</dt><dd>' + p.ndvi_mean.toFixed(2) + '</dd>' +
    '<dt>Cane score</dt><dd>' + Math.round(p.cane_score * 100) + '%</dd>' +
    '</dl>';
}

async function get_p() {
  var gj = await req('/plots');
  var vis = !pl || mp.hasLayer(pl);
  if (pl) {
    lc.removeLayer(pl);
    pl.remove();
  }
  pl = L.geoJSON(gj, {
    pane: 'plots',
    style: function(f) {
      return {
        color: cs[f.properties.maturity],
        fillColor: cs[f.properties.maturity],
        weight: 2,
        fillOpacity: 0.75
      };
    },
    onEachFeature: function(f, l) {
      l.bindTooltip(f.properties.plot_id + ' · ' + f.properties.maturity);
      l.on('click', function() { sh_p(f.properties.plot_id); });
    }
  });
  if (vis) pl.addTo(mp);
  lc.addOverlay(pl, 'Registered cane farms');
}

async function sh_p(id) {
  var p = await req('/plots/' + id);
  sel = p;
  var pr = p.proposal;
  var snt = pr && pr.slot === p.suggested_slot;
  document.getElementById('detail').innerHTML =
    '<h2>' + p.plot_id + '<span class="pill ' + slg(p.maturity) + '">' + p.maturity + '</span></h2>' +
    '<dl>' +
    '<dt>Farmer</dt><dd>' + p.farmer_name + ' (' + p.farmer_id + '), ' + p.village + '</dd>' +
    '<dt>Area</dt><dd>' + p.area_ha + ' ha · ~' + p.expected_tonnes + ' t</dd>' +
    '<dt>Variety</dt><dd>' + p.variety + '</dd>' +
    '<dt>Crop age</dt><dd>' + p.crop_age_days + ' days (' + (p.crop_age_days / 30.4).toFixed(1) + ' months)</dd>' +
    '<dt>Ready window</dt><dd>' + fmt(p.ready_window[0]) + ' – ' + fmt(p.ready_window[1]) + '</dd>' +
    '<dt>Brix estimate</dt><dd>' + p.brix_estimate.toFixed(1) + ' °Bx · ' + Math.round(p.confidence * 100) + '%</dd>' +
    '<dt>Suggested slot</dt><dd>' + (p.suggested_slot ? fmt(p.suggested_slot) : 'Not in the next 15 days') + '</dd>' +
    (pr ? '<dt>Last proposal</dt><dd>' + fmt(pr.slot) + ' · ' + pr.status + '</dd>' : '') +
    '</dl>' +
    '<button class="primary" id="propose" ' + (!p.suggested_slot || snt ? 'disabled' : '') + '>' +
    (snt ? 'SMS sent' : 'Propose harvest slot by SMS') + '</button>' +
    '<p class="muted" id="propose-msg"></p>';
  document.getElementById('propose').onclick = send_p;
}

async function send_p() {
  var b = document.getElementById('propose');
  b.disabled = true;
  try {
    var r = await pst('/proposals/' + sel.plot_id);
    document.getElementById('propose-msg').textContent = 'SMS sent to ' + sel.farmer_name + ' for ' + fmt(r.slot) + '.';
    b.textContent = 'SMS sent';
    get_st();
  } catch (e) {
    document.getElementById('propose-msg').textContent = e.message;
    b.disabled = false;
  }
}

function drw_c(ds) {
  var w = 640, h = 240, pd = { l: 40, r: 10, t: 14, b: 28 };
  var mx = Math.max(120, ...ds.map(function(d) { return d.capacity_used_pct; }));
  function y(v) { return pd.t + (h - pd.t - pd.b) * (1 - v / mx); }
  var bw = (w - pd.l - pd.r) / ds.length;
  var svg = '<svg viewBox="0 0 ' + w + ' ' + h + '">';
  var arr = [0, 50, 100];
  for (var i = 0; i < arr.length; i++) {
    var v = arr[i];
    svg += '<text x="' + (pd.l - 6) + '" y="' + (y(v) + 4) + '" font-size="11" text-anchor="end" fill="#6b7770">' + v + '%</text>';
  }
  for (var i = 0; i < ds.length; i++) {
    var d = ds[i];
    var x = pd.l + i * bw + 3;
    var tp = y(d.capacity_used_pct);
    var c = d.capacity_tcd === 0 ? '#c0392b' : '#1f7a4c';
    svg += '<rect x="' + x + '" y="' + tp + '" width="' + (bw - 6) + '" height="' + (y(0) - tp) + '" rx="3" fill="' + c + '">' +
      '<title>' + d.date + ': ' + d.tonnes + ' t of ' + d.capacity_tcd + ' TCD (' + d.capacity_used_pct + '%)</title></rect>';
    if (d.capacity_tcd === 0) {
      svg += '<text x="' + (x + (bw - 6) / 2) + '" y="' + (y(0) - 6) + '" font-size="10" text-anchor="middle" fill="#c0392b">down</text>';
    }
    if (i % 2 === 0) {
      svg += '<text x="' + (x + (bw - 6) / 2) + '" y="' + (h - 8) + '" font-size="11" text-anchor="middle" fill="#6b7770">' + fmt(d.date) + '</text>';
    }
  }
  svg += '<line x1="' + pd.l + '" x2="' + (w - pd.r) + '" y1="' + y(100) + '" y2="' + y(100) + '" stroke="#333" stroke-dasharray="5 4"/>';
  svg += '<line x1="' + pd.l + '" x2="' + (w - pd.r) + '" y1="' + y(0) + '" y2="' + y(0) + '" stroke="#ccc"/></svg>';
  document.getElementById('chart').innerHTML = svg;
}

function drw_cal(ds) {
  var html = '';
  for (var i = 0; i < ds.length; i++) {
    var d = ds[i];
    var ids = d.plots.map(function(p) { return p.plot_id; }).join(', ') || '—';
    html += '<tr><td>' + fmt(d.date) + '</td><td>' + d.plots.length + '</td><td>' + d.tonnes + ' / ' + d.capacity_tcd + '</td>' +
      '<td>' + d.capacity_used_pct + '%</td><td class="ids">' + ids + '</td></tr>';
  }
  document.getElementById('cal-body').innerHTML = html;
}

async function get_sc() {
  var s = await req('/schedule');
  drw_c(s.days);
  drw_cal(s.days);
}

async function get_st() {
  var s = await req('/stats');
  var ks = ['accepted', 'rejected', 'waiting'];
  for (var i = 0; i < ks.length; i++) {
    document.getElementById('n-' + ks[i]).textContent = s[ks[i]];
  }
}

async function get_fm() {
  fs = await req('/farmers');
  drw_fm();
}

function drw_fm() {
  var q = document.getElementById('search').value.toLowerCase();
  var flg = document.getElementById('only-flags').checked;
  var rows = [];
  for (var i = 0; i < fs.length; i++) {
    var f = fs[i];
    var txt = (f.name + ' ' + f.village + ' ' + f.plot_id + ' ' + f.farmer_id).toLowerCase();
    if ((!q || txt.includes(q)) && (!flg || f.long_wait || f.payment_overdue)) {
      rows.push(f);
    }
  }
  var html = '';
  var lim = Math.min(rows.length, 300);
  for (var i = 0; i < lim; i++) {
    var f = rows[i];
    var dt = fmt(f.expected_date) + (f.slot ? '' : ' <span class="muted">(est.)</span>');
    var wt = (f.wait_days == null ? '—' : f.wait_days + ' d') + (f.long_wait ? ' ⚑' : '');
    var py = py_l[f.payment_status] || '—';
    if (f.days_since_cut != null && f.payment_status !== 'paid' && f.payment_status !== 'scheduled') {
      py += ', ' + f.days_since_cut + ' d';
    }
    if (f.unpaid_rs) {
      py += ' · ₹' + f.unpaid_rs.toLocaleString('en-IN');
    }
    if (f.payment_overdue) {
      py += ' (over 14 d)';
    }
    html += '<tr><td>' + f.farmer_id + '</td><td>' + f.name + '</td><td>' + f.village + '</td><td>' + f.plot_id + '</td>' +
      '<td><span class="pill ' + slg(f.maturity) + '">' + f.maturity + '</span></td>' +
      '<td>#' + f.queue_position + '</td><td>' + dt + '</td>' +
      '<td class="' + (f.long_wait ? 'flag' : '') + '">' + wt + '</td>' +
      '<td class="' + (f.payment_overdue ? 'flag' : '') + '">' + py + '</td></tr>';
  }
  document.getElementById('farmer-body').innerHTML = html;
}

async function get_fr() {
  var q = await req('/queue');
  var f = q.fairness;
  document.getElementById('fair').innerHTML =
    kpi('Longest wait', f.max_wait_days + ' d') +
    kpi('Average wait', f.avg_wait_days + ' d') +
    kpi('Gini of waiting', f.gini) +
    kpi('Over ' + f.cap_days + '-day cap', f.over_cap + ' plots');
}

async function rld() {
  await Promise.all([get_sc(), get_p(), get_fm(), get_fr()]);
  if (sel) sh_p(sel.plot_id);
  imp = false;
  gld = false;
}

document.getElementById('breakdown').onclick = async function() {
  if (!confirm('Mark the mill as down today and re-plan the next 15 days?')) return;
  var r = await pst('/breakdown');
  document.getElementById('breakdown-msg').textContent = 'Re-planned: ' + r.moved + ' plots moved, farmers alerted by SMS.';
  await rld();
};

document.getElementById('rain').onclick = async function() {
  var v = document.getElementById('rain-village').value;
  if (!confirm('Pause cutting today in ' + (v || 'all villages') + ' because of rain and re-plan?')) return;
  var r = await pst('/rain', { villages: v ? [v] : [], days: 1 });
  document.getElementById('breakdown-msg').textContent =
    'Rain: cutting paused in ' + (r.villages.length === 1 ? r.villages[0] : 'all villages') + '; ' + r.moved + ' plots moved, farmers alerted.';
  await rld();
};

async function get_vs() {
  var r = await req('/rain');
  var el = document.getElementById('rain-village');
  for (var i = 0; i < r.villages.length; i++) {
    el.innerHTML += '<option>' + r.villages[i] + '</option>';
  }
}

function sup_c(ds, el) {
  var w = 640, h = 260, pd = { l: 48, r: 10, t: 14, b: 28 };
  var cap = ds[0].capacity_t;
  var mx = Math.max(cap * 1.3, ...ds.map(function(d) { return d.supply_t; }));
  function y(v) { return pd.t + (h - pd.t - pd.b) * (1 - v / mx); }
  var bw = (w - pd.l - pd.r) / ds.length;
  var svg = '<svg viewBox="0 0 ' + w + ' ' + h + '">';
  var arr = [0, cap / 2, cap];
  for (var i = 0; i < arr.length; i++) {
    var v = arr[i];
    svg += '<text x="' + (pd.l - 6) + '" y="' + (y(v) + 4) + '" font-size="11" text-anchor="end" fill="#6b7770">' + (v / 1000) + 'k t</text>';
  }
  for (var i = 0; i < ds.length; i++) {
    var d = ds[i];
    var x = pd.l + i * bw + 3, bw1 = bw - 6;
    var un = Math.min(d.supply_t, cap), ov = Math.max(0, d.supply_t - cap);
    svg += '<rect x="' + x + '" y="' + y(un) + '" width="' + bw1 + '" height="' + (y(0) - y(un)) + '" rx="2" fill="#1f7a4c">' +
      '<title>' + d.date + ': ' + d.supply_t + ' t arrived, ' + d.crushed_t + ' t crushed, ' + d.queue_t + ' t queued overnight</title></rect>';
    if (ov) {
      svg += '<rect x="' + x + '" y="' + y(cap + ov) + '" width="' + bw1 + '" height="' + (y(cap) - y(cap + ov)) + '" fill="#c0392b"><title>' + ov + ' t above capacity</title></rect>';
    }
    if (d.supply_t < cap * 0.95) {
      svg += '<rect x="' + x + '" y="' + y(cap) + '" width="' + bw1 + '" height="' + (y(un) - y(cap)) + '" fill="none" stroke="#c0392b" stroke-dasharray="3 3"><title>' + (cap - d.supply_t) + ' t idle capacity</title></rect>';
    }
    if (i % 2 === 0) {
      svg += '<text x="' + (x + bw1 / 2) + '" y="' + (h - 8) + '" font-size="11" text-anchor="middle" fill="#6b7770">' + fmt(d.date) + '</text>';
    }
  }
  svg += '<line x1="' + pd.l + '" x2="' + (w - pd.r) + '" y1="' + y(cap) + '" y2="' + y(cap) + '" stroke="#333" stroke-dasharray="5 4"/>';
  svg += '<line x1="' + pd.l + '" x2="' + (w - pd.r) + '" y1="' + y(0) + '" y2="' + y(0) + '" stroke="#ccc"/></svg>';
  document.getElementById(el).innerHTML = svg;
}

async function get_imp() {
  if (imp) return;
  var r = await req('/impact');
  imp = true;
  var a = r.status_quo.kpis, b = r.optimized.kpis;
  function row(l, k, un, lb) {
    if (un === undefined) un = '';
    if (lb === undefined) lb = true;
    var bt = lb ? b[k] < a[k] : b[k] > a[k];
    var sm = b[k] === a[k];
    var tag = sm ? '' : (bt ? '▲ better' : '▼ worse');
    var cls = sm ? '' : (bt ? 'better' : 'worse');
    return kpi(l, b[k].toLocaleString('en-IN') + un, 'Status quo ' + a[k].toLocaleString('en-IN') + un + ' <span class="' + cls + '">' + tag + '</span>');
  }
  document.getElementById('impact-kpis').innerHTML = '<div class="kpis">' +
    row('Idle crushing capacity', 'idle_capacity_t', ' t') +
    row('Cane queued overnight (sum)', 'overnight_queue_t', ' t') +
    row('Days at full crushing (≥95 %)', 'full_crushing_days', '', false) +
    row('Avg days mature cane waits', 'avg_wait_days', ' d') +
    row('Longest wait', 'max_wait_days', ' d') +
    row('Immature cane cut', 'immature_cut_t', ' t') +
    row('Est. sugar lost', 'sugar_loss_t', ' t') +
    row('Daily supply min', 'supply_min_t', ' t', false) +
    '</div>';
  sup_c(r.status_quo.days, 'chart-sq');
  sup_c(r.optimized.days, 'chart-opt');
}

function gt_c(g) {
  var sls = g.slots, cap = g.slot_capacity_t;
  var w = 640, h = 220, pd = { l: 40, r: 10, t: 14, b: 28 };
  var mx = cap * 1.3;
  function y(v) { return pd.t + (h - pd.t - pd.b) * (1 - v / mx); }
  var bw = (w - pd.l - pd.r) / sls.length;
  var svg = '<svg viewBox="0 0 ' + w + ' ' + h + '">';
  svg += '<text x="' + (pd.l - 6) + '" y="' + (y(cap) + 4) + '" font-size="11" text-anchor="end" fill="#6b7770">' + Math.round(cap) + ' t</text>';
  for (var i = 0; i < sls.length; i++) {
    var s = sls[i];
    var x = pd.l + i * bw + 1;
    svg += '<rect x="' + x + '" y="' + y(s.tonnes) + '" width="' + Math.max(1, bw - 2) + '" height="' + (y(0) - y(s.tonnes)) + '" fill="#2f6f9f">' +
      '<title>' + s.slot + (s.next_day ? ' (next day)' : '') + ': ' + s.loads + ' loads, ' + s.tonnes + ' t</title></rect>';
    if (i % 6 === 0) {
      svg += '<text x="' + x + '" y="' + (h - 8) + '" font-size="11" fill="#6b7770">' + s.slot + '</text>';
    }
  }
  svg += '<line x1="' + pd.l + '" x2="' + (w - pd.r) + '" y1="' + y(cap) + '" y2="' + y(cap) + '" stroke="#333" stroke-dasharray="5 4"/></svg>';
  document.getElementById('chart-gate').innerHTML = svg;
}

function drw_sh() {
  var q = document.getElementById('gang-search').value.toLowerCase();
  var list = [];
  for (var i = 0; i < sh.length; i++) {
    var s = sh[i];
    var jbs = s.jobs.map(function(j) { return j.plot_id; }).join(' ');
    var txt = (s.id + ' ' + s.leader + ' ' + s.home_village + ' ' + jbs).toLowerCase();
    if (!q || txt.includes(q)) list.push(s);
  }
  var html = '';
  var lim = Math.min(list.length, 60);
  for (var i = 0; i < lim; i++) {
    var s = list[i];
    html += '<div class="sms"><b>' + s.id + '</b> · ' + s.leader + ' · ' + s.phone + ' · home ' + s.home_village + ' · cap ' + s.capacity_t + ' t/day' +
      '<div>' + s.sms.en + '</div><div class="kn">' + s.sms.kn + '</div></div>';
  }
  document.getElementById('gang-sheets').innerHTML = html || '<p class="muted">No gangs working this day.</p>';
}

async function get_gn() {
  var d = document.getElementById('gang-date').value;
  var r = await Promise.all([req('/gangs?date=' + d), req('/gate-slots?date=' + d)]);
  var g = r[0], gt = r[1];
  gld = true;
  sh = g.sheets;
  document.getElementById('gang-kpis').innerHTML =
    kpi('Gangs working', g.gangs_working + ' / ' + g.gangs_total) +
    kpi('Cane to cut', g.tonnes.toLocaleString('en-IN') + ' t') +
    kpi('Gang travel (nearest gang)', g.km_total + ' km', g.km_unplanned_baseline + ' km baseline') +
    kpi('Tractor loads / trucks', gt.loads.length + ' / ' + gt.trucks_used) +
    kpi('Max tractors per 30-min gate slot', gt.with_slots.max_loads_per_slot,
      'No slots: ' + gt.without_slots.peak_tractors_waiting + ' queue, up to ' + gt.without_slots.max_wait_hours + ' h');
  gt_c(gt);
  drw_sh();
}

async function get_gd() {
  var s = await req('/schedule');
  var html = '';
  for (var i = 0; i < s.days.length; i++) {
    var d = s.days[i];
    html += '<option value="' + d.date + '">' + fmt(d.date) + '</option>';
  }
  document.getElementById('gang-date').innerHTML = html;
}

document.getElementById('gang-date').onchange = get_gn;
document.getElementById('gang-search').oninput = drw_sh;
document.getElementById('only-flags').onchange = drw_fm;
document.getElementById('search').oninput = drw_fm;

document.querySelectorAll('button.tab').forEach(function(btn) {
  btn.onclick = function() {
    document.querySelectorAll('.tab, .page').forEach(function(el) { el.classList.remove('active'); });
    btn.classList.add('active');
    document.getElementById(btn.dataset.tab).classList.add('active');
    if (btn.dataset.tab === 'map') mp.invalidateSize();
    if (btn.dataset.tab === 'impact') get_imp();
    if (btn.dataset.tab === 'gangs' && !gld) get_gn();
  };
});

go_map();
get_f().then(get_p);
get_sc();
get_st();
get_fm();
get_fr();
get_vs();
get_gd();
if (location.hash) document.querySelector('button.tab[data-tab="' + location.hash.slice(1) + '"]')?.click();
