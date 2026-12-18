var mp, fl, ul, dl;
var fc = { 'Not ready': '#C5D3E6', 'Approaching': '#F0C04A', 'Ready': '#1F7A4C', 'Over-mature': '#5C2F1A' };
var fj = null;
var dk = null;
var fz = { st: '', vl: '', td: false, un: false };
var all = false;
var fit = false;

function tip(p) {
  var h = '<div class="tip"><b>' + esc(p.name) + '</b> ' + chip(p.stage) + ' <span class="muted">' + Math.round((p.conf || 0) * 100) + '%</span><br>';
  h += esc(p.fname) + ' · ' + esc(p.village) + ' · ' + esc(p.variety) + ' · ' + n(p.area, 2) + ' ha · ' + t('months', { n: p.age_m }) + '<br>';
  h += t('ndvi_trend') + ': ' + esc(t('tr_' + (p.trend || 'none'))) + '<br>';
  h += t('ready_win') + ': ' + dd(p.rf) + ' – ' + dd(p.rt) + '<br>';
  h += t('planned') + ': ' + (p.slot ? dd(p.slot) : t('after_plan')) + ' · ' + t('queue') + ': #' + (p.pos || '—') + ' · ' + n(p.tonnes) + ' t';
  if (p.wait != null) h += '<br>' + t('waited', { n: p.wait });
  return h + '</div>';
}

function pop(p) {
  return tip(p) + '<div style="display:flex;gap:8px;margin-top:8px"><button class="b" type="button" onclick="prop(' + p.id + ')">' + esc(t('propose')) + '</button></div><p class="msg" id="pm' + p.id + '"></p>';
}

function prop(id) {
  mp.closePopup();
  pdlg(id, null, function () { load(); });
}

function mapit() {
  if (mp) return;
  mp = L.map('map', { preferCanvas: true }).setView([16.17, 74.9], 11);
  dl = L.geoJSON(null, { style: { color: '#ffffff', weight: 1, opacity: 0.9, fill: false }, interactive: false });
  fl = L.geoJSON(null, {
    style: function (f) {
      var p = f.properties;
      var c = fc[p.stage] || '#C5D3E6';
      return { color: p.today ? '#ffffff' : c, weight: p.today ? 3 : 1.5, fillColor: c, fillOpacity: 0.75 };
    },
    onEachFeature: function (f, l) {
      l.bindTooltip(function () { return tip(f.properties); }, { sticky: true });
      l.bindPopup(function () { return pop(f.properties); });
    }
  });
  ul = L.geoJSON(null, { style: { color: '#F0C04A', weight: 2, dashArray: '6 4', fillColor: '#FFF6E5', fillOpacity: 0.35 },
    onEachFeature: function (f, l) {
      l.bindTooltip(function () { return '<div class="tip"><b>' + esc(t('unreg')) + '</b><br>' + t('cane_like') + ': ' + Math.round(f.properties.score * 100) + '% · ' + n(f.properties.area, 2) + ' ha<br>' + esc(f.properties.id) + '</div>'; }, { sticky: true });
    } }).addTo(mp);
  dl.addTo(mp);
  fl.addTo(mp);
  var o = {};
  o[t('det_fields')] = dl;
  o[t('reg_farms')] = fl;
  base(mp, o);
  mp.on('moveend', function () { dets(); unreg(); });
}

async function dets() {
  if (!mp.hasLayer(dl)) return;
  if (mp.getZoom() < 13) { dl.clearLayers(); return; }
  var b = mp.getBounds();
  var g = await get('/fields?reg=1&lim=4000&b=' + [b.getSouth(), b.getWest(), b.getNorth(), b.getEast()].join(','));
  dl.clearLayers();
  dl.addData(g);
  fl.bringToFront();
}

async function unreg() {
  ul.clearLayers();
  if (!fz.un) return;
  if (mp.getZoom() < 12) {
    document.getElementById('fun').title = t('zoom_in');
    return;
  }
  var b = mp.getBounds();
  var g = await get('/fields?reg=0&b=' + [b.getSouth(), b.getWest(), b.getNorth(), b.getEast()].join(','));
  g.features = g.features.filter(function (f) { return f.properties.score >= 0.7; });
  ul.addData(g);
}

function fmap() {
  if (!fj) return;
  fl.clearLayers();
  fl.addData({ type: 'FeatureCollection', features: fj.features.filter(function (f) {
    var p = f.properties;
    return (!fz.st || p.stage === fz.st) && (!fz.vl || p.village === fz.vl) && (!fz.td || p.today);
  }) });
}

function stc(s) {
  return { weighed: 'c-ok', part: 'c-info', planned: 'c-grey', off: 'c-wait' }[s];
}

