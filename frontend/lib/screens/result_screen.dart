import 'dart:typed_data';

import 'package:flutter/material.dart';

import 'patient_info_screen.dart';

class ResultScreen extends StatelessWidget {
  const ResultScreen({
    super.key,
    required this.record,
    required this.loadPhoto,
  });
  final ScanRecord record;
  final Future<Uint8List> Function(int, {ScanType? type}) loadPhoto;

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Scan result')),
    body: _PageBody(
      children: [
        _Heading(switch (record.groqOutput) {
          'Anemic' => 'Anemic',
          'Normal' => 'Normal',
          'Inconclusive' => 'Please retake the photos',
          _ => 'No result for this scan',
        }, ''),
        const SizedBox(height: 24),
        const SizedBox(height: 16),
        for (final type in record.savedPhotoTypes) ...[
          _Panel(
            child: _SavedPhoto(
              key: ValueKey(type),
              label: type.label,
              load: () => loadPhoto(record.id, type: type),
            ),
          ),
          const SizedBox(height: 16),
        ],
        _Panel(
          child: ListTile(
            contentPadding: EdgeInsets.zero,
            title: const Text('Patient details'),
            subtitle: Text(
              'Age: ${record.patient.age} · Gender: ${record.patient.gender}\n'
                  'Symptoms: ${record.patient.symptoms}'
                  '${record.patient.notes.isEmpty ? '' : '\nRelevant history: ${record.patient.notes}'}',
            ),
          ),
        ),
        const SizedBox(height: 16),
        if (record.healthGuidance case final guidance?) ...[
          _Panel(
            child: ListTile(
              contentPadding: EdgeInsets.zero,
              title: const Text('Health guidance'),
              subtitle: Text(guidance),
            ),
          ),
          const SizedBox(height: 16),
        ],
        const SizedBox(height: 20),
        FilledButton(
          onPressed: () => Navigator.of(context).pop(),
          child: const Text('Done'),
        ),
      ],
    ),
  );
}

class _SavedPhoto extends StatefulWidget {
  const _SavedPhoto({super.key, required this.load, required this.label});

  final Future<Uint8List> Function() load;
  final String label;

  @override
  State<_SavedPhoto> createState() => _SavedPhotoState();
}

class _SavedPhotoState extends State<_SavedPhoto> {
  Future<MemoryImage>? _pending;
  MemoryImage? _image;

  Future<MemoryImage> _load() async {
    final image = MemoryImage(await widget.load());
    if (mounted) _image = image;
    return image;
  }

  void _start() {
    _image?.evict();
    _image = null;
    final pending = _load();
    setState(() {
      _pending = pending;
    });
  }

  @override
  void dispose() {
    _image?.evict();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => FutureBuilder<MemoryImage>(
    future: _pending,
    builder: (context, snapshot) {
      if (_pending == null) {
        return OutlinedButton.icon(
          onPressed: _start,
          icon: const Icon(Icons.photo_outlined),
          label: Text('Show ${widget.label} photo'),
        );
      }
      if (snapshot.connectionState == ConnectionState.waiting) {
        return const Column(
          children: [
            LinearProgressIndicator(),
            SizedBox(height: 10),
            Text('Loading saved photo…'),
          ],
        );
      }
      if (snapshot.hasError) {
        return Column(
          children: [
            Text(snapshot.error.toString()),
            TextButton(onPressed: _start, child: const Text('Try again')),
          ],
        );
      }
      return Image(
        image: snapshot.requireData,
        height: 260,
        fit: BoxFit.contain,
        semanticLabel: '${widget.label} photo',
        errorBuilder: (context, error, stack) => Column(
          children: [
            const Text('The saved photo could not be displayed.'),
            TextButton(onPressed: _start, child: const Text('Try again')),
          ],
        ),
      );
    },
  );
}

enum ScanType {
  nailBed('Nail Bed'),
  conjunctiva('Conjunctiva');

  const ScanType(this.label);
  final String label;
}

class ScanRecord {
  const ScanRecord({
    required this.id,
    required this.type,
    required this.createdAt,
    required this.patient,
    required this.classification,
    required this.confidence,
    required this.recommendations,
    required this.hasPhoto,
    this.hasSecondaryPhoto = false,
    this.visualFindingCode,
    this.photoConfidence,
    this.healthGuidance,
  });

  factory ScanRecord.fromJson(Map<String, dynamic> json) => ScanRecord(
    id: json['id'] as int,
    hasPhoto: json['has_photo'] == true,
    hasSecondaryPhoto: json['has_secondary_photo'] == true,
    type: ScanType.values.byName(json['type'] as String),
    createdAt: DateTime.parse(json['created_at'] as String).toLocal(),
    patient: (
    age: json['age'] as int,
    gender: json['gender'] as String,
    symptoms: json['symptoms'] as String,
    notes: json['notes'] as String,
    ),
    classification: json['classification'] as String?,
    confidence: (json['confidence'] as num?)?.toDouble(),
    recommendations: _photoGuidance(json['quality_status'] as String?),
    visualFindingCode: _visualFindingCode(json['quality_status'] as String?),
    photoConfidence: _photoConfidence(json['quality_status'] as String?),
    healthGuidance: _healthGuidance(json['quality_status'] as String?),
  );

  final int id;
  final bool hasPhoto;
  final bool hasSecondaryPhoto;

  Iterable<ScanType> get savedPhotoTypes sync* {
    if (hasPhoto) yield type;
    if (hasSecondaryPhoto) {
      yield type == ScanType.nailBed ? ScanType.conjunctiva : ScanType.nailBed;
    }
  }

