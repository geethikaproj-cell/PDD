import 'package:flutter/material.dart';

typedef PatientDetails = ({
int age,
String gender,
String symptoms,
String notes,
});

class PatientInfoScreen extends StatefulWidget {
  const PatientInfoScreen({super.key, this.initialDetails});

  final PatientDetails? initialDetails;

  @override
  State<PatientInfoScreen> createState() => _PatientInfoScreenState();
}

class _PatientInfoScreenState extends State<PatientInfoScreen> {
  final _formKey = GlobalKey<FormState>();
  late final _age = TextEditingController(
    text: widget.initialDetails?.age.toString(),
  );
  late final _symptoms = TextEditingController(
    text: widget.initialDetails?.symptoms,
  );
  late final _notes = TextEditingController(text: widget.initialDetails?.notes);
  late String? _gender = widget.initialDetails?.gender;

  @override
  void dispose() {
    _age.dispose();
    _symptoms.dispose();
    _notes.dispose();
    super.dispose();
  }

  void _continue() {
    if (!_formKey.currentState!.validate()) return;
    Navigator.of(context).pop<PatientDetails>((
    age: int.parse(_age.text.trim()),
    gender: _gender!,
    symptoms: _symptoms.text.trim(),
    notes: _notes.text.trim(),
    ));
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Patient details')),
    body: SafeArea(
      child: SingleChildScrollView(
        padding: const EdgeInsets.all(22),
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 560),
            child: Form(
              key: _formKey,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  TextFormField(
                    controller: _age,
                    keyboardType: TextInputType.number,
                    decoration: const InputDecoration(labelText: 'Age (years)'),
                    validator: (value) {
                      final age = int.tryParse(value?.trim() ?? '');
                      if (age == null || age < 0 || age > 130) {
                        return 'Enter an age from 0 to 130.';
                      }
                      return null;
                    },
                  ),
                  const SizedBox(height: 14),
                  DropdownButtonFormField<String>(
                    value: widget.initialDetails?.gender,
                    isExpanded: true,
                    decoration: const InputDecoration(labelText: 'Gender'),
                    items: const [
                      DropdownMenuItem(
                        value: 'Woman / girl',
                        child: Text('Woman / girl'),
                      ),
                      DropdownMenuItem(
                        value: 'Man / boy',
                        child: Text('Man / boy'),
                      ),
                      DropdownMenuItem(
                        value: 'Another identity',
                        child: Text('Another identity'),
                      ),
                      DropdownMenuItem(
                        value: 'Prefer not to say',
                        child: Text('Prefer not to say'),
                      ),
                    ],
                    onChanged: (value) => _gender = value,
                    validator: (value) =>
                    value == null ? 'Select an option.' : null,
                  ),
                  const SizedBox(height: 14),
                  TextFormField(
                    controller: _symptoms,
                    maxLength: 1000,
                    minLines: 2,
                    maxLines: 4,
                    decoration: const InputDecoration(
                      labelText: 'Symptoms',
                      helperText: 'Enter “None” if there are no symptoms.',
                    ),
                    validator: (value) => (value ?? '').trim().isEmpty
                        ? 'Enter symptoms or “None”.'
                        : null,
                  ),
                  const SizedBox(height: 14),
                  TextFormField(
                    controller: _notes,
                    maxLength: 1000,
                    minLines: 2,
                    maxLines: 4,
                    decoration: const InputDecoration(
                      labelText: 'Relevant history (optional)',
                      hintText:
                      'Previous anemia, medications, or recent blood loss',
                    ),
                  ),
                  const Text(
                    'Both photos are reviewed and saved to History. See Privacy & data in Settings.',
                  ),
                  const SizedBox(height: 16),
                  FilledButton(
                    onPressed: _continue,
                    child: const Text('Continue to result'),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    ),
  );
}
