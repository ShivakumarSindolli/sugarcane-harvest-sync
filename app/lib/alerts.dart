import 'dart:convert';

import 'package:flutter/material.dart';

import 'api.dart';
import 'main.dart';
import 'tr.dart';

const ic = {
  'prop': [Icons.event, Color(0xFF1F5E3B), Color(0xFFE3EFE6)],
  'ok': [Icons.event_available, Color(0xFF1F5E3B), Color(0xFFE3EFE6)],
  'no': [Icons.event_busy, Color(0xFF9A3B1F), Color(0xFFFBEDE6)],
  'moved': [Icons.update, Color(0xFF7A5200), Color(0xFFFFF4DB)],
  'mill': [Icons.warning_amber, Color(0xFF9A3B1F), Color(0xFFFBEDE6)],
  'rain': [Icons.water_drop_outlined, Color(0xFF2B5C8A), Color(0xFFE8EEF6)],
  'gang': [Icons.groups_outlined, Color(0xFF2B5C8A), Color(0xFFE8EEF6)],
  'ready': [Icons.eco_outlined, Color(0xFF1F5E3B), Color(0xFFE3EFE6)],
  'wb': [Icons.scale_outlined, Color(0xFF1F5E3B), Color(0xFFE3EFE6)],
  'paid': [Icons.payments_outlined, Color(0xFF1F5E3B), Color(0xFFE3EFE6)],
  'mem': [Icons.credit_card, Color(0xFF1F5E3B), Color(0xFFE3EFE6)],
  'griev': [Icons.report_outlined, Color(0xFF7A5200), Color(0xFFFFF4DB)],
  'reply': [Icons.mark_chat_read_outlined, Color(0xFF2B5C8A), Color(0xFFE8EEF6)],
};

class Alerts extends StatefulWidget {
  final int fr;
  final Future<void> Function() onSeen;
  const Alerts({super.key, required this.fr, required this.onSeen});

  @override
  State<Alerts> createState() => _Alerts();
}

class _Alerts extends State<Alerts> {
  List<Map> al = [];
  Map<String, String> fn = {};
  bool ld0 = true;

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
      final a = await Api.get('/alerts', {'fr': '${widget.fr}'}) as List;
      final f = await Api.get('/farmer/${widget.fr}') as Map;
      if (mounted) {
        setState(() {
          al = List<Map>.from(a);
          fn = {for (final x in f['farms'] as List) '${x['id']}': '${x['name']}'};
          ld0 = false;
        });
      }
    } catch (_) {
      if (mounted) setState(() => ld0 = false);
    }
  }

  Future<void> open(Map a, String k) async {
    if (a['seen'] == 0) {
      setState(() => a['seen'] = 1);
      try {
        await Api.post('/alerts/${a['id']}/seen');
      } catch (_) {}
      await widget.onSeen();
    }
  }

  Future<void> seen() async {
    await Api.post('/alerts/seen', {'fr': widget.fr});
    await ld();
    await widget.onSeen();
  }

  Map<String, Object?> args(Map v) => {
        'f': fn['${v['farm']}'] ?? (v['farm'] == null ? '' : '#${v['farm']}'),
        'd': v['new'] == null && v.containsKey('new') ? t('after') : dd(v['new'] ?? v['d']),
        'o': dd(v['old']),
        'v': v['village'],
        'g': v['gang'],
        'l': v['leader'],
        't': v['t'],
        'a': rs(v['amt'] as num?),
        'm': v['mill'],
        'id': v['id'],
        'x': v['txt'],
      };

  String when(String s) {
    final d = DateTime.tryParse(s);
    if (d == null) return s;
    final h = d.hour.toString().padLeft(2, '0'), m = d.minute.toString().padLeft(2, '0');
    return '${dd(s)}, $h:$m';
  }

  @override
  Widget build(BuildContext context) {
    if (ld0) return const Center(child: CircularProgressIndicator());
    final un = al.where((x) => x['seen'] == 0).length;
    return RefreshIndicator(
      onRefresh: ld,
      child: ListView(padding: const EdgeInsets.all(16), children: [
        Row(children: [
          Expanded(child: Text(t('alerts'), style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w700))),
          if (un > 0) TextButton(onPressed: seen, child: Text(t('new_n', {'n': un}))),
        ]),
        const SizedBox(height: 10),
        if (al.isEmpty) Padding(padding: const EdgeInsets.all(24), child: Text(t('no_alerts'), style: const TextStyle(color: mu))),
        if (al.isNotEmpty)
          Card(
            clipBehavior: Clip.antiAlias,
            child: Column(children: [
              for (final a in al)
                Builder(builder: (_) {
                  final k = a['k'] as String;
                  final v = jsonDecode(a['vals'] as String) as Map;
                  final i = ic[k] ?? ic['moved']!;
                  final n = a['seen'] == 0;
                  return InkWell(
                    onTap: () => open(a, k),
                    child: Container(
                      color: n ? const Color(0xFFF2F8F3) : null,
                      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
                      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                        CircleAvatar(radius: 20, backgroundColor: i[2] as Color, child: Icon(i[0] as IconData, size: 20, color: i[1] as Color)),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                            Text(t('a_$k', args(v)), style: TextStyle(fontSize: 15, fontWeight: n ? FontWeight.w700 : FontWeight.w600)),
                            const SizedBox(height: 3),
                            Text(t('b_$k', args(v)), style: const TextStyle(fontSize: 14, height: 1.4, color: Color(0xFF3D4A41))),
                            const SizedBox(height: 3),
                            Text(when(a['at'] as String), style: const TextStyle(fontSize: 12, color: mu)),
                          ]),
                        ),
                        if (n) Container(width: 10, height: 10, margin: const EdgeInsets.only(top: 6), decoration: const BoxDecoration(color: g1, shape: BoxShape.circle)),
                      ]),
                    ),
                  );
                }),
            ]),
          ),
      ]),
    );
  }
}