  final ScanType type;
  final DateTime createdAt;
  final PatientDetails patient;
  final String? classification;
  final double? confidence;
  final List<String> recommendations;
  final String? visualFindingCode;
  final int? photoConfidence;
  final String? healthGuidance;

  String? get groqOutput => switch (visualFindingCode) {
    'a' => 'Anemic',
    'z' => 'Normal',
    'x' => 'Inconclusive',
    _ => null,
  };

  String? get visualFinding => switch (visualFindingCode) {
    'p' => 'Possible pallor visible',
    'n' => 'No clear pallor visible',
    'u' => 'Inconclusive',
    _ => null,
  };

  String get nextStep => switch (visualFindingCode) {
    'p' =>
    'If you are concerned about anemia, ask a healthcare professional about a hemoglobin blood test.',
    'n' =>
    'No clear pallor on a photo cannot rule out anemia. If symptoms persist, ask about a hemoglobin blood test.',
    'u' =>
    'Follow the photo recommendations above and retake unclear images before reviewing them again.',
    _ => 'An anemia assessment requires a hemoglobin measurement.',
  };

  String get classificationLabel => switch (classification) {
    'anemia_flagged' => 'Anemia flag raised',
    'anemia_not_flagged' => 'No anemia flag raised',
    'inconclusive' => 'Inconclusive',
    _ => 'Not assessed by this scan',
  };
}

const _muted = Color(0xFF50676A);

class _PageBody extends StatelessWidget {
  const _PageBody({required this.children});
  final List<Widget> children;

  @override
  Widget build(BuildContext context) => SafeArea(
    child: SingleChildScrollView(
      padding: const EdgeInsets.fromLTRB(22, 22, 22, 32),
      child: Center(
        child: ConstrainedBox(
          constraints: BoxConstraints(maxWidth: 680),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: children,
          ),
        ),
      ),
    ),
  );
}

class _Panel extends StatelessWidget {
  const _Panel({required this.child});
  final Widget child;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(20),
    decoration: BoxDecoration(
      color: Colors.white,
      borderRadius: BorderRadius.circular(24),
      border: Border.all(color: const Color(0xFFDCE9E6)),
    ),
    child: child,
  );
}

class _Heading extends StatelessWidget {
  const _Heading(this.title, this.description);
  final String title;
  final String description;
  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Text(title, style: Theme.of(context).textTheme.headlineLarge),
      const SizedBox(height: 8),
      Text(description, style: const TextStyle(color: _muted)),
    ],
  );
}

List<String> _photoGuidance(String? status) {
  final parts = _reviewParts(status);
  if (parts != null &&
      (parts.length == 3 || parts.length == 4) &&
      parts.first == 'pair') {
    return [
      _captureGuidance('Nail Bed', parts[1]),
      _captureGuidance('Conjunctiva', parts[2]),
    ];
  }
  return [
    switch (status) {
      'acceptable' => 'The saved photo passed the visual quality check.',
      'blurry' || 'poor_lighting' || 'wrong_area' => _captureGuidance(
        'Saved photo',
        switch (status) {
          'blurry' => 'blur',
          'poor_lighting' => 'light',
          _ => 'framing',
        },
      ),
      'uncertain' =>
      'Review the saved photo and retake it if the area is hard to see.',
      'unavailable' =>
      'Photo review could not finish. Check the connection and Groq configuration, then try a new scan.',
      _ => 'Photo review was skipped.',
    },
  ];
}

String _captureGuidance(String area, String code) {
  final advice = switch (code) {
    'ok' => 'No retake needed for image quality.',
    'blur' => 'Retake with a steady camera and tap the area to focus.',
    'light' => 'Retake in even light and adjust the angle to avoid glare.',
    'framing' => 'Retake with the entire selected area visible and centered.',
    _ => 'Review the photo and retake it if the selected area is unclear.',
  };
  return '$area: $advice';
}

String? _visualFindingCode(String? status) {
  final parts = _reviewParts(status);
  if (parts == null || parts.length != 4 || parts.first != 'pair') return null;
  final usable = parts[1] == 'ok' && parts[2] == 'ok';
  if (const {'a', 'z', 'x'}.contains(parts[3])) {
    return usable ? parts[3] : 'x';
  }
  if (!usable) return 'u';
  return switch (parts[3]) {
    'p' => 'p',
    'n' => 'n',
    'u' => 'u',
    _ => null,
  };
}

List<String>? _newReviewFields(String? value) {
  final fields = value?.split(':');
  return fields != null && fields.length == 6 && fields.first == 'r'
      ? fields
      : null;
}

List<String>? _reviewParts(String? value) {
  final fields = _newReviewFields(value);
  if (fields == null) return value?.split(':');
  const quality = {
    'o': 'ok',
    'b': 'blur',
    'l': 'light',
    'f': 'framing',
    'u': 'uncertain',
  };
  return [
    'pair',
    quality[fields[1]] ?? 'uncertain',
    quality[fields[2]] ?? 'uncertain',
    fields[3],
  ];
}

int? _photoConfidence(String? value) {
  final fields = _newReviewFields(value);
  final score = fields == null ? null : int.tryParse(fields[4]);
  return score != null && score >= 0 && score <= 100 ? score : null;
}

String? _healthGuidance(String? value) {
  final fields = _newReviewFields(value);
  final label = _visualFindingCode(value);
  if (label != 'a' && label != 'z') return null;

  final code = fields?[5];
  final useIronFoods = code == 'f' || (code != 'm' && label == 'a');
  if (useIronFoods) {
    return 'General food tip: include iron-rich foods such as dal, chickpeas, '
        'beans, and leafy greens as part of your regular meals.';
  }
  return 'General food tip: build varied meals that include an iron-containing '
      'food such as lentils, beans, or iron-fortified cereal.';
}
