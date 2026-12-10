import 'dart:async';
import 'dart:convert';
import 'dart:math';
import 'dart:typed_data';

import 'package:http/http.dart' as http;

import 'screens/patient_info_screen.dart';
import 'screens/profile_screen.dart';
import 'screens/result_screen.dart';

class ApiException implements Exception {
  const ApiException(this.message);

  final String message;

  @override
  String toString() => message;
}

class ApiService {
  static const _base = String.fromEnvironment(
    'ANEMOSCAN_API_URL',
    defaultValue: 'http://10.174.168.210:5000',
  );

  final _client = http.Client();
  String? _token;

  Uri _url(String path) => Uri.parse('$_base$path');
  Map<String, String> get _headers => {
    if (_token case final token?) 'Authorization': 'Bearer $token',
  };

  Future<Map<String, dynamic>> _send(http.BaseRequest request) async {
    request.headers.addAll(_headers);
    try {
      final response = await _client
          .send(request)
          .then(http.Response.fromStream)
          .timeout(const Duration(seconds: 65));
      final parsed = jsonDecode(utf8.decode(response.bodyBytes));
      if (parsed is! Map<String, dynamic>) {
        throw const ApiException('The server returned an unexpected response.');
      }
      if (response.statusCode < 200 || response.statusCode >= 300) {
        throw ApiException(parsed['error'] as String? ?? 'Request failed.');
      }
      return parsed;
    } on TimeoutException {
      throw const ApiException('The server took too long. Please try again.');
    } on http.ClientException {
      throw const ApiException('Could not connect to the AnemoScan server.');
    } on FormatException {
      throw const ApiException('The server returned an unexpected response.');
    }
  }

  Future<Map<String, dynamic>> _json(
      String method,
      String path, [
        Map<String, Object?>? body,
      ]) {
    final request = http.Request(method, _url(path));
    if (body != null) {
      request.headers['Content-Type'] = 'application/json';
      request.body = jsonEncode(body);
    }
    return _send(request);
  }

  DemoProfile _profile(Map<String, dynamic> json) =>
      DemoProfile(json['name'] as String, json['email'] as String);

  Future<DemoProfile> authenticate(
      String email,
      String password, {
        String? name,
      }) async {
    final result = await _json('POST', name == null ? '/login' : '/signup', {
      'email': email,
      'password': password,
      if (name != null) 'name': name,
    });
    final profile = _profile(result['user'] as Map<String, dynamic>);
    _token = result['token'] as String;
    return profile;
  }

  Future<DemoProfile> saveProfile(DemoProfile profile) async => _profile(
    await _json('PUT', '/profile', {
      'name': profile.name,
      'email': profile.email,
    }),
  );

  Future<List<ScanRecord>> history() async {
    final result = await _json('GET', '/scans');
    return (result['scans'] as List<dynamic>)
        .map((value) => ScanRecord.fromJson(value as Map<String, dynamic>))
        .toList();
  }

  Future<int> clearHistory() async {
    final result = await _json('DELETE', '/scans');
    return result['photos_pending_deletion'] as int? ?? 0;
  }

  Future<Uint8List> loadPhoto(int scanId, {ScanType? type}) async {
    try {
      final response = await _client
          .get(
        _url(
          '/scans/$scanId/photo',
        ).replace(queryParameters: {if (type != null) 'type': type.name}),
        headers: _headers,
      )
          .timeout(const Duration(seconds: 20));
      if (response.statusCode != 200) {
        final message = jsonDecode(utf8.decode(response.bodyBytes));
        if (message is Map<String, dynamic> && message['error'] is String) {
          throw ApiException(message['error'] as String);
        }
        throw ApiException(
          'Could not load the saved photo (HTTP ${response.statusCode}).',
        );
      }
      if (response.headers['content-type']?.split(';').first != 'image/jpeg') {
        throw const ApiException('The server did not return a saved photo.');
      }
      return response.bodyBytes;
    } on FormatException {
      throw const ApiException(
        'The photo server returned an unexpected response.',
      );
    } on TimeoutException {
      throw const ApiException('The photo took too long to load.');
    } on http.ClientException {
      throw const ApiException('Could not connect to the AnemoScan server.');
    }
  }

  Future<void> signOut() async {
    try {
      await _json('POST', '/logout');
    } finally {
      _token = null;
    }
  }

  Future<ScanRecord> submitScan(
      ScanType type,
      Uint8List photo,
      Uint8List secondaryPhoto,
      PatientDetails patient,
      String submissionId,
      String qualityStatus,
      ) async {
    final request = http.MultipartRequest('POST', _url('/scans'))
      ..fields.addAll({
        'submission_id': submissionId,
        'type': type.name,
        'age': patient.age.toString(),
        'gender': patient.gender,
        'symptoms': patient.symptoms,
        'notes': patient.notes,
        'quality_status': qualityStatus,
      })
      ..files.addAll([
        http.MultipartFile.fromBytes('photo', photo, filename: 'primary.jpg'),
        http.MultipartFile.fromBytes(
          'secondary_photo',
          secondaryPhoto,
          filename: 'secondary.jpg',
        ),
      ]);
    return ScanRecord.fromJson(await _send(request));
  }

  static String newSubmissionId() {
    final random = Random.secure();
    final bytes = List<int>.generate(16, (_) => random.nextInt(256));
    bytes[6] = (bytes[6] & 0x0f) | 0x40;
    bytes[8] = (bytes[8] & 0x3f) | 0x80;
    final hex = bytes
        .map((byte) => byte.toRadixString(16).padLeft(2, '0'))
        .join();
    return [
      hex.substring(0, 8),
      hex.substring(8, 12),
      hex.substring(12, 16),
      hex.substring(16, 20),
      hex.substring(20),
    ].join('-');
  }

  void close() => _client.close();
}
