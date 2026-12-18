import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'alerts.dart';
import 'api.dart';
import 'dash.dart';
import 'pay.dart';
import 'reg.dart';
import 'tr.dart';

const g1 = Color(0xFF1F5E3B);
const bg = Color(0xFFF3F5F1);
const ink = Color(0xFF17221B);
const mu = Color(0xFF56635A);
const ln = Color(0xFFDCE3DC);

void main() => runApp(const App());

class App extends StatelessWidget {
  const App({super.key});

  @override
  Widget build(BuildContext context) {
    return ValueListenableBuilder(
      valueListenable: lang,
      builder: (_, __, ___) => MaterialApp(
        title: 'Cane Sync',
        debugShowCheckedModeBanner: false,
        theme: ThemeData(
          colorScheme: ColorScheme.fromSeed(seedColor: g1, primary: g1, surface: Colors.white),
          scaffoldBackgroundColor: bg,
          useMaterial3: true,
          cardTheme: const CardThemeData(
            color: Colors.white,
            elevation: 0,
            margin: EdgeInsets.zero,
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.all(Radius.circular(16)), side: BorderSide(color: ln)),
          ),
          filledButtonTheme: FilledButtonThemeData(
            style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(52), textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
          ),
          outlinedButtonTheme: OutlinedButtonThemeData(
            style: OutlinedButton.styleFrom(minimumSize: const Size.fromHeight(52), foregroundColor: ink, textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
          ),
          inputDecorationTheme: const InputDecorationTheme(
            filled: true,
            fillColor: Colors.white,
            border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))),
          ),
        ),
        home: const Root(),
      ),
    );
  }
}

class Root extends StatefulWidget {
  const Root({super.key});

  @override
  State<Root> createState() => _Root();
}

class _Root extends State<Root> {
  bool ld = true;
  bool reg = false;
  int fr = 0;
  String? er;

  @override
  void initState() {
    super.initState();
    go();
  }

  Future<void> go() async {
    setState(() {
      ld = true;
      er = null;
    });
    try {
      final p = await SharedPreferences.getInstance();
      final m = await Api.get('/me') as Map;
      fr = m['fr'] as int;
      lang.value = p.getString('lg') ?? (m['lang'] as String? ?? 'kn');
      reg = p.getBool('reg_$fr') ?? false;
      Live.start(fr);
    } catch (e) {
      er = '$e';
    }
    if (mounted) setState(() => ld = false);
  }

  Future<void> done() async {
    final p = await SharedPreferences.getInstance();
    await p.setBool('reg_$fr', true);
    setState(() => reg = true);
  }

  @override
  Widget build(BuildContext context) {
    if (ld) return const Scaffold(body: Center(child: CircularProgressIndicator()));
    if (er != null) {
      return Scaffold(
        body: Center(
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              Text(t('error'), style: const TextStyle(fontSize: 18)),
              const SizedBox(height: 8),
              Text(base, style: const TextStyle(color: mu)),
              const SizedBox(height: 16),
              FilledButton(onPressed: go, child: Text(t('retry'))),
            ]),
          ),
        ),
      );
    }
    if (!reg) return Reg(fr: fr, onDone: done);
    return Home(fr: fr);
  }
}

class Home extends StatefulWidget {
  final int fr;
  const Home({super.key, required this.fr});

  @override
  State<Home> createState() => _Home();
}

class _Home extends State<Home> {
  int i = 0;
  int un = 0;

  @override
  void initState() {
    super.initState();
    Live.tick.addListener(cnt);
    cnt();
  }

  @override
  void dispose() {
    Live.tick.removeListener(cnt);
    super.dispose();
  }

  Future<void> cnt() async {
    try {
      final a = await Api.get('/alerts', {'fr': '${widget.fr}'}) as List;
      if (mounted) setState(() => un = a.where((x) => x['seen'] == 0).length);
    } catch (_) {}
  }

  Future<void> addFarm() async {
    await Navigator.of(context).push(MaterialPageRoute(
      builder: (_) => Reg(fr: widget.fr, onDone: () async => Navigator.of(context).pop(), more: true),
    ));
    Live.tick.value++;
  }

  @override
  Widget build(BuildContext context) {
    final ps = [
      Dash(fr: widget.fr, onAdd: addFarm),
      Alerts(fr: widget.fr, onSeen: cnt),
      Pay(fr: widget.fr),
    ];
    return Scaffold(
      appBar: AppBar(
        backgroundColor: bg,
        title: Text(t('app'), style: const TextStyle(fontWeight: FontWeight.w700)),
        actions: [
          ValueListenableBuilder(
            valueListenable: Live.on,
            builder: (_, v, __) => Icon(Icons.circle, size: 10, color: v ? const Color(0xFF2E9E5B) : const Color(0xFFB9C4BB)),
          ),
          const SizedBox(width: 8),
          Padding(padding: const EdgeInsets.only(right: 12), child: LangSw(onPick: (_) => setState(() {}))),
        ],
      ),
      body: SafeArea(child: IndexedStack(index: i, children: ps)),
      bottomNavigationBar: NavigationBar(
        selectedIndex: i,
        backgroundColor: Colors.white,
        onDestinationSelected: (x) => setState(() => i = x),
        destinations: [
          NavigationDestination(icon: const Icon(Icons.home_outlined), selectedIcon: const Icon(Icons.home), label: t('dash')),
          NavigationDestination(
            icon: Badge(isLabelVisible: un > 0, label: Text('$un'), child: const Icon(Icons.notifications_none)),
            selectedIcon: const Icon(Icons.notifications),
            label: t('alerts'),
          ),
          NavigationDestination(icon: const Icon(Icons.credit_card), selectedIcon: const Icon(Icons.credit_card), label: t('pays')),
        ],
      ),
    );
  }
}

class LangSw extends StatelessWidget {
  final void Function(String) onPick;
  const LangSw({super.key, required this.onPick});

  @override
  Widget build(BuildContext context) {
    return SegmentedButton<String>(
      showSelectedIcon: false,
      style: const ButtonStyle(visualDensity: VisualDensity.compact),
      segments: [for (final e in lg.entries) ButtonSegment(value: e.key, label: Text(e.value))],
      selected: {lang.value},
      onSelectionChanged: (s) async {
        lang.value = s.first;
        final p = await SharedPreferences.getInstance();
        await p.setString('lg', s.first);
        onPick(s.first);
      },
    );
  }
}

Widget box(List<Widget> ch, {Color? c, Color? b}) => Card(
      color: c,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16), side: BorderSide(color: b ?? ln, width: b == null ? 1 : 2)),
      child: Padding(padding: const EdgeInsets.all(16), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: ch)),
    );

Widget hd(String s) => Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Text(s, style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w600, color: Color(0xFF3D4A41))),
    );
