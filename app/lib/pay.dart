import 'package:flutter/material.dart';
import 'package:razorpay_flutter/razorpay_flutter.dart';

import 'api.dart';
import 'main.dart';
import 'tr.dart';

class Pay extends StatefulWidget {
  final int fr;
  const Pay({super.key, required this.fr});

  @override
  State<Pay> createState() => _Pay();
}

class _Pay extends State<Pay> {
  Map? ml;
  Map? fd;
  bool bz = false;
  String? oid;
  late final Razorpay rz;

  @override
  void initState() {
    super.initState();
    rz = Razorpay();
    rz.on(Razorpay.EVENT_PAYMENT_SUCCESS, ok);
    rz.on(Razorpay.EVENT_PAYMENT_ERROR, bad);
    Live.tick.addListener(ld);
    lang.addListener(rf);
    ld();
  }

  @override
  void dispose() {
    rz.clear();
    Live.tick.removeListener(ld);
    lang.removeListener(rf);
    super.dispose();
  }

  void rf() => setState(() {});

  Future<void> ld() async {
    try {
      final a = await Api.get('/mills', {'fr': '${widget.fr}'}) as Map;
      final b = await Api.get('/farmer/${widget.fr}') as Map;
      if (mounted) {
        setState(() {
          ml = a;
          fd = b;
        });
      }
    } catch (_) {}
  }

  void msg(String s) => ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(s)));

  Future<void> join(Map m) async {
    setState(() => bz = true);
    try {
      final o = await Api.post('/pay/order', {'fr': widget.fr, 'mill': m['id']}) as Map;
      oid = o['order'] as String;
      rz.open({
        'key': o['key'],
        'order_id': o['order'],
        'amount': o['amount'],
        'currency': o['currency'],
        'name': o['name'],
        'description': t('your_mem'),
      });
    } catch (e) {
      msg('$e');
      setState(() => bz = false);
    }
  }

  Future<void> ok(PaymentSuccessResponse r) async {
    try {
      await Api.post('/pay/verify', {'order': r.orderId ?? oid, 'pid': r.paymentId, 'sig': r.signature});
      await ld();
    } catch (e) {
      msg('$e');
    }
    if (mounted) setState(() => bz = false);
  }

  void bad(PaymentFailureResponse r) {
    msg('${t('pay_fail')}: ${r.message ?? ''}');
    setState(() => bz = false);
  }

  Widget chip(String s, Color c, Color b) => Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 3),
        decoration: BoxDecoration(color: b, borderRadius: BorderRadius.circular(10)),
        child: Text(s, style: TextStyle(fontSize: 12, fontWeight: FontWeight.w700, color: c)),
      );

  @override
  Widget build(BuildContext context) {
    if (ml == null || fd == null) return const Center(child: CircularProgressIndicator());
    final ms = List<Map>.from(ml!['mills']);
    final mine = ms.where((m) => m['mem'] != null && m['mem']['st'] == 'member').toList();
    final td = fd!['today'] as String;
    return RefreshIndicator(
      onRefresh: ld,
      child: ListView(padding: const EdgeInsets.all(16), children: [
        Text(t('pays'), style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w700)),
        const SizedBox(height: 14),
        if (mine.isEmpty) box([Text(t('no_mem'), style: const TextStyle(color: mu))]),
        for (final m in mine)
          Padding(
            padding: const EdgeInsets.only(bottom: 10),
            child: box([
              Row(children: [
                Expanded(child: Text(t('your_mem'), style: const TextStyle(color: Color(0xFFCFE3D5), fontWeight: FontWeight.w600))),
                chip('✓ ${t('member')}', g1, Colors.white),
              ]),
              const SizedBox(height: 8),
              Text('${m['name']}', style: const TextStyle(color: Colors.white, fontSize: 22, fontWeight: FontWeight.w700)),
              const SizedBox(height: 4),
              Text(t('mem_since', {'d': dd(m['mem']['paid']), 'a': rs(m['mem']['fee'] as num?)}), style: const TextStyle(color: Color(0xFFE3EFE6))),
              Text(t('receipt', {'r': m['mem']['rcpt']}), style: const TextStyle(color: Color(0xFFE3EFE6), fontSize: 12)),
            ], c: g1, b: g1),
          ),
        const SizedBox(height: 8),
        Text(t('factories'), style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
        const SizedBox(height: 10),
        for (final m in ms)
          Padding(
            padding: const EdgeInsets.only(bottom: 10),
            child: box([
              Row(children: [
                const CircleAvatar(radius: 22, backgroundColor: Color(0xFFE3EFE6), child: Icon(Icons.factory_outlined, color: g1)),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text('${m['name']}', style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
                    if (m['km'] != null) Text(t('km_away', {'k': m['km']}), style: const TextStyle(color: mu, fontSize: 13)),
                  ]),
                ),
                Text('₹${rs(m['fee'] as num?)}', style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w700)),
              ]),
              const SizedBox(height: 12),
              if (m['mem'] != null && m['mem']['st'] == 'member')
                OutlinedButton(onPressed: null, child: Text(t('is_member')))
              else
                FilledButton(onPressed: bz || ml!['pay_on'] != true ? null : () => join(m), child: Text(t('pay_join', {'a': rs(m['fee'] as num?)}))),
              if (ml!['pay_on'] != true && !(m['mem'] != null && m['mem']['st'] == 'member'))
                Padding(padding: const EdgeInsets.only(top: 6), child: Text(t('pay_off'), style: const TextStyle(color: mu, fontSize: 12))),
            ]),
          ),
        Text(t('pay_note'), style: const TextStyle(color: mu, fontSize: 13)),
        const SizedBox(height: 18),
        Text(t('cane_pays'), style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
        const SizedBox(height: 10),
        for (final u in fd!['upcoming'] as List)
          Padding(
            padding: const EdgeInsets.only(bottom: 10),
            child: box([
              Row(children: [Expanded(child: Text('${u['farm_name']}', style: const TextStyle(fontWeight: FontWeight.w700))), chip(t('p_sched'), const Color(0xFF7A5200), const Color(0xFFFFF4DB))]),
              const SizedBox(height: 4),
              Text(t('up_line', {'d': dd(u['d']), 't': rs(u['t'] as num?)})),
              Text(t('est_amt', {'a': rs(u['amt'] as num?), 'n': u['due_days']})),
            ]),
          ),
        for (final p in fd!['pays'] as List)
          Padding(
            padding: const EdgeInsets.only(bottom: 10),
            child: box([
              Row(children: [
                Expanded(child: Text('${p['farm_name']}', style: const TextStyle(fontWeight: FontWeight.w700))),
                p['paid'] != null
                    ? chip(t('p_paid'), g1, const Color(0xFFE3EFE6))
                    : ((p['due'] as String).compareTo(td) < 0 ? chip(t('p_over'), const Color(0xFF9A3B1F), const Color(0xFFFBEDE6)) : chip(t('p_due'), const Color(0xFF7A5200), const Color(0xFFFFF4DB))),
              ]),
              const SizedBox(height: 4),
              Text(t('wb_line', {'d': dd(p['wd']), 't': p['t']})),
              Text(p['paid'] != null ? t('amt_paid', {'a': rs(p['amt'] as num?), 'd': dd(p['paid'])}) : t('amt_line', {'a': rs(p['amt'] as num?), 'd': dd(p['due'])})),
            ]),
          ),
        if ((fd!['upcoming'] as List).isEmpty && (fd!['pays'] as List).isEmpty) Text(t('no_pays'), style: const TextStyle(color: mu)),
      ]),
    );
  }
}
