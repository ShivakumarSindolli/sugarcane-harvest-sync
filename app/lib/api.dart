import 'dart:async';
import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import 'package:web_socket_channel/web_socket_channel.dart';

const base = String.fromEnvironment('API_BASE', defaultValue: 'http://10.0.2.2:5002');

class Api {
  static Uri u(String p, [Map<String, String>? q]) =>
      Uri.parse('${base.replaceAll(RegExp(r'/+$'), '')}/api$p').replace(queryParameters: q);

  static Future<dynamic> get(String p, [Map<String, String>? q]) async {
    final r = await http.get(u(p, q)).timeout(const Duration(seconds: 15));
    if (r.statusCode != 200) throw Exception(msg(r));
    return jsonDecode(utf8.decode(r.bodyBytes));
  }

  static Future<dynamic> post(String p, [Object? b]) async {
    final r = await http
        .post(u(p), headers: {'Content-Type': 'application/json'}, body: jsonEncode(b ?? {}))
        .timeout(const Duration(seconds: 30));
    if (r.statusCode != 200) throw Exception(msg(r));
    return jsonDecode(utf8.decode(r.bodyBytes));
  }

  static String msg(http.Response r) {
    try {
      return (jsonDecode(utf8.decode(r.bodyBytes)) as Map)['detail'].toString();
    } catch (_) {
      return 'Error ${r.statusCode}';
    }
  }
}

class Live {
  static final tick = ValueNotifier<int>(0);
  static final on = ValueNotifier<bool>(false);
  static WebSocketChannel? ch;
  static int fr = 0;

  static void start(int f) {
    fr = f;
    go();
  }

  static void go() {
    final w = base.replaceFirst(RegExp(r'^http'), 'ws').replaceAll(RegExp(r'/+$'), '');
    try {
      ch = WebSocketChannel.connect(Uri.parse('$w/ws'));
      on.value = true;
      ch!.stream.listen((m) {
        final x = jsonDecode(m as String) as Map;
        final fs = (x['f'] as List?) ?? [];
        if (fs.isEmpty || fs.contains(fr)) tick.value++;
      }, onDone: again, onError: (_) => again());
    } catch (_) {
      again();
    }
  }

  static void again() {
    on.value = false;
    Timer(const Duration(seconds: 3), go);
  }
}
