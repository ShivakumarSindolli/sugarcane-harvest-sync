import 'dart:async';
import 'dart:math' as m;

import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:geolocator/geolocator.dart';
import 'package:latlong2/latlong.dart';

import 'api.dart';
import 'main.dart';
import 'tr.dart';

class Reg extends StatefulWidget {
  final int fr;
  final Future<void> Function() onDone;
  final bool more;
  const Reg({super.key, required this.fr, required this.onDone, this.more = false});

  @override
  State<Reg> createState() => _Reg();
}

class Fd {
  final String id;
  final List<LatLng> pts;
  final double sc;
  final int? farm;
  Fd(this.id, this.pts, this.sc, this.farm);
}

double area(List<LatLng> p) {
  if (p.length < 3) return 0;
  final la0 = p.map((x) => x.latitude).reduce((a, b) => a + b) / p.length * m.pi / 180;
  const k = 111320.0;
  var a = 0.0;
  for (var i = 0; i < p.length; i++) {
    final j = (i + 1) % p.length;
    final x1 = p[i].longitude * k * m.cos(la0), y1 = p[i].latitude * k;
    final x2 = p[j].longitude * k * m.cos(la0), y2 = p[j].latitude * k;
    a += x1 * y2 - x2 * y1;
  }
  return (a.abs() / 2 / 10000 * 100).round() / 100;
}

bool inside(LatLng q, List<LatLng> p) {
  var c = false;
  for (var i = 0, j = p.length - 1; i < p.length; j = i++) {
    final a = p[i], b = p[j];
    if ((a.latitude > q.latitude) != (b.latitude > q.latitude) &&
        q.longitude < (b.longitude - a.longitude) * (q.latitude - a.latitude) / (b.latitude - a.latitude) + a.longitude) {
      c = !c;
    }
  }
  return c;
}

class _Reg extends State<Reg> {
  int st = 0;
  final mc = MapController();
  List<Fd> fs = [];
  Fd? sel;
  bool dw = false;
  List<LatLng> pts = [];
  Timer? tm;
  bool far = false;
  final fk = GlobalKey<FormState>();
  final c1 = TextEditingController();
  final c2 = TextEditingController();
  final c3 = TextEditingController();
  final c4 = TextEditingController();
  final c5 = TextEditingController();
  String? vr;
  String pt = 'plant';
  String ir = 'canal';
  DateTime? pd;
  int? ml;
  List<String> vs = [];
  List<Map> ms = [];
  bool bz = false;
  String? er;

  @override
  void initState() {
    super.initState();
    if (widget.more) st = 1;
    ld();
  }

  Future<void> ld() async {
    try {
      final c = await Api.get('/cfg') as Map;
      final x = await Api.get('/mills', {'fr': '${widget.fr}'}) as Map;
      final f = await Api.get('/farmer/${widget.fr}') as Map;
      setState(() {
        vs = List<String>.from(c['vars']);
        ms = List<Map>.from(x['mills']);
        ml = ms.isNotEmpty ? ms.first['id'] as int : null;
        c1.text = (f['farmer']['name'] ?? '') as String;
        c3.text = (f['farmer']['village'] ?? '') as String;
      });
    } catch (_) {}
  }

  List<LatLng> ring(Map g) {
    final List r = g['type'] == 'Polygon' ? g['coordinates'][0] : g['coordinates'][0][0];
    return [for (final p in r) LatLng((p[1] as num).toDouble(), (p[0] as num).toDouble())];
  }

  void moved(MapCamera c, bool _) {
    tm?.cancel();
    tm = Timer(const Duration(milliseconds: 400), () => pull(c));
  }

  Future<void> pull(MapCamera c) async {
    if (c.zoom < 14) {
      setState(() {
        far = true;
        fs = [];
      });
      return;
    }
    final b = c.visibleBounds;
    try {
      final g = await Api.get('/fields', {'b': '${b.south},${b.west},${b.north},${b.east}', 'reg': '1', 'lim': '1500'}) as Map;
      setState(() {
        far = false;
        fs = [for (final f in g['features'] as List) Fd(f['properties']['id'], ring(f['geometry']), ((f['properties']['score'] ?? 0) as num).toDouble(), f['properties']['farm'] as int?)];
      });
    } catch (_) {}
  }

