import 'package:flutter/material.dart';

import 'profile_screen.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({
    super.key,
    required this.profile,
    required this.count,
    required this.onScan,
    required this.onHistory,
  });
  final DemoProfile profile;
  final int count;
  final VoidCallback onScan;
  final VoidCallback onHistory;

  @override
  Widget build(BuildContext context) => _PageBody(
    children: [
      _Heading('Hello, ${profile.name}', 'Hemoglobin Assessment Suit'),
      const SizedBox(height: 24),
      Container(
        padding: const EdgeInsets.all(26),
        decoration: BoxDecoration(
          gradient: const LinearGradient(
            colors: [_ink, _teal],
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
          ),
          borderRadius: BorderRadius.circular(28),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Container(
              padding: const EdgeInsets.all(13),
              decoration: BoxDecoration(
                color: _mint,
                borderRadius: BorderRadius.circular(16),
              ),
              child: const Icon(
                Icons.document_scanner_outlined,
                color: _ink,
                size: 32,
              ),
            ),
            const SizedBox(height: 22),
            Text(
              'Start a new scan',
              style: Theme.of(
                context,
              ).textTheme.headlineSmall?.copyWith(color: Colors.white),
            ),
            const SizedBox(height: 8),
            const Text(
              'Capture or choose a nail bed or conjunctiva photo, then enter the patient details.',
              style: TextStyle(color: _mint),
            ),
            const SizedBox(height: 20),
            FilledButton.icon(
              onPressed: onScan,
              style: FilledButton.styleFrom(
                backgroundColor: _coral,
                foregroundColor: _ink,
              ),
              icon: const Icon(Icons.arrow_forward),
              label: const Text('Open scanner'),
            ),
          ],
        ),
      ),
      const SizedBox(height: 22),
      Text('Screening activity', style: Theme.of(context).textTheme.titleLarge),
      const SizedBox(height: 12),
      _Panel(
        child: ListTile(
          contentPadding: EdgeInsets.zero,
          leading: const Icon(Icons.history, color: _teal),
          title: const Text('Scan history'),
          subtitle: Text(count == 1 ? '1 saved scan' : '$count saved scans'),
          trailing: const Icon(Icons.chevron_right),
          onTap: onHistory,
        ),
      ),
    ],
  );
}

const _ink = Color(0xFF102F35);

const _teal = Color(0xFF00675F);

const _mint = Color(0xFFDDF3ED);

const _coral = Color(0xFFFFC9BD);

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
