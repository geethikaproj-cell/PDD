import 'dart:ui' as ui;

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';

import '../api_service.dart';
import '../chat_service.dart';
import 'result_screen.dart';
import 'patient_info_screen.dart';

class ScanScreen extends StatefulWidget {
  const ScanScreen({super.key, required this.onComplete, required this.api});
  final ApiService api;
  final ValueChanged<ScanRecord> onComplete;

  @override
  State<ScanScreen> createState() => _ScanScreenState();
}

class _ScanScreenState extends State<ScanScreen> {
  final picker = ImagePicker();
  ScanType? type = ScanType.nailBed;
  final _photos = <ScanType, Uint8List>{};
  final _pending = <ScanType, ({PatientDetails patient, String id})>{};
  Uint8List? _recovered;
  PatientDetails? _patientDraft;
  Uint8List? get preview => _recovered ?? _photos[type];
  String? error;
  bool busy = false;

  bool get android =>
      !kIsWeb && defaultTargetPlatform == TargetPlatform.android;
  bool get hasCamera =>
      kIsWeb || android || defaultTargetPlatform == TargetPlatform.iOS;

  @override
  void initState() {
    super.initState();
    if (android) {
      loadImage(() async {
        final lost = await picker.retrieveLostData();
        if (lost.exception != null) throw lost.exception!;
        return lost.files?.firstOrNull;
      }, recovered: true);
    }
  }

