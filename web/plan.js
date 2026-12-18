var pl = null, fm = null, im = null, fq = null;
var vw = 'cal';
var dsel = null;
var hf = Number(new URLSearchParams(location.search).get('farm')) || null;

function bars(ds, cap, k, lb) {
  var w = 1300, h = 260, l = 50, b = 40, tp = 30;
  var mx = Math.max(cap, Math.max.apply(null, ds.map(function (d) { return d[k]; }).concat([1]))) * 1.08;
  var bw = (w - l - 10) / ds.length;
  function y(v) { return tp + (h - tp - b) * (1 - v / mx); }
  var s = '<svg viewBox="0 0 ' + w + ' ' + h + '" role="img" aria-label="' + esc(lb) + '" style="width:100%;height:auto">';
  s += '<line x1="' + l + '" y1="' + y(cap) + '" x2="' + w + '" y2="' + y(cap) + '" stroke="#9A3B1F" stroke-dasharray="6 5"/><text x="' + (l + 4) + '" y="' + (y(cap) - 6) + '" font-size="13" fill="#9A3B1F">' + esc(t('cap_t', { t: n(cap) })) + '</text>';
  s += '<line x1="' + l + '" y1="' + (h - b) + '" x2="' + w + '" y2="' + (h - b) + '" stroke="#DCE3DC"/>';
  ds.forEach(function (d, i) {
    var x = l + i * bw + bw * 0.15;
    var v = d[k];
    var c = d.cap != null && d.cap < cap ? '#B7791F' : '#1F5E3B';
    if (d.cap != null) s += '<rect x="' + x + '" y="' + y(d.cap) + '" width="' + bw * 0.7 + '" height="' + (h - b - y(d.cap)) + '" fill="#EEF1ED"/>';
    s += '<rect x="' + x + '" y="' + y(v) + '" width="' + bw * 0.7 + '" height="' + Math.max(0, h - b - y(v)) + '" fill="' + (d.d === dsel ? '#174A2E' : c) + '" style="cursor:pointer" onclick="pick(\'' + d.d + '\')"><title>' + esc(dd(d.d) + ': ' + n(v) + ' t') + '</title></rect>';
    if (d.arr) s += '<rect x="' + (x + bw * 0.2) + '" y="' + y(d.arr) + '" width="' + bw * 0.3 + '" height="' + Math.max(0, h - b - y(d.arr)) + '" fill="#E0A82E" style="pointer-events:none"><title>' + esc(t('arrived') + ': ' + n(d.arr) + ' t') + '</title></rect>';
    s += '<text x="' + (x + bw * 0.35) + '" y="' + (h - b + 18) + '" font-size="12" fill="#56635A" text-anchor="middle">' + esc(dd(d.d)) + '</text>';
  });
  return s + '</svg>';
}

