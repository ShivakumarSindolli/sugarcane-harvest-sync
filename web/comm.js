var cm = null;

function kp(l, v, s, c) {
  return '<div class="card kpi" style="padding:16px"><div class="l">' + esc(l) + '</div><div class="v"' + (c ? ' style="color:' + c + '"' : '') + '>' + v + '</div>' + (s ? '<div class="s">' + esc(s) + '</div>' : '') + '</div>';
}

var gc = { open: 'c-wait', answered: 'c-info', resolved: 'c-ok' };

function draw() {
  if (!cm) return;
  var q = cm.q;
  document.getElementById('kp').innerHTML =
    kp(t('on_time_l', { n: cm.on_time }), cm.on_time_pct + '%', '', '#1F5E3B') +
    kp(t('longest_wait'), t('n_days', { n: q.max }), t('cap_gini', { c: q.cap, g: q.gini })) +
    kp(t('overdue_pay'), n(cm.overdue), '₹' + n(cm.overdue_rs), cm.overdue ? '#9A3B1F' : '') +
    kp(t('open_griev'), n(cm.open));
  document.getElementById('lw').innerHTML = cm.longest.map(function (r) {
    return '<tr><td>' + esc(r.name) + '</td><td>' + esc(r.fname) + '</td><td>' + esc(r.village) + '</td><td>' + dd(r.exp) + '</td><td class="r"><b>' + t('n_d', { n: r.wait }) + '</b></td></tr>';
  }).join('');
  document.getElementById('ml').innerHTML = cm.mills.map(function (m) {
    return '<tr><td>' + esc(m.name) + '</td><td class="r">' + n(m.tcd) + ' TCD</td><td class="r">' + m.used7 + '%</td><td class="r">' + n(m.haul, 1) + ' km</td></tr>';
  }).join('');
  document.getElementById('od').innerHTML = cm.overdue_rows.map(function (r) {
    return '<tr><td>' + esc(r.name) + '</td><td>' + esc(r.fname) + '</td><td class="r">₹' + n(r.amt) + '</td><td>' + dd(r.due) + '</td></tr>';
  }).join('') || '<tr><td colspan="4" class="muted">' + esc(t('none')) + '</td></tr>';
  document.getElementById('gv').innerHTML = cm.griev.map(function (g) {
    var rp = g.reply ? esc(g.reply) : '<form onsubmit="return rep(event,' + g.id + ')" style="display:flex;gap:6px"><input name="x" required style="flex:1;min-width:0" aria-label="Reply"><button class="b2" type="submit">' + esc(t('send')) + '</button></form>';
    return '<tr><td>' + g.id + '</td><td>' + tm(g.at) + '</td><td>' + esc(g.fname) + ' · ' + esc(g.village) + '</td><td>' + esc(t('cat_' + g.cat)) + '</td><td>' + esc(g.txt) + '</td><td><span class="chip ' + (gc[g.st] || 'c-grey') + '">' + esc(t('g_' + g.st)) + '</span></td><td>' + rp + '</td></tr>';
  }).join('') || '<tr><td colspan="7" class="muted">' + esc(t('none')) + '</td></tr>';
  document.getElementById('ac').textContent = Object.keys(cm.counts).map(function (k) { return t('a_' + k) + ' ' + cm.counts[k]; }).join(' · ');
  document.getElementById('au').innerHTML = cm.audit.map(function (a) {
    return '<tr><td>' + tm(a.at) + '</td><td>' + esc(t('a_' + a.kind)) + '</td><td>' + esc(a.farm_name || '—') + '</td><td>' + esc(a.kind === 'cfg' ? a.old : dd(a.old)) + '</td><td>' + esc(a.kind === 'cfg' ? a.new : dd(a.new)) + '</td><td>' + esc(a.by) + '</td><td>' + esc(a.why) + '</td></tr>';
  }).join('');
}

async function rep(e, id) {
  e.preventDefault();
  await send('/griev/' + id + '/reply', { txt: e.target.x.value, st: 'answered' });
  await load();
  return false;
}

async function load() {
  cm = await get('/comm');
  draw();
}

function on(m) {
  if (['plan', 'griev', 'pay', 'desk', 'cfg', 'alert'].indexOf(m.t) >= 0) load();
}
