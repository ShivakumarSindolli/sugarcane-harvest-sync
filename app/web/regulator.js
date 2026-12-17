var u = (window.API_BASE || '').replace(/\/$/, '');
var kd = { plan: 'Initial plan', moved: 'Mill breakdown', rain: 'Rain', replanned: 'Farmer reject' };

function fmt(d) {
  return d ? new Date(d + 'T00:00').toLocaleDateString('en-IN', { day: 'numeric', month: 'short' }) : '—';
}

function esc(s) {
  return String(s ?? '').replace(/[&<>"]/g, function(c) {
    return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
  });
}

function kpi(l, v, c) {
  return '<div class="kpi"><div class="label">' + l + '</div><div class="val">' + v + '</div>' + (c ? '<div class="cmp">' + c + '</div>' : '') + '</div>';
}

async function run() {
  var r = await (await fetch(u + '/regulator')).json();
  var f = r.fairness, p = r.payments;
  document.getElementById('kpis').innerHTML =
    kpi('Cut within ' + r.on_time_days + ' days of ready', r.on_time_pct + ' %') +
    kpi('Longest wait (ready to cut)', f.max_wait_days + ' d', 'average ' + f.avg_wait_days + ' d') +
    kpi('Gini of waiting', f.gini) +
    kpi('Ready plots waiting 6+ weeks', f.over_6_weeks, f.over_cap + ' over ' + f.cap_days + '-day cap') +
    kpi('Payments overdue (> ' + p.due_days + ' d)', p.overdue, '₹' + p.overdue_rs.toLocaleString('en-IN') + ' at FRP ₹' + p.frp_per_tonne + '/t') +
    kpi('Open grievances', r.grievances.filter(function(g) { return g.status === 'open'; }).length);

  var m = r.mills;
  var mhtml = '';
  for (var i = 0; i < m.nearest.length; i++) {
    var n = m.nearest[i], b = m.balanced[i];
    function cell(x) {
      var cls = (x.utilisation_pct >= 100 || x.utilisation_pct < 60) ? 'flag' : 'ok-text';
      var s = x.allocated_t.toLocaleString('en-IN') + ' t · <b class="' + cls + '">' + x.utilisation_pct + ' %</b>';
      if (x.surplus_t) s += ' <span class="flag">+' + x.surplus_t.toLocaleString('en-IN') + ' t waiting</span>';
      return s;
    }
    mhtml += '<tr><td>' + n.name + '</td><td>' + n.tcd + '</td><td>' + cell(n) + '</td><td>' + cell(b) + '</td><td>' + n.avg_haul_km + ' → ' + b.avg_haul_km + ' km</td></tr>';
  }
  document.getElementById('mills').innerHTML = mhtml;

  var whtml = '';
  for (var i = 0; i < r.longest_waits.length; i++) {
    var w = r.longest_waits[i];
    whtml += '<tr><td>' + w.plot_id + '</td><td>' + esc(w.name) + '</td><td>' + w.village + '</td><td>' + fmt(w.expected_date) + '</td>' +
      '<td class="' + (w.long_wait ? 'flag' : '') + '">' + w.wait_days + ' d</td></tr>';
  }
  document.getElementById('waits').innerHTML = whtml;

  var ghtml = '';
  for (var i = 0; i < r.grievances.length; i++) {
    var g = r.grievances[i];
    ghtml += '<tr><td>' + g.id + '</td><td>' + fmt(g.created) + '</td><td>' + esc(g.farmer_name) + ' (' + g.farmer_id + ')</td><td>' + esc(g.category) + '</td>' +
      '<td>' + esc(g.text) + '</td><td>' + g.status + '</td></tr>';
  }
  document.getElementById('grievances').innerHTML = ghtml || '<tr><td colspan="6" class="muted">No grievances yet.</td></tr>';

  document.getElementById('audit-counts').textContent = Object.entries(r.audit_counts)
    .map(function(e) { return (kd[e[0]] || e[0]) + ': ' + e[1]; }).join(' · ');

  var ahtml = '';
  for (var i = 0; i < r.audit.length; i++) {
    var a = r.audit[i];
    ahtml += '<tr><td>' + a.created.replace('T', ' ') + '</td><td>' + (kd[a.kind] || a.kind) + '</td><td>' + (a.plot_id || '—') + '</td>' +
      '<td>' + fmt(a.old_slot) + '</td><td>' + fmt(a.new_slot) + '</td><td class="muted">' + esc(a.reason) + '</td></tr>';
  }
  document.getElementById('audit').innerHTML = ahtml;
}

run();