function draw() {
  if (!dk) return;
  document.getElementById('today').textContent = wk(dk.d);
  document.getElementById('fun').textContent = t('unreg_n', { n: n(dk.unreg) });
  document.getElementById('capl').textContent = t('cap_t', { t: n(dk.cap) }) + (dk.cap < dk.tcd ? ' (' + t('of_t', { t: n(dk.tcd) }) + ')' : '');
  var c = dk.cap || 1;
  document.getElementById('b3').style.width = Math.min(100, 100 * dk.planned / c) + '%';
  document.getElementById('b2').style.width = Math.min(100, 100 * dk.arrived / c) + '%';
  document.getElementById('b1').style.width = Math.min(100, 100 * dk.crushed / c) + '%';
  document.getElementById('bl').innerHTML = '<span><i style="background:#1F5E3B"></i>' + n(dk.crushed) + ' t ' + esc(t('crushed')) + '</span><span><i style="background:#4C9A6B"></i>' + n(dk.arrived) + ' t ' + esc(t('arrived')) + '</span><span><i style="background:#CFE3D5"></i>' + n(dk.planned) + ' t ' + esc(t('planned')) + ' (' + Math.round(100 * dk.planned / c) + '%)</span>';
  var h = '';
  var fs = all ? dk.farms : dk.farms.slice(0, 10);
  fs.forEach(function (f) {
    var gs = f.gang ? f.gang.split(', ') : [];
    var gt = gs.length > 2 ? gs.slice(0, 2).join(', ') + ' +' + (gs.length - 2) : gs.join(', ');
    h += '<tr><td><b>' + esc(f.name) + '</b> · ' + esc(f.fname) + '</td><td>' + esc(f.village) + '</td><td title="' + esc(f.gang) + '">' + esc(gt || '—') + '</td><td class="r">' + n(f.t, 1) + ' t' + (f.tr || f.tk ? '<br><span class="muted">' + esc([f.tr ? t('v_tr', { n: f.tr }) : '', f.tk ? t('v_tk', { n: f.tk }) : ''].filter(Boolean).join(' · ') + ' × ' + f.rd) + '</span>' : '') + '</td><td class="r">' + n(f.arr, 1) + ' t</td><td><span class="chip ' + stc(f.st) + '">' + esc(t('st_' + f.st)) + '</span></td></tr>';
  });
  if (dk.farms.length > 10) h += '<tr><td colspan="6"><button class="b2" type="button" onclick="all=!all;draw()">' + esc(all ? t('show_less') : t('show_all', { n: dk.farms.length })) + '</button></td></tr>';
  document.getElementById('itb').innerHTML = h || '<tr><td colspan="6" class="muted">' + esc(t('none_today')) + '</td></tr>';
  var s = document.getElementById('wbs');
  var sv0 = s.value;
  var td = {};
  dk.farms.forEach(function (f) { td[f.farm] = 1; });
  var op = function (f) { return '<option value="' + f.farm + '">' + esc(f.name + ' · ' + f.fname + ' · ' + f.village) + '</option>'; };
  var oh = '';
  if (dk.farms.length) oh += '<optgroup label="' + esc(t('wb_today')) + '">' + dk.farms.map(op).join('') + '</optgroup>';
  var ot = dk.all.filter(function (f) { return !td[f.farm]; });
  if (ot.length) oh += '<optgroup label="' + esc(t('wb_other')) + '">' + ot.map(op).join('') + '</optgroup>';
  s.innerHTML = oh;
  if (sv0) s.value = sv0;
  var rh = '';
  dk.rain.forEach(function (r) { rh += '<div class="chip c-info" style="margin:0 6px 6px 0">' + esc(t('rain_fc', { v: r.village, d: dd(r.d), mm: n(r.rain, 1) })) + '</div>'; });
  document.getElementById('rhint').innerHTML = rh;
  var ph = '';
  dk.pauses.forEach(function (p) {
    var l = p.kind === 'mill' ? t('mill_at', { p: p.pct }) : t('rain_in', { v: JSON.parse(p.vils).join(', ') });
    ph += '<div style="display:flex;align-items:center;gap:10px"><span style="flex:1">' + esc(l) + ' · ' + dd(p.d1) + (p.d2 !== p.d1 ? ' – ' + dd(p.d2) : '') + (p.why ? ' · ' + esc(p.why) : '') + '</span><button class="b2" type="button" onclick="endp(' + p.id + ')">' + esc(t('end')) + '</button></div>';
  });
  document.getElementById('pls').innerHTML = ph || '<span class="muted">' + esc(t('no_pauses')) + '</span>';
  var q = dk.q;
  document.getElementById('qk').innerHTML = '<div style="padding:10px;border-radius:10px;background:#E3EFE6;text-align:center"><b style="font-size:20px;color:#1F5E3B">' + q.acc + '</b><div class="muted">' + esc(t('accepted')) + '</div></div><div style="padding:10px;border-radius:10px;background:#FBEDE6;text-align:center"><b style="font-size:20px;color:#9A3B1F">' + q.rej + '</b><div class="muted">' + esc(t('rejected')) + '</div></div><div style="padding:10px;border-radius:10px;background:#FFF4DB;text-align:center"><b style="font-size:20px;color:#7A5200">' + q.wait + '</b><div class="muted">' + esc(t('waiting')) + '</div></div>';
  document.getElementById('qs').innerHTML = '<span>' + esc(t('longest_wait')) + ': <b>' + t('n_days', { n: q.max }) + '</b></span><span>' + esc(t('avg_wait')) + ': <b>' + t('n_days', { n: q.avg }) + '</b></span><span>' + esc(t('over_cap', { n: q.cap })) + ': <b>' + q.over + '</b></span><span>' + esc(t('gini')) + ': <b>' + q.gini + '</b></span>';
  document.getElementById('qn').innerHTML = q.next.map(function (r) { return '<li>' + esc(r.name) + ' · ' + esc(r.fname) + ' · ' + esc(r.village) + ' · ' + esc(t('waited', { n: r.wait })) + '</li>'; }).join('');
  var vs = ['fvl', 'rvl'];
  vs.forEach(function (id) {
    var e = document.getElementById(id);
    var v0 = e.value;
    e.innerHTML = '<option value="">' + esc(t('all_vils')) + '</option>' + dk.vils.map(function (v) { return '<option>' + esc(v) + '</option>'; }).join('');
    e.value = v0;
  });
}

