import 'package:flutter/material.dart';

class SettingsScreen extends StatefulWidget {
  const SettingsScreen({super.key, required this.onClearHistory});

  final Future<int> Function() onClearHistory;

  @override
  State<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends State<SettingsScreen> {
  bool _clearing = false;

  void _showInfo(String title, String description) {
    showDialog<void>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: Text(title),
        content: SingleChildScrollView(child: Text(description)),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(dialogContext).pop(),
            child: const Text('Done'),
          ),
        ],
      ),
    );
  }

  Future<void> _confirmClear() async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('Clear scan history?'),
        content: const Text(
          'This deletes saved scans and patient details from your account and removes their stored photos.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(dialogContext).pop(false),
            child: const Text('Cancel'),
          ),
          FilledButton(
            onPressed: () => Navigator.of(dialogContext).pop(true),
            child: const Text('Clear history'),
          ),
        ],
      ),
    );
    if (!mounted || confirmed != true) return;

    setState(() => _clearing = true);
    try {
      final pending = await widget.onClearHistory();
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              pending == 0
                  ? 'Scan history and photos deleted.'
                  : 'History cleared. Some photos are queued for deletion.',
            ),
          ),
        );
      }
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(
          context,
        ).showSnackBar(SnackBar(content: Text(error.toString())));
      }
    } finally {
      if (mounted) setState(() => _clearing = false);
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Settings')),
    body: ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Card(
          child: Column(
            children: [
              ListTile(
                leading: const Icon(Icons.camera_alt_outlined),
                title: const Text('Scan guide'),
                onTap: () => _showInfo(
                  'Scan guide',
                  'For both Nail Bed and Conjunctiva, select a clear, evenly lit '
                      'photo at least 224 × 224 pixels. Enter the required patient '
                      'details and submit the scan.',
                ),
              ),
              ListTile(
                leading: const Icon(Icons.info_outline),
                title: const Text('About AnemoScan'),
                subtitle: const Text('Hemoglobin Assessment Suit'),
                onTap: () => _showInfo(
                  'About AnemoScan',
                  'AnemoScan collects nail bed or conjunctiva photos alongside '
                      'patient details. It can check photo usability and display '
                      'screening flags when a validated model is connected.',
                ),
              ),
            ],
          ),
        ),
        Card(
          child: Column(
            children: [
              ListTile(
                leading: const Icon(Icons.privacy_tip_outlined),
                title: const Text('Privacy & data'),
                onTap: () => _showInfo(
                  'Privacy & data',
                  'Submitted photos are stored in Cloudinary and can be viewed '
                      'when you sign into your account. Patient details and results '
                      'are saved separately. When automatic photo review is configured, '
                      'Groq receives both images and their labels for a quality check. '
                      'Patient details stay with AnemoScan.',
                ),
              ),
              ListTile(
                leading: const Icon(Icons.delete_outline),
                title: Text(
                  _clearing ? 'Clearing history…' : 'Clear scan history',
                ),
                onTap: _clearing ? null : _confirmClear,
              ),
            ],
          ),
        ),
      ],
    ),
  );
}
