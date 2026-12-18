import 'package:flutter/material.dart';

import 'api.dart';
import 'main.dart';
import 'tr.dart';

const sc = {'Not ready': Color(0xFF9FB6CF), 'Approaching': Color(0xFFE0A82E), 'Ready': Color(0xFF1F7A4C), 'Over-mature': Color(0xFF5C2F1A)};
const sg = ['Not ready', 'Approaching', 'Ready', 'Over-mature'];

class Dash extends StatefulWidget {
  final int fr;
  final Future<void> Function() onAdd;
  const Dash({super.key, required this.fr, required this.onAdd});

  @override
  State<Dash> createState() => _Dash();
}

class _Dash extends State<Dash> {
  Map? d;
  int k = 0;
  String? er;
  bool bz = false;

  @override
  void initState() {
    super.initState();
    Live.tick.addListener(ld);
    lang.addListener(rf);
    ld();
  }

  @override
  void dispose() {
    Live.tick.removeListener(ld);
    lang.removeListener(rf);
    super.dispose();
  }

  void rf() => setState(() {});

  Future<void> ld() async {
    try {
      final x = await Api.get('/farmer/${widget.fr}') as Map;
      if (mounted) {
        setState(() {
          d = x;
          er = null;
          if (k >= (x['farms'] as List).length) k = 0;
        });
      }
    } catch (e) {
      if (mounted) setState(() => er = '$e');
    }
  }