  void tap(TapPosition _, LatLng p) {
    if (dw) {
      setState(() => pts.add(p));
      return;
    }
    for (final f in fs) {
      if (inside(p, f.pts)) {
        setState(() => sel = f);
        return;
      }
    }
  }

  Future<void> here() async {
    try {
      var pm = await Geolocator.checkPermission();
      if (pm == LocationPermission.denied) pm = await Geolocator.requestPermission();
      if (pm == LocationPermission.denied || pm == LocationPermission.deniedForever) return;
      final p = await Geolocator.getCurrentPosition();
      mc.move(LatLng(p.latitude, p.longitude), 16);
    } catch (_) {}
  }

  List<LatLng> get shp => dw ? pts : (sel?.pts ?? []);

  Widget bar(int n) => Row(children: [
        for (var i = 0; i < 3; i++)
          Expanded(child: Container(height: 4, margin: const EdgeInsets.symmetric(horizontal: 3), decoration: BoxDecoration(color: i < n ? g1 : ln, borderRadius: BorderRadius.circular(2)))),
      ]);

  Widget s0() => Padding(
        padding: const EdgeInsets.fromLTRB(24, 32, 24, 24),
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          Text(t('step', {'a': 1, 'b': 3}), style: const TextStyle(color: mu, fontWeight: FontWeight.w600)),
          const SizedBox(height: 8),
          bar(1),
          const SizedBox(height: 28),
          Text(t('pick_lang'), style: const TextStyle(fontSize: 28, fontWeight: FontWeight.w700)),
          const SizedBox(height: 24),
          for (final e in {'kn': 'ಕನ್ನಡ · Kannada', 'en': 'English', 'hi': 'हिन्दी · Hindi'}.entries)
            Padding(
              padding: const EdgeInsets.only(bottom: 12),
              child: InkWell(
                borderRadius: BorderRadius.circular(16),
                onTap: () => setState(() => lang.value = e.key),
                child: Container(
                  constraints: const BoxConstraints(minHeight: 72),
                  padding: const EdgeInsets.symmetric(horizontal: 20),
                  decoration: BoxDecoration(
                    color: lang.value == e.key ? const Color(0xFFE3EFE6) : Colors.white,
                    borderRadius: BorderRadius.circular(16),
                    border: Border.all(color: lang.value == e.key ? g1 : ln, width: lang.value == e.key ? 2 : 1),
                  ),
                  child: Row(children: [
                    Expanded(child: Text(e.value, style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w700))),
                    Icon(lang.value == e.key ? Icons.check_circle : Icons.radio_button_unchecked, color: lang.value == e.key ? g1 : mu),
                  ]),
                ),
              ),
            ),
          Text(t('lang_later'), style: const TextStyle(color: mu)),
          const Spacer(),
          FilledButton(onPressed: () => setState(() => st = 1), child: Text(t('next'))),
        ]),
      );

  Widget s1() {
    final s = shp;
    final ok = s.length >= 3;
    return Column(children: [
      Padding(
        padding: const EdgeInsets.fromLTRB(16, 12, 16, 8),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            IconButton(onPressed: () => widget.more ? Navigator.of(context).pop() : setState(() => st = 0), icon: const Icon(Icons.arrow_back)),
            Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(t('step', {'a': 2, 'b': 3}), style: const TextStyle(color: mu, fontSize: 13)),
              Text(t('mark'), style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w700)),
            ]),
          ]),
          const SizedBox(height: 6),
          bar(2),
        ]),
      ),
      Expanded(
        child: Stack(children: [
          FlutterMap(
            mapController: mc,
            options: MapOptions(initialCenter: const LatLng(16.17, 74.88), initialZoom: 12, onTap: tap, onPositionChanged: moved),
            children: [
              TileLayer(urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png', userAgentPackageName: 'in.canesync.app'),
              PolygonLayer(polygons: [
                for (final f in fs)
                  Polygon(
                    points: f.pts,
                    color: (f.farm != null ? const Color(0xFF9FB6CF) : const Color(0xFFCFDDC6)).withValues(alpha: 0.5),
                    borderColor: const Color(0xFF6F8A70),
                    borderStrokeWidth: 1,
                  ),
                if (ok) Polygon(points: s, color: g1.withValues(alpha: 0.35), borderColor: g1, borderStrokeWidth: 3),
              ]),
              if (dw) MarkerLayer(markers: [for (final p in pts) Marker(point: p, width: 14, height: 14, child: Container(decoration: BoxDecoration(color: g1, shape: BoxShape.circle, border: Border.all(color: Colors.white, width: 2))))]),
              const RichAttributionWidget(attributions: [TextSourceAttribution('OpenStreetMap contributors')]),
            ],
          ),
          Positioned(
            top: 12,
            left: 12,
            right: 12,
            child: Wrap(spacing: 8, runSpacing: 8, children: [
              ActionChip(avatar: const Icon(Icons.my_location, size: 18, color: g1), label: Text(t('my_loc')), onPressed: here, backgroundColor: Colors.white),
              ActionChip(
                avatar: Icon(dw ? Icons.check : Icons.edit, size: 18, color: g1),
                label: Text(dw ? t('draw_done') : t('draw')),
                backgroundColor: Colors.white,
                onPressed: () => setState(() {
                  if (dw) {
                    dw = pts.length < 3 ? false : true;
                    if (pts.length >= 3) {
                      sel = Fd('', List.of(pts), 0, null);
                      dw = false;
                    }
                  } else {
                    dw = true;
                    pts = [];
                    sel = null;
                  }
                }),
              ),
              if (dw && pts.isNotEmpty) ActionChip(avatar: const Icon(Icons.undo, size: 18, color: g1), label: Text(t('draw_undo')), backgroundColor: Colors.white, onPressed: () => setState(() => pts.removeLast())),
            ]),
          ),
          Positioned(
            left: 12,
            bottom: 12,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
              decoration: BoxDecoration(color: Colors.white.withValues(alpha: 0.92), borderRadius: BorderRadius.circular(8)),
              child: Text(dw ? t('tap_points') : (far ? t('zoom_more') : t('tap_field')), style: const TextStyle(fontSize: 12)),
            ),
          ),
        ]),
      ),
      Container(
        color: Colors.white,
        padding: const EdgeInsets.fromLTRB(20, 16, 20, 20),
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          if (ok) ...[
            Text(t('sel_field'), style: const TextStyle(color: mu, fontSize: 13)),
            Text('${area(s)} ha', style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
            Text(t('area_note'), style: const TextStyle(color: mu, fontSize: 13)),
            const SizedBox(height: 12),
          ],
          FilledButton(onPressed: ok && !dw ? () => setState(() => st = 2) : null, child: Text(t('this_farm'))),
        ]),
      ),
    ]);
  }

  InputDecoration dc(String k) => InputDecoration(labelText: t(k));

  String? need(String? v) => (v == null || v.trim().isEmpty) ? t('need') : null;

  Future<void> save() async {
    if (!fk.currentState!.validate() || pd == null || vr == null) {
      setState(() => er = t('need'));
      return;
    }
    final s = shp;
    final r = [for (final p in s) [p.longitude, p.latitude]];
    r.add(r.first);
    setState(() {
      bz = true;
      er = null;
    });
    try {
      await Api.post('/farms', {
        'fr': widget.fr,
        'fname': c1.text.trim(),
        'name': c2.text.trim(),
        'village': c3.text.trim(),
        'survey': c4.text.trim(),
        'crop': 'Sugarcane',
        'variety': vr,
        'ptype': pt,
        'pdate': pd!.toIso8601String().substring(0, 10),
        'irr': ir,
        'yld': double.tryParse(c5.text.trim()),
        'mill': ml,
        'geo': {'type': 'Polygon', 'coordinates': [r]},
        'field': sel?.id.isEmpty ?? true ? null : sel!.id,
        'lang': lang.value,
      });
      await widget.onDone();
    } catch (e) {
      setState(() => er = '$e');
    }
    if (mounted) setState(() => bz = false);
  }

  Widget s2() => Form(
        key: fk,
        child: ListView(padding: const EdgeInsets.all(20), children: [
          Row(children: [
            IconButton(onPressed: () => setState(() => st = 1), icon: const Icon(Icons.arrow_back)),
            Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(t('step', {'a': 3, 'b': 3}), style: const TextStyle(color: mu, fontSize: 13)),
              Text(t('details'), style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w700)),
            ]),
          ]),
          const SizedBox(height: 6),
          bar(3),
          const SizedBox(height: 16),
          box([
            Text('${area(shp)} ha', style: const TextStyle(fontWeight: FontWeight.w600)),
            TextButton(onPressed: () => setState(() => st = 1), child: Text(t('mark'))),
          ]),
          const SizedBox(height: 16),
          TextFormField(controller: c1, decoration: dc('f_name'), validator: need),
          const SizedBox(height: 12),
          TextFormField(controller: c2, decoration: dc('farm_name'), validator: need),
          const SizedBox(height: 12),
          Row(children: [
            Expanded(child: TextFormField(controller: c3, decoration: dc('village'), validator: need)),
            const SizedBox(width: 12),
            Expanded(child: TextFormField(controller: c4, decoration: dc('survey'))),
          ]),
          const SizedBox(height: 12),
          InputDecorator(decoration: dc('crop'), child: Text(t('cane'))),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            value: vr,
            decoration: dc('variety'),
            items: [for (final v in vs) DropdownMenuItem(value: v, child: Text(v))],
            onChanged: (v) => setState(() => vr = v),
            validator: need,
          ),
          const SizedBox(height: 12),
          Text(t('ptype'), style: const TextStyle(fontWeight: FontWeight.w600)),
          const SizedBox(height: 6),
          SegmentedButton<String>(
            segments: [ButtonSegment(value: 'plant', label: Text(t('plant'))), ButtonSegment(value: 'ratoon', label: Text(t('ratoon')))],
            selected: {pt},
            onSelectionChanged: (s) => setState(() => pt = s.first),
          ),
          const SizedBox(height: 12),
          InkWell(
            onTap: () async {
              final n = DateTime.now();
              final d = await showDatePicker(context: context, firstDate: DateTime(n.year - 3), lastDate: n, initialDate: pd ?? DateTime(n.year, n.month - 10, 1));
              if (d != null) setState(() => pd = d);
            },
            child: InputDecorator(decoration: dc('pdate'), child: Text(pd == null ? '—' : '${dd(pd!.toIso8601String())} ${pd!.year}')),
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            value: ir,
            decoration: dc('irr'),
            items: [for (final k in ['canal', 'bore', 'rainfed']) DropdownMenuItem(value: k, child: Text(t(k)))],
            onChanged: (v) => setState(() => ir = v ?? 'canal'),
          ),
          const SizedBox(height: 12),
          TextFormField(controller: c5, decoration: dc('yld'), keyboardType: TextInputType.number),
          const SizedBox(height: 12),
          DropdownButtonFormField<int>(
            value: ml,
            decoration: dc('mill'),
            items: [for (final x in ms) DropdownMenuItem(value: x['id'] as int, child: Text(x['name'] as String))],
            onChanged: (v) => setState(() => ml = v),
          ),
          const SizedBox(height: 12),
          Text(t('reg_note'), style: const TextStyle(color: mu)),
          if (er != null) Padding(padding: const EdgeInsets.only(top: 8), child: Text(er!, style: const TextStyle(color: Color(0xFF9A3B1F)))),
          const SizedBox(height: 16),
          FilledButton(onPressed: bz ? null : save, child: bz ? const SizedBox(width: 22, height: 22, child: CircularProgressIndicator(strokeWidth: 2)) : Text(t('register'))),
        ]),
      );

  @override
  Widget build(BuildContext context) {
    return Scaffold(body: SafeArea(child: [s0, s1, s2][st]()));
  }
}