  Future<void> loadImage(
      Future<XFile?> Function() select, {
        bool recovered = false,
      }) async {
    final target = type;
    setState(() {
      busy = true;
      error = null;
    });
    try {
      final selected = await select();
      if (selected == null || !mounted) return;
      if (await selected.length() > 12 * 1024 * 1024) {
        if (mounted) {
          setState(() => error = 'Choose a photo no larger than 12 MB.');
        }
        return;
      }
      final bytes = await selected.readAsBytes();
      final codec = await ui.instantiateImageCodec(bytes);
      try {
        final frame = await codec.getNextFrame();
        final image = frame.image;
        final isLargeEnough = image.width >= 224 && image.height >= 224;
        image.dispose();
        if (!mounted) return;
        if (!isLargeEnough) {
          setState(() => error = 'Choose a photo at least 224 × 224 pixels.');
          return;
        }
        setState(() {
          if (recovered || target == null) {
            _recovered = bytes;
            type = null;
          } else {
            _photos[target] = bytes;
            _pending.clear();
          }
        });
      } finally {
        codec.dispose();
      }
    } catch (_) {
      if (mounted) {
        setState(
              () => error =
          'Could not open this photo. Check permissions or try a JPG or PNG.',
        );
      }
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  Future<void> showResult() async {
    final selectedType = type;
    final photo = preview;
    final nailBed = _photos[ScanType.nailBed];
    final conjunctiva = _photos[ScanType.conjunctiva];
    if (busy ||
        selectedType == null ||
        photo == null ||
        nailBed == null ||
        conjunctiva == null) {
      return;
    }

    final patient = await Navigator.of(context).push<PatientDetails>(
      MaterialPageRoute(
        builder: (_) => PatientInfoScreen(initialDetails: _patientDraft),
      ),
    );
    if (!mounted || patient == null) return;

    final previous = _pending[selectedType];
    final id = previous != null && previous.patient == patient
        ? previous.id
        : ApiService.newSubmissionId();
    _pending[selectedType] = (patient: patient, id: id);
    _patientDraft = patient;
    setState(() {
      busy = true;
      error = null;
    });

    late final ScanRecord record;
    try {
      final quality = await ChatService().reviewPhotos(
        nailBed: nailBed,
        conjunctiva: conjunctiva,
      );
      if (!mounted) return;
      final fields = quality.split(':');
      if (fields.length != 6 || fields.first != 'r') {
        setState(
              () => error =
          'Could not complete the review. Your photos are still here. Try again.',
        );
        return;
      }
      if (fields[3] == 'x') {
        final flagged = [
          if (fields[1] != 'o') ScanType.nailBed,
          if (fields[2] != 'o') ScanType.conjunctiva,
        ];
        setState(() {
          if (flagged.length == 1) type = flagged.single;
          error = flagged.isEmpty
              ? 'The result was unclear even though both photos passed the quality check. Both photos are kept so you can replace either one.'
              : 'Replace the ${flagged.map((item) => item.label).join(' and ')} photo and try again. Both photos are still here.';
        });
        return;
      }
      record = await widget.api.submitScan(
        selectedType,
        photo,
        selectedType == ScanType.nailBed ? conjunctiva : nailBed,
        patient,
        id,
        quality,
      );
    } catch (exception) {
      if (mounted) setState(() => error = exception.toString());
      return;
    } finally {
      if (mounted) setState(() => busy = false);
    }

    if (!mounted) return;
    widget.onComplete(record);
    setState(() {
      _photos.clear();
      _pending.clear();
      _patientDraft = null;
    });
    if (ModalRoute.of(context)?.isCurrent ?? false) {
      await Navigator.of(context).push<void>(
        MaterialPageRoute(
          builder: (_) =>
              ResultScreen(record: record, loadPhoto: widget.api.loadPhoto),
        ),
      );
    }
  }

  void choose(ImageSource source) => loadImage(
        () => picker.pickImage(source: source, requestFullMetadata: false),
  );

  @override
  Widget build(BuildContext context) => _PageBody(
    children: [
      const _Heading(
        'New scan',
        'Add one Nail Bed and one Conjunctiva photo for a paired review.',
      ),
      const SizedBox(height: 22),
      Wrap(
        spacing: 10,
        runSpacing: 8,
        children: [
          for (final option in ScanType.values)
            ChoiceChip(
              label: Text(option.label),
              avatar: Icon(
                _photos.containsKey(option)
                    ? Icons.check_circle_outline
                    : option == ScanType.nailBed
                    ? Icons.pan_tool_outlined
                    : Icons.remove_red_eye_outlined,
              ),
              showCheckmark: false,
              selected: type == option,
              onSelected: busy
                  ? null
                  : (_) {
                if (type == option) return;
                setState(() {
                  final recovered = _recovered;
                  if (recovered != null) {
                    _photos[option] = recovered;
                    _pending.clear();
                    _recovered = null;
                  }
                  type = option;
                  error = null;
                });
              },
            ),
        ],
      ),
      const SizedBox(height: 16),
      _Panel(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            if (preview case final bytes?)
              ClipRRect(
                borderRadius: BorderRadius.circular(16),
                child: Image.memory(
                  bytes,
                  height: 260,
                  cacheWidth: 1000,
                  fit: BoxFit.contain,
                  semanticLabel: 'Selected scan photo',
                ),
              )
            else
              Container(
                padding: const EdgeInsets.symmetric(
                  vertical: 35,
                  horizontal: 16,
                ),
                decoration: BoxDecoration(
                  color: _mint,
                  borderRadius: BorderRadius.circular(16),
                ),
                child: Column(
                  children: [
                    const Icon(
                      Icons.add_photo_alternate_outlined,
                      size: 40,
                      color: _teal,
                    ),
                    const SizedBox(height: 10),
                    Text(
                      type == null
                          ? 'Add a scan photo'
                          : 'Add a ${type!.label.toLowerCase()} photo',
                      style: Theme.of(context).textTheme.titleMedium,
                    ),
                    const SizedBox(height: 6),
                    const Text(
                      'Use a clear, evenly lit photo. Minimum 224 × 224 px.',
                      textAlign: TextAlign.center,
                    ),
                  ],
                ),
              ),
            if (preview != null && type == null)
              const Padding(
                padding: EdgeInsets.only(top: 12),
                child: Text(
                  'Camera photo recovered. Select its photo type to continue.',
                ),
              ),
            if (busy)
              const Padding(
                padding: EdgeInsets.only(top: 14),
                child: LinearProgressIndicator(),
              ),
            if (error case final message?)
              Padding(
                padding: const EdgeInsets.only(top: 12),
                child: Semantics(
                  liveRegion: true,
                  child: Text(
                    message,
                    style: TextStyle(
                      color: Theme.of(context).colorScheme.error,
                    ),
                  ),
                ),
              ),
            const SizedBox(height: 14),
            Wrap(
              spacing: 10,
              runSpacing: 8,
              children: [
                OutlinedButton.icon(
                  onPressed: busy ? null : () => choose(ImageSource.gallery),
                  icon: const Icon(Icons.photo_library_outlined),
                  label: Text(
                    preview == null ? 'Choose photo' : 'Replace photo',
                  ),
                ),
                if (hasCamera)
                  OutlinedButton.icon(
                    onPressed: busy ? null : () => choose(ImageSource.camera),
                    icon: const Icon(Icons.photo_camera_outlined),
                    label: Text(kIsWeb ? 'Use device camera' : 'Take photo'),
                  ),
                if (preview != null)
                  TextButton(
                    onPressed: busy
                        ? null
                        : () => setState(() {
                      _photos.remove(type);
                      _pending.clear();
                      _recovered = null;
                      error = null;
                    }),
                    child: const Text('Remove photo'),
                  ),
              ],
            ),
          ],
        ),
      ),
      const SizedBox(height: 16),
      if (_photos.length == ScanType.values.length && type != null)
        const Padding(
          padding: EdgeInsets.only(bottom: 10),
          child: Text('Both photos will be reviewed and saved to History.'),
        ),
      FilledButton.icon(
        onPressed:
        busy || type == null || _photos.length != ScanType.values.length
            ? null
            : showResult,
        icon: const Icon(Icons.arrow_forward),
        label: const Text('Continue to patient details'),
      ),
    ],
  );
}

const _teal = Color(0xFF00675F);

const _mint = Color(0xFFDDF3ED);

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