  Future<void> ans(int id, bool ok) async {
    setState(() => bz = true);
    try {
      await Api.post('/props/$id/ans', {'ok': ok});
      await ld();
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('$e')));
    }
    if (mounted) setState(() => bz = false);
  }

  Future<void> rep(Map f) async {
    var cat = 'delay';
    final c = TextEditingController();
    final ok = await showDialog<bool>(
      context: context,
      builder: (x) => StatefulBuilder(
        builder: (x, ss) => AlertDialog(
          title: Text(t('report')),
          content: Column(mainAxisSize: MainAxisSize.min, children: [
            DropdownButton<String>(
              value: cat,
              isExpanded: true,
              items: [for (final k in ['delay', 'payment', 'weighing', 'gang', 'other']) DropdownMenuItem(value: k, child: Text(t('cat_$k')))],
              onChanged: (v) => ss(() => cat = v ?? 'other'),
            ),
            TextField(controller: c, maxLines: 4, decoration: InputDecoration(hintText: t('describe'))),
          ]),
          actions: [
            TextButton(onPressed: () => Navigator.pop(x, false), child: Text(t('cancel'))),
            FilledButton(style: FilledButton.styleFrom(minimumSize: const Size(100, 44)), onPressed: () => Navigator.pop(x, true), child: Text(t('send'))),
          ],
        ),
      ),
    );
    if (ok != true) return;
    try {
      final r = await Api.post('/griev', {'fr': widget.fr, 'farm': f['id'], 'cat': cat, 'txt': c.text});
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(t('sent', {'id': r['id']}))));
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('$e')));
    }
  }

  Widget stage(Map f) {
    final s = f['stage'] as String? ?? 'Not ready';
    final i = sg.indexOf(s);
    final dy = f['rf'] == null ? 0 : DateTime.parse(f['rf']).difference(DateTime.parse(d!['today'])).inDays;
    final nv = List<Map>.from(f['ndvi'] ?? []);
    return box([
      Row(children: [Expanded(child: hd(t('stage'))), Text(nv.isEmpty ? '' : '${t('sat')} · ${dd(nv.last['d'])}', style: const TextStyle(color: mu, fontSize: 12))]),
      Text(t(s), style: TextStyle(fontSize: 28, fontWeight: FontWeight.w700, color: s == 'Not ready' ? const Color(0xFF2B5C8A) : sc[s])),
      const SizedBox(height: 10),
      Row(children: [
        for (var j = 0; j < 4; j++)
          Expanded(
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 2),
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Container(height: 8, decoration: BoxDecoration(color: j <= i ? sc[sg[j]] : const Color(0xFFE6E9E4), borderRadius: BorderRadius.circular(4))),
                const SizedBox(height: 4),
                Text(t(sg[j]), style: TextStyle(fontSize: 11, fontWeight: j == i ? FontWeight.w700 : FontWeight.w400, color: j == i ? ink : mu)),
              ]),
            ),
          ),
      ]),
      const SizedBox(height: 10),
      Text(t('m_$s', {'d': dy}), style: const TextStyle(fontSize: 15)),
      const SizedBox(height: 4),
      Text(t('tr_${f['trend'] ?? 'none'}'), style: const TextStyle(color: mu)),
    ]);
  }

  String vh(Map p) {
    final v = <String>[];
    if ((p['tr'] ?? 0) > 0) v.add(t('v_tr', {'n': '${p['tr']}'}));
    if ((p['tk'] ?? 0) > 0) v.add(t('v_tk', {'n': '${p['tk']}'}));
    return v.isEmpty ? '—' : v.join(' · ');
  }

  Widget pt(String a, String b) => Expanded(
        child: Container(
          padding: const EdgeInsets.all(10),
          decoration: BoxDecoration(color: const Color(0xFFF3F5F1), borderRadius: BorderRadius.circular(12)),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(a, style: const TextStyle(fontSize: 12, color: mu)),
            const SizedBox(height: 2),
            Text(b, style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w700)),
          ]),
        ),
      );

  Widget prop(Map f) {
    final p = f['prop'] as Map?;
    if (p == null) return box([hd(t('cut_date')), Text(t('no_prop'), style: const TextStyle(color: mu))]);
    final ok = p['st'] == 'ok';
    final mn = (d!['mills'] as Map)['${f['mill']}'] ?? '';
    return box([
      hd(t('cut_date')),
      Text(dd(p['d']), style: const TextStyle(fontSize: 26, fontWeight: FontWeight.w700)),
      const SizedBox(height: 6),
      Text(ok ? t('accepted') : t('prop_txt', {'m': mn, 'f': f['name']}), style: const TextStyle(color: mu)),
      if (p['t'] != null) ...[
        const SizedBox(height: 12),
        Row(children: [
          pt(t('vehicles'), vh(p)),
          const SizedBox(width: 10),
          pt(t('rounds'), '${p['rd'] ?? '—'}'),
          const SizedBox(width: 10),
          pt(t('cane_day'), '≈ ${(p['t'] as num).round()} t'),
        ]),
      ],
      if ((f['days'] as List? ?? []).length > 1) ...[
        const SizedBox(height: 8),
        Text(t('more_days', {'n': '${(f['days'] as List).length}'}), style: const TextStyle(color: mu, fontSize: 13)),
      ],
      if (!ok) ...[
        const SizedBox(height: 12),
        Row(children: [
          Expanded(child: FilledButton(onPressed: bz ? null : () => ans(p['id'], true), child: Text(t('accept')))),
          const SizedBox(width: 10),
          Expanded(child: OutlinedButton(onPressed: bz ? null : () => ans(p['id'], false), child: Text(t('reject')))),
        ]),
      ],
    ], b: ok ? null : g1);
  }

  Widget q(Map f) {
    Widget c(String a, String b, String x) => Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(a, style: const TextStyle(fontSize: 12, color: mu)),
            Text(b, style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w700)),
            Text(x, style: const TextStyle(fontSize: 12, color: mu)),
          ]),
        );
    final inp = f['slot'] != null;
    return box([
      Row(children: [
        c(t('queue'), f['pos'] == null ? '—' : '#${f['pos']}', t('of_n', {'n': rs(d!['total'])})),
        c(t('waiting'), f['wait'] == null ? '—' : t('n_days', {'n': f['wait']}), t('since_ready')),
        c(t('expected'), dd(f['exp']), inp ? t('in_plan') : t('estimate')),
      ]),
    ]);
  }

  Widget trk(Map f) {
    final s = f['track'] as String;
    final g = f['gang'] as Map?;
    final lv = {'none': 0, 'sched': 1, 'cut': 3, 'weighed': 4, 'paid': 5}[s] ?? 0;
    final n = g != null && lv < 2 ? 2 : lv;
    final st = [
      ['k_sched', f['slot'] != null ? dd(f['slot']) : ''],
      ['k_gang', g != null ? '${g['code']} · ${g['leader']}' : ''],
      ['k_cut', ''],
      ['k_weighed', (f['wb'] as List).isNotEmpty ? '${(f['wb'] as List).fold<num>(0, (a, b) => a + (b['t'] as num))} t' : ''],
      ['k_paid', ''],
    ];
    return box([
      hd(t('track')),
      for (var i = 0; i < st.length; i++)
        Padding(
          padding: const EdgeInsets.only(bottom: 10),
          child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Icon(i < n ? Icons.check_circle : (i == n ? Icons.radio_button_checked : Icons.radio_button_unchecked), color: i <= n ? g1 : const Color(0xFFB9C4BB), size: 22),
            const SizedBox(width: 12),
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(t(st[i][0]), style: TextStyle(fontSize: 15, fontWeight: i <= n ? FontWeight.w600 : FontWeight.w400, color: i <= n ? ink : mu)),
                if (st[i][1].isNotEmpty) Text(st[i][1], style: const TextStyle(fontSize: 13, color: mu)),
              ]),
            ),
          ]),
        ),
    ]);
  }

  Widget info(Map f) => box([
        hd(t('farm_info')),
        Text('${f['variety']} · ${t(f['ptype'] == 'ratoon' ? 'ratoon' : 'plant')} · ${t('planted')} ${dd(f['pdate'])} (${t('months', {'n': f['age_m']})}) · ${f['area']} ha${(f['survey'] ?? '') != '' ? ' · ${f['survey']}' : ''}', style: const TextStyle(height: 1.5)),
        const SizedBox(height: 8),
        Align(alignment: Alignment.centerRight, child: TextButton(onPressed: () => rep(f), style: TextButton.styleFrom(foregroundColor: const Color(0xFF9A3B1F)), child: Text(t('report')))),
      ]);

  @override
  Widget build(BuildContext context) {
    if (d == null) {
      return Center(child: er == null ? const CircularProgressIndicator() : TextButton(onPressed: ld, child: Text('${t('error')}\n${t('retry')}', textAlign: TextAlign.center)));
    }
    final fs = List<Map>.from(d!['farms']);
    if (fs.isEmpty) return Center(child: FilledButton(onPressed: widget.onAdd, child: Text(t('add_farm'))));
    final f = fs[k];
    return RefreshIndicator(
      onRefresh: ld,
      child: ListView(padding: const EdgeInsets.all(16), children: [
        Text(t('hello'), style: const TextStyle(color: mu)),
        Text('${d!['farmer']['name']}', style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w700)),
        const SizedBox(height: 12),
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 12),
          decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(14), border: Border.all(color: ln)),
          child: DropdownButton<int>(
            value: k,
            isExpanded: true,
            underline: const SizedBox(),
            items: [
              for (var i = 0; i < fs.length; i++) DropdownMenuItem(value: i, child: Text('${fs[i]['name']} · ${fs[i]['village']} · ${fs[i]['area']} ha', style: const TextStyle(fontWeight: FontWeight.w600))),
              DropdownMenuItem(value: -1, child: Text(t('add_farm'))),
            ],
            onChanged: (v) {
              if (v == -1) {
                widget.onAdd();
              } else if (v != null) {
                setState(() => k = v);
              }
            },
          ),
        ),
        const SizedBox(height: 14),
        stage(f),
        const SizedBox(height: 14),
        prop(f),
        const SizedBox(height: 14),
        q(f),
        const SizedBox(height: 14),
        trk(f),
        const SizedBox(height: 14),
        info(f),
      ]),
    );
  }
}