function sbars(ds, cap) {
  var w = 1300, h = 290, l = 54, b = 58, tp = 24;
  var mx = Math.max(cap, Math.max.apply(null, ds.map(function (d) { return d.t; }).concat([1]))) * 1.1;
  var bw = (w - l - 10) / ds.length;
  function y(v) { return tp + (h - tp - b) * (1 - v / mx); }
  var s = '<svg viewBox="0 0 ' + w + ' ' + h + '" role="img" aria-label="' + esc(t('exp_arr')) + '" style="width:100%;height:auto">';
  [0, mx / 2.2, mx / 1.1].forEach(function (v) { s += '<text x="' + (l - 8) + '" y="' + (y(v) + 4) + '" font-size="12" fill="#56635A" text-anchor="end">' + n(v) + '</text>'; });
  s += '<line x1="' + l + '" y1="' + (h - b) + '" x2="' + w + '" y2="' + (h - b) + '" stroke="#B9C4BB"/>';
  s += '<defs><pattern id="hz" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="10" height="10" fill="#FBEFD3"/><rect width="5" height="10" fill="#F2D79A"/></pattern></defs>';
  ds.forEach(function (d, i) {
    var x = l + i * bw + bw * 0.12;
    var wd = bw * 0.76;
    var y0 = h - b;
    [['arr', '#1F5E3B', 'lg_arr'], ['ok', '#5FA97E', 'lg_ok'], ['wait', 'url(#hz)', 'lg_wait']].forEach(function (k) {
      var v = d[k[0]];
      if (!v) return;
      var hh = (h - tp - b) * v / mx;
      s += '<rect x="' + x + '" y="' + (y0 - hh) + '" width="' + wd + '" height="' + hh + '" fill="' + k[1] + '" style="cursor:pointer" onclick="pick(\'' + d.d + '\')"><title>' + esc(dd(d.d) + ' · ' + t(k[2]) + ': ' + n(v) + ' t') + '</title></rect>';
      y0 -= hh;
    });
    if (d.d === dsel) s += '<rect x="' + (x - 3) + '" y="' + tp + '" width="' + (wd + 6) + '" height="' + (h - tp - b) + '" fill="none" stroke="#17221B" stroke-width="1.5" rx="3"/>';
    if (d.cap < cap) s += '<line x1="' + x + '" y1="' + y(d.cap) + '" x2="' + (x + wd) + '" y2="' + y(d.cap) + '" stroke="#9A3B1F" stroke-width="2"/>';
    s += '<text x="' + (x + wd / 2) + '" y="' + (h - b + 20) + '" font-size="12" fill="#56635A" text-anchor="middle">' + esc(dd(d.d)) + '</text>';
    s += '<text x="' + (x + wd / 2) + '" y="' + (h - b + 38) + '" font-size="13" font-weight="700" fill="#17221B" text-anchor="middle">' + (d.t ? n(d.t) + ' t' : '') + '</text>';
  });
  s += '<line x1="' + l + '" y1="' + y(cap) + '" x2="' + w + '" y2="' + y(cap) + '" stroke="#17221B" stroke-dasharray="6 5" stroke-width="1.5"/><text x="' + (w - 4) + '" y="' + (y(cap) - 6) + '" font-size="13" font-weight="600" fill="#17221B" text-anchor="end">' + esc(t('cap_t', { t: n(cap) })) + '</text>';
  return s + '</svg>';
}

function sch(f) {
  if (f.st === 'off') return '<span class="chip c-grey">' + esc(t('st_off')) + '</span>';
  if (f.t && f.arr >= f.t * 0.95) return '<span class="chip" style="background:#1F5E3B;color:#fff">' + esc(t('st_done')) + '</span>';
  if (f.st === 'ok') return '<span class="chip c-ok">' + esc(t('st_ok')) + '</span>';
  if (f.st === 'wait') return '<span class="chip c-wait">' + esc(t('st_wait')) + '</span>';
  return '<span class="chip c-info">' + esc(t('st_none')) + '</span>';
}

function veh(f) {
  var v = [];
  if (f.tr) v.push(t('v_tr', { n: f.tr }));
  if (f.tk) v.push(t('v_tk', { n: f.tk }));
  return v.join(' · ') || '—';
}

function dfl() {
  if (!fq) return;
  document.getElementById('fld').textContent = wk(fq.d);
  document.getElementById('ftr').value = fq.tr;
  document.getElementById('ftk').value = fq.tk;
  document.getElementById('ftrc').textContent = t('per_round', { t: n(fq.trc) });
  document.getElementById('ftkc').textContent = t('per_round', { t: n(fq.tkc) });
  document.getElementById('fas').textContent = n(fq.t) + ' t';
  document.getElementById('fus').textContent = t('fl_inuse', { a: fq.used_tr, b: fq.used_tk });
  document.getElementById('ffr').textContent = t('fl_free_v', { a: Math.max(0, fq.tr - fq.used_tr), b: Math.max(0, fq.tk - fq.used_tk) });
}

