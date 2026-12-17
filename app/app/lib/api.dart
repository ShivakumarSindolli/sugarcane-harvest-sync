import 'dart:convert';
import 'dart:io';

import 'package:http/http.dart' as http;

class Api {
  String b;
  Api([this.b = const String.fromEnvironment('API_BASE', defaultValue: 'http://10.0.2.2:8000')]);

  Uri _u(String p) => Uri.parse('${b.replaceAll(RegExp(r'/+$'), '')}$p');

  Future<dynamic> _get(String p) async {
    final r = await http.get(_u(p)).timeout(const Duration(seconds: 10));
    if (r.statusCode != 200) throw HttpException('GET $p: ${r.statusCode}');
    return jsonDecode(utf8.decode(r.bodyBytes));
  }

  Future<Map<String, dynamic>> farmer(String id) async =>
      (await _get('/farmers/${id.isEmpty ? 'demo' : id}')) as Map<String, dynamic>;

  Future<List<dynamic>> alerts(String fid) async =>
      (await _get('/alerts?farmer=${Uri.encodeQueryComponent(fid)}')) as List<dynamic>;

  Future<void> respond(int pid, bool ok) async {
    final r = await http.post(
      _u('/proposals/$pid/respond'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'accept': ok}),
    );
    if (r.statusCode != 200) throw HttpException('respond: ${r.statusCode}');
  }

  Future<int> grievance(String fid, String pid, String cat, String txt) async {
    final r = await http.post(
      _u('/grievances'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'farmer_id': fid, 'plot_id': pid, 'category': cat, 'text': txt}),
    );
    if (r.statusCode != 200) throw HttpException('grievance: ${r.statusCode}');
    return (jsonDecode(r.body) as Map<String, dynamic>)['id'] as int;
  }

  Future<Map<String, dynamic>> scan(String p, String pid) async {
    final req = http.MultipartRequest('POST', _u('/scan'))
      ..fields['plot_id'] = pid
      ..files.add(await http.MultipartFile.fromPath('photo', p));
    final r = await http.Response.fromStream(await req.send());
    if (r.statusCode != 200) throw HttpException('scan: ${r.statusCode}');
    return jsonDecode(utf8.decode(r.bodyBytes)) as Map<String, dynamic>;
  }
}
