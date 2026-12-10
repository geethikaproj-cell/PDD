import 'dart:typed_data';

import 'package:flutter/material.dart';

import 'result_screen.dart';

class HistoryScreen extends StatelessWidget {
  const HistoryScreen({
    super.key,
    required this.records,
    required this.onScan,
    required this.onRefresh,
    required this.loadPhoto,
    this.error,
  });
  final Future<void> Function() onRefresh;
  final Future<Uint8List> Function(int, {ScanType? type}) loadPhoto;
  final String? error;
  final List<ScanRecord> records;
  final VoidCallback onScan;

  @override
  Widget build(BuildContext context) {
    final locale = MaterialLocalizations.of(context);
    return _PageBody(
      children: [
        const _Heading('Scan history', 'Scans saved to your account.'),
        TextButton.icon(
          onPressed: onRefresh,
          icon: const Icon(Icons.refresh),
          label: const Text('Refresh history'),
        ),
        if (error case final message?)
          Text(
            message,
            style: TextStyle(color: Theme.of(context).colorScheme.error),
          ),
        const SizedBox(height: 16),
        if (records.isEmpty)
          _Panel(
            child: Column(
              children: [
                const Icon(Icons.history, color: _teal, size: 34),
                const SizedBox(height: 12),
                Text(
                  'No scans yet',
                  style: Theme.of(context).textTheme.titleMedium,
                ),
                const SizedBox(height: 12),
                FilledButton(
                  onPressed: onScan,
                  child: const Text('Start a scan'),
                ),
              ],
            ),
          ),
        for (final record in records)
          Padding(
            padding: const EdgeInsets.only(bottom: 12),
            child: _Panel(
              child: ListTile(
                contentPadding: EdgeInsets.zero,
                leading: const Icon(Icons.description_outlined, color: _teal),
                title: Text('${record.type.label} scan'),
                subtitle: Text(
                  '${locale.formatMediumDate(record.createdAt)} · ${locale.formatTimeOfDay(TimeOfDay.fromDateTime(record.createdAt))}',
                ),
                trailing: const Icon(Icons.chevron_right),
                onTap: () => Navigator.of(context).push<void>(
                  MaterialPageRoute(
                    builder: (_) =>
                        ResultScreen(record: record, loadPhoto: loadPhoto),
                  ),
                ),
              ),
            ),
          ),
      ],
    );
  }
}

const _teal = Color(0xFF00675F);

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