function pick(d) {
  dsel = d;
  draw();
  document.getElementById('dayv').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function dcal() {
  if (!pl) return;
  document.getElementById('chart').innerHTML = sbars(pl.days, pl.tcd) + '<div class="leg"><span><i style="background:#1F5E3B"></i>' + esc(t('lg_arr')) + '</span><span><i style="background:#5FA97E"></i>' + esc(t('lg_ok')) + '</span><span><i style="background:repeating-linear-gradient(135deg,#F2D79A 0 3px,#FBEFD3 3px 6px)"></i>' + esc(t('lg_wait')) + '</span><span><i style="border-top:2px dashed #17221B;height:0;border-radius:0;width:18px"></i>' + esc(t('capacity')) + '</span></div>';
  var h = '';
  pl.days.forEach(function (d) {
    var nt = d.note.map(function (x) { return x.indexOf('mill') === 0 ? t('mill_at', { p: x.split(' ')[1].replace('%', '') }) : t('rain_in', { v: x.slice(5) }); });
    if (d.pl) nt.push(t('st_none') + ': ' + n(d.pl) + ' t');
    h += '<tr style="cursor:pointer" onclick="pick(\'' + d.d + '\')"><td><b>' + esc(wk(d.d)) + '</b></td><td class="r">' + d.n + '</td><td class="r">' + n(d.ex) + '</td><td class="r">' + n(d.arr) + '</td><td class="r">' + d.pct + '%' + (d.cap < pl.tcd ? ' ' + esc(t('of_t', { t: n(d.cap) })) : '') + '</td><td>' + esc(nt.join(' · ')) + '</td></tr>';
  });
  document.getElementById('ctb').innerHTML = h;
  var dv = document.getElementById('dayv');
  var dy = pl.days.find(function (d) { return d.d === dsel; });
  if (!dy) { dv.innerHTML = ''; return; }
  var r = '<h2>' + esc(wk(dy.d)) + ' · ' + n(dy.ex) + ' t</h2><div class="scroll"><table class="t"><thead><tr><th>' + esc(t('farm')) + '</th><th>' + esc(t('stage')) + '</th><th class="r">' + esc(t('distance')) + '</th><th>' + esc(t('vehicles')) + '</th><th class="r">' + esc(t('rounds')) + '</th><th class="r">' + esc(t('exp_t')) + '</th><th class="r">' + esc(t('arrived')) + '</th><th>' + esc(t('status')) + '</th><th></th></tr></thead><tbody>';
  dy.farms.forEach(function (f) {
    var fx = [];
    if (f.tr) fx.push(f.tr + ' × ' + f.rd + ' × ' + n(pl.trc) + ' t');
    if (f.tk) fx.push(f.tk + ' × ' + f.rd + ' × ' + n(pl.tkc) + ' t');
    r += '<tr' + (f.farm === hf ? ' style="background:#FFF6E5"' : '') + '><td><b>' + esc(f.name) + '</b><br><span class="muted">' + esc((f.fname ? f.fname + ' · ' : '') + f.village) + '</span></td><td>' + (f.stage ? chip(f.stage) : '') + '</td><td class="r">' + (f.km != null ? esc(t('km_n', { n: n(f.km, 1) })) : '—') + '</td><td>' + esc(veh(f)) + '</td><td class="r">' + (f.rd || '—') + '</td><td class="r"><b>' + n(f.t, 1) + ' t</b>' + (fx.length ? '<br><span class="muted">' + esc(fx.join(' + ')) + '</span>' : '') + '</td><td class="r">' + n(f.arr, 1) + ' t</td><td>' + sch(f) + '</td><td>' + (f.st === 'off' || f.st === 'ok' ? '' : '<button class="b2" type="button" onclick="prop(' + f.farm + ', \'' + dy.d + '\')">' + esc(t('propose')) + '</button>') + '</td></tr>';
  });
  dv.innerHTML = r + '</tbody></table></div>';
}

function prop(id, d) {
  pdlg(id, d, function () { load(); });
}


function pyc(o) {
  if (o.overdue) return '<span class="chip c-no">' + esc(t('overdue')) + '</span> <button class="b2" type="button" onclick="pd(' + o.id + ', this)">' + esc(t('mark_paid')) + '</button>';
  return '—';
}

async function pd(id, b) {
  b.disabled = true;
  await send('/cpay/farm/' + id + '/paid');
  await lfar();
}

function dfar() {
  if (!fm) return;
  document.getElementById('fn').textContent = t('n_rows', { n: fm.n });
  var h = '';
  fm.rows.forEach(function (o) {
    h += '<tr><td><b>' + esc(o.fname) + '</b></td><td>' + esc(o.village) + '</td><td>' + esc(o.name) + '</td><td>' + esc(t('tr_' + (o.trend || 'none'))) + '</td><td>' + chip(o.stage) + '</td><td class="r">' + (o.pos || '—') + '</td><td>' + dd(o.exp) + '</td><td class="r"' + (o.lng ? ' style="color:#9A3B1F;font-weight:700"' : '') + '>' + (o.wait != null ? t('n_d', { n: o.wait }) : '—') + '</td><td>' + pyc(o) + '</td><td>' + esc(t(o.member ? 'yes' : 'no')) + '</td></tr>';
  });
  document.getElementById('ftb').innerHTML = h;
}

function dimp() {
  if (!im) return;
  var ks = [['range', 'm_range'], ['idle', 'm_idle'], ['queue', 'm_queue'], ['wait', 'm_wait'], ['loss', 'm_loss']];
  var h = '';
  ks.forEach(function (k) {
    var a = im.last[k[0]] || '[' + t('enter_settings') + ']';
    var b = im.cur[k[0]] || '[' + t('from_season') + ']';
    h += '<tr><th scope="row" style="text-align:left;padding:10px">' + esc(t(k[1])) + '</th><td class="r">' + esc(a) + '</td><td class="r" style="font-weight:700;color:#1F5E3B">' + esc(b) + '</td></tr>';
  });
  document.getElementById('itb').innerHTML = h;
  document.getElementById('ichart').innerHTML = im.series.length ? bars(im.series.slice(-30), im.tcd, 't', t('m_range')) : '';
}

function draw() {
  dfl();
  dcal();
  dfar();
  dimp();
}

async function lfar() {
  var q = document.getElementById('q').value;
  var f = document.getElementById('flg').checked ? 1 : 0;
  fm = await get('/farmers?lim=300&flag=' + f + '&q=' + encodeURIComponent(q));
  dfar();
}

async function load() {
  var r = await Promise.all([get('/plan'), get('/impact'), get('/fleet')]);
  pl = r[0];
  im = r[1];
  fq = r[2];
  if (hf && !dsel) {
    var d = pl.days.find(function (x) { return x.farms.some(function (f) { return f.farm === hf; }); });
    if (d) dsel = d.d;
  }
  await lfar();
  draw();
}

function on(m) {
  if (['plan', 'farm', 'cfg', 'desk', 'pay'].indexOf(m.t) >= 0) load();
}

document.querySelectorAll('.tabs button').forEach(function (b) {
  b.onclick = function () {
    vw = b.dataset.v;
    document.getElementById('v-fl').classList.toggle('hide', vw !== 'cal');
    document.querySelectorAll('.tabs button').forEach(function (x) { x.classList.toggle('on', x === b); x.setAttribute('aria-selected', x === b); });
    ['cal', 'far', 'imp'].forEach(function (v) { document.getElementById('v-' + v).classList.toggle('hide', v !== vw); });
  };
});

var qt;
document.getElementById('q').oninput = function () { clearTimeout(qt); qt = setTimeout(lfar, 250); };
document.getElementById('flg').onchange = lfar;

async function job(w) {
  var m = document.getElementById('rmsg');
  m.textContent = '…';
  try {
    await send('/run/' + w);
    m.textContent = t('done');
    await load();
  } catch (x) { m.textContent = x.message; }
}

document.getElementById('rpl').onclick = function () { job('plan'); };
document.getElementById('rsc').onclick = function () { job('nightly'); };

function fset(k, dv) {
  var e = document.getElementById(k);
  e.value = Math.max(0, (Number(e.value) || 0) + dv);
}
document.getElementById('ftr-').onclick = function () { fset('ftr', -1); };
document.getElementById('ftr+').onclick = function () { fset('ftr', 1); };
document.getElementById('ftk-').onclick = function () { fset('ftk', -1); };
document.getElementById('ftk+').onclick = function () { fset('ftk', 1); };
document.getElementById('fsv').onclick = async function () {
  var m = document.getElementById('fmsg');
  try {
    fq = await send('/fleet', { tr: Number(document.getElementById('ftr').value), tk: Number(document.getElementById('ftk').value) }, 'PUT');
    m.textContent = t('saved');
    await load();
  } catch (x) { m.textContent = x.message; }
};