async function endp(id) {
  await send('/pause/' + id + '/end');
  await load();
}

async function load() {
  mapit();
  var r = await Promise.all([get('/desk'), get('/farms')]);
  dk = r[0];
  fj = r[1];
  var f = document.getElementById('mpf');
  if (!f.d1.value) { f.d1.value = dk.d; f.d2.value = dk.d; }
  fmap();
  if (!fit && fl.getLayers().length) { mp.fitBounds(fl.getBounds(), { padding: [40, 40], maxZoom: 16 }); fit = true; dets(); }
  draw();
}

function on(m) {
  if (['plan', 'desk', 'farm', 'cfg', 'pay'].indexOf(m.t) >= 0) load();
}

document.getElementById('fst').onchange = function (e) { fz.st = e.target.value; fmap(); };
document.getElementById('fvl').onchange = function (e) { fz.vl = e.target.value; fmap(); };
document.getElementById('ftd').onclick = function (e) { fz.td = !fz.td; e.target.setAttribute('aria-pressed', fz.td); e.target.classList.toggle('on', fz.td); e.target.style.background = fz.td ? '#E3EFE6' : '#fff'; fmap(); };
document.getElementById('fun').onclick = function (e) { fz.un = !fz.un; e.target.setAttribute('aria-pressed', fz.un); e.target.style.background = fz.un ? '#FFF6E5' : '#fff'; if (fz.un && mp.getZoom() < 12) mp.setZoom(12); unreg(); };

document.getElementById('wbf').onsubmit = async function (e) {
  e.preventDefault();
  var m = document.getElementById('imsg');
  try {
    await send('/wb', { farm: Number(this.farm.value), t: Number(this.t.value) });
    m.textContent = t('saved');
    this.t.value = '';
    await load();
  } catch (x) { m.textContent = x.message; }
};

document.getElementById('crf').onsubmit = async function (e) {
  e.preventDefault();
  var m = document.getElementById('imsg');
  try {
    await send('/crush', { t: Number(this.t.value) });
    m.textContent = t('saved');
    await load();
  } catch (x) { m.textContent = x.message; }
};

document.getElementById('mpf').onsubmit = async function (e) {
  e.preventDefault();
  var m = document.getElementById('pmsg');
  try {
    var r = await send('/pause', { kind: 'mill', pct: Number(this.pct.value), d1: this.d1.value, d2: this.d2.value, why: this.why.value });
    m.textContent = t('moved_n', { n: r.moved });
    await load();
  } catch (x) { m.textContent = x.message; }
};

document.getElementById('rpf').onsubmit = async function (e) {
  e.preventDefault();
  var m = document.getElementById('pmsg');
  var d1 = dk.d;
  var x = new Date(d1 + 'T00:00:00');
  x.setDate(x.getDate() + Number(this.n.value) - 1);
  var d2 = x.getFullYear() + '-' + String(x.getMonth() + 1).padStart(2, '0') + '-' + String(x.getDate()).padStart(2, '0');
  try {
    var r = await send('/pause', { kind: 'rain', vils: this.v.value ? [this.v.value] : [], d1: d1, d2: d2 });
    m.textContent = t('moved_n', { n: r.moved });
    await load();
  } catch (y) { m.textContent = y.message; }
};
