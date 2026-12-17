import 'dart:io';

import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';

import 'api.dart';
import 'strings.dart';

void main() => runApp(const CaneApp());

const st = ['Not ready', 'Approaching', 'Ready', 'Over-mature'];
const sc = [Color(0xFFC5D3E6), Color(0xFFF0C04A), Color(0xFF1F7A4C), Color(0xFF5C2F1A)];
const gr = Color(0xFF1E4D32);

class CaneApp extends StatelessWidget {
  const CaneApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorSchemeSeed: gr,
        useMaterial3: true,
        scaffoldBackgroundColor: const Color(0xFFEEF0EE),
      ),
      home: const HomePage(),
    );
  }
}

class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  final api = Api();
  String lang = 'en';
  String fid = '';
  Map<String, dynamic>? fm;
  List<dynamic> al = [];
  String? err;
  bool ld = true;

  File? ph;
  String? stxt;
  bool scn = false;
  String? rtxt;

  @override
  void initState() {
    super.initState();
    load();
  }

  Future<void> load() async {
    setState(() {
      ld = true;
      err = null;
    });
    try {
      final f = await api.farmer(fid);
      final a = await api.alerts(f['farmer_id'] as String);
      setState(() {
        fm = f;
        al = a;
      });
    } catch (e) {
      setState(() => err = e.toString());
    }
    setState(() => ld = false);
  }

  Map<String, dynamic>? get pl {
    final ps = fm?['plots'] as List<dynamic>?;
    return (ps == null || ps.isEmpty) ? null : ps.first as Map<String, dynamic>;
  }

  Map<String, dynamic>? get pr {
    final ls = fm?['proposals'] as List<dynamic>?;
    return (ls == null || ls.isEmpty) ? null : ls.first as Map<String, dynamic>;
  }

  Future<void> reply(bool ok) async {
    final p = pr;
    if (p == null) return;
    try {
      await api.respond(p['id'] as int, ok);
      rtxt = t(ok ? 'accepted' : 'rejected', lang);
      await load();
    } catch (_) {
      setState(() => rtxt = t('error', lang));
    }
  }

  Future<void> pick(ImageSource src) async {
    final x = await ImagePicker().pickImage(source: src, imageQuality: 70, maxWidth: 1600);
    if (x == null || pl == null) return;
    setState(() {
      ph = File(x.path);
      scn = true;
      stxt = null;
    });
    try {
      final r = await api.scan(x.path, pl!['plot_id'] as String);
      final s = (r['satellite_stage'] as Map<String, dynamic>?)?['maturity'] as String?;
      stxt = t('scan_result', lang, {'stage': t(s ?? '-', lang)});
    } catch (_) {
      stxt = t('error', lang);
    }
    setState(() => scn = false);
  }

  Future<void> openSet() async {
    final srv = TextEditingController(text: api.b);
    final id = TextEditingController(text: fid);
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text(t('settings', lang)),
        content: Column(mainAxisSize: MainAxisSize.min, children: [
          TextField(controller: srv, decoration: InputDecoration(labelText: t('server', lang))),
          TextField(controller: id, decoration: InputDecoration(labelText: t('farmer_id', lang))),
        ]),
        actions: [
          FilledButton(onPressed: () => Navigator.pop(ctx, true), child: Text(t('save', lang))),
        ],
      ),
    );
    if (ok == true) {
      api.b = srv.text.trim();
      fid = id.text.trim();
      load();
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        backgroundColor: gr,
        foregroundColor: Colors.white,
        title: Text(t('title', lang)),
        actions: [
          SegmentedButton<String>(
            showSelectedIcon: false,
            style: SegmentedButton.styleFrom(
              foregroundColor: Colors.white,
              selectedForegroundColor: gr,
              selectedBackgroundColor: Colors.white,
              visualDensity: VisualDensity.compact,
            ),
            segments: [for (final e in lg.entries) ButtonSegment(value: e.key, label: Text(e.value))],
            selected: {lang},
            onSelectionChanged: (s) => setState(() => lang = s.first),
          ),
          IconButton(icon: const Icon(Icons.settings), onPressed: openSet),
        ],
      ),
      body: RefreshIndicator(onRefresh: load, child: body()),
    );
  }

  Widget body() {
    if (ld && fm == null) return const Center(child: CircularProgressIndicator());
    if (err != null && fm == null) {
      return ListView(padding: const EdgeInsets.all(24), children: [
        Text(t('error', lang), style: const TextStyle(fontSize: 18)),
        Text(api.b, style: const TextStyle(color: Colors.black54)),
        const SizedBox(height: 12),
        FilledButton(onPressed: load, child: Text(t('retry', lang))),
      ]);
    }
    final p = pl!;
    return ListView(padding: const EdgeInsets.all(16), children: [
      hdr(p),
      stgCard(p),
      qCard(),
      prCard(p),
      payCard(),
      scCard(),
      alCard(),
      OutlinedButton.icon(
        style: OutlinedButton.styleFrom(minimumSize: const Size.fromHeight(50)),
        onPressed: () => rep(p),
        icon: const Icon(Icons.report_problem_outlined),
        label: Text(t('report', lang), style: const TextStyle(fontSize: 16)),
      ),
      const SizedBox(height: 24),
    ]);
  }

  Widget qCard() {
    final q = fm?['queue'] as Map<String, dynamic>?;
    if (q == null) return const SizedBox.shrink();
    final w = q['wait_days'];
    return card([
      hd(t('queue', lang)),
      Text(t('queue_pos', lang, {'pos': q['position'], 'total': q['total']}),
          style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold)),
      const SizedBox(height: 6),
      Text(t(q['in_plan'] == true ? 'queue_date' : 'queue_date_est', lang, {'date': q['expected_date']}),
          style: const TextStyle(fontSize: 16)),
      if (w != null) ...[
        const SizedBox(height: 6),
        Text(t('queue_wait', lang, {'days': w}),
            style: TextStyle(color: q['long_wait'] == true ? Colors.red.shade800 : Colors.black54)),
      ],
    ]);
  }

  Widget payCard() {
    final ps = (fm?['payments'] as List<dynamic>?) ?? [];
    return card([
      hd(t('payments', lang)),
      if (ps.isEmpty) Text(t('no_payments', lang)),
      for (final r in ps)
        Builder(builder: (_) {
          final pay = r as Map<String, dynamic>;
          final ov = pay['overdue'] == true;
          final d = pay['days_since_cut'];
          return ListTile(
            contentPadding: EdgeInsets.zero,
            leading: Icon(
              pay['status'] == 'paid' ? Icons.check_circle : Icons.schedule,
              color: ov ? Colors.red.shade800 : (pay['status'] == 'paid' ? sc[2] : Colors.black45),
            ),
            title: Text('${t('pay_${pay['status']}', lang)} · ₹${pay['amount_rs']}'),
            subtitle: Text([
              '${pay['plot_label']} · ${pay['tonnes']} t',
              if (d != null && pay['status'] != 'paid') t('pay_days', lang, {'days': d}),
              if (ov) t('pay_overdue', lang),
            ].join(' · ')),
          );
        }),
    ]);
  }

  Future<void> rep(Map<String, dynamic> p) async {
    var cat = 'delay';
    final txt = TextEditingController();
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setL) => AlertDialog(
          title: Text(t('report', lang)),
          content: Column(mainAxisSize: MainAxisSize.min, children: [
            DropdownButton<String>(
              isExpanded: true,
              value: cat,
              items: [
                for (final c in ['delay', 'payment', 'weighment', 'gang', 'other'])
                  DropdownMenuItem(value: c, child: Text(t('cat_$c', lang))),
              ],
              onChanged: (v) => setL(() => cat = v ?? 'other'),
            ),
            TextField(
              controller: txt,
              maxLines: 3,
              decoration: InputDecoration(labelText: t('report_hint', lang)),
            ),
          ]),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx, false), child: Text(t('cancel', lang))),
            FilledButton(onPressed: () => Navigator.pop(ctx, true), child: Text(t('send', lang))),
          ],
        ),
      ),
    );
    if (ok != true || !mounted) return;
    try {
      final id = await api.grievance(fm!['farmer_id'] as String, p['plot_id'] as String, cat, txt.text);
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(t('report_sent', lang, {'id': id}))));
      await load();
    } catch (_) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(t('error', lang))));
    }
  }

  Widget card(List<Widget> ch) => Card(
        color: Colors.white,
        elevation: 0,
        margin: const EdgeInsets.only(bottom: 14),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: ch),
        ),
      );

  Widget hd(String x) => Padding(
        padding: const EdgeInsets.only(bottom: 10),
        child: Text(x, style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w600)),
      );

  Widget hdr(Map<String, dynamic> p) => Padding(
        padding: const EdgeInsets.fromLTRB(4, 0, 4, 14),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text('${t('plot', lang)} ${p['plot_id']}',
              style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold)),
          Text('${fm!['name']}'),
          Text('${p['area_ha']} ${t('acres_ha', lang)} · ${p['variety']} · ${p['village']}',
              style: const TextStyle(color: Colors.black54)),
        ]),
      );

  Widget stgCard(Map<String, dynamic> p) {
    final cur = st.indexOf(p['maturity'] as String);
    return card([
      hd(t('stage', lang)),
      Row(children: [
        for (var i = 0; i < st.length; i++)
          Expanded(
            child: Container(
              height: 14,
              margin: const EdgeInsets.symmetric(horizontal: 2),
              decoration: BoxDecoration(
                color: i <= cur ? sc[i] : Colors.grey.shade200,
                borderRadius: BorderRadius.circular(7),
                border: i == cur ? Border.all(color: Colors.black87, width: 2) : null,
              ),
            ),
          ),
      ]),
      const SizedBox(height: 6),
      Row(children: [
        for (var i = 0; i < st.length; i++)
          Expanded(
            child: Text(t(st[i], lang),
                textAlign: TextAlign.center,
                style: TextStyle(fontSize: 11, fontWeight: i == cur ? FontWeight.bold : FontWeight.normal)),
          ),
      ]),
      const SizedBox(height: 12),
      Text(t('msg_${p['maturity']}', lang, {'days': p['days_to_ready']}), style: const TextStyle(fontSize: 16)),
    ]);
  }

  Widget prCard(Map<String, dynamic> p) {
    final x = pr;
    return card([
      hd(t('proposal', lang)),
      if (x == null)
        Text(rtxt ?? t('no_proposal', lang))
      else ...[
        Row(children: [
          const Icon(Icons.event, color: gr),
          const SizedBox(width: 8),
          Text(x['slot'] as String, style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold)),
        ]),
        const SizedBox(height: 6),
        Text(t('proposal_text', lang, {'plot': p['plot_id']})),
        const SizedBox(height: 12),
        Row(children: [
          Expanded(
            child: FilledButton(
              style: FilledButton.styleFrom(backgroundColor: sc[2], minimumSize: const Size.fromHeight(50)),
              onPressed: () => reply(true),
              child: Text(t('accept', lang), style: const TextStyle(fontSize: 17)),
            ),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: OutlinedButton(
              style: OutlinedButton.styleFrom(minimumSize: const Size.fromHeight(50)),
              onPressed: () => reply(false),
              child: Text(t('reject', lang), style: const TextStyle(fontSize: 17)),
            ),
          ),
        ]),
      ],
    ]);
  }

  Widget scCard() => card([
        hd(t('check', lang)),
        if (ph != null)
          ClipRRect(
            borderRadius: BorderRadius.circular(10),
            child: Image.file(ph!, height: 180, width: double.infinity, fit: BoxFit.cover),
          ),
        if (scn) ...[const SizedBox(height: 10), Text(t('sending', lang))],
        if (stxt != null) ...[const SizedBox(height: 10), Text(stxt!)],
        const SizedBox(height: 10),
        Text(t('take', lang)),
        const SizedBox(height: 8),
        Row(children: [
          Expanded(
            child: FilledButton.icon(
              onPressed: scn ? null : () => pick(ImageSource.camera),
              icon: const Icon(Icons.camera_alt),
              label: Text(t('camera', lang)),
            ),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: OutlinedButton.icon(
              onPressed: scn ? null : () => pick(ImageSource.gallery),
              icon: const Icon(Icons.photo_library),
              label: Text(t('gallery', lang)),
            ),
          ),
        ]),
      ]);

  Widget alCard() => card([
        hd(t('alerts', lang)),
        if (al.isEmpty) Text(t('no_alerts', lang)),
        for (final a in al.take(10))
          ListTile(
            contentPadding: EdgeInsets.zero,
            leading: const Icon(Icons.notifications_none),
            title: Text('${a[lang] ?? a['en']}'),
            subtitle: Text('${a['date']}'),
          ),
      ]);
}
