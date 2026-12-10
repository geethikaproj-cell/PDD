import 'package:flutter/material.dart';

import 'profile_screen.dart';

class SignupScreen extends StatefulWidget {
  const SignupScreen({super.key, required this.authenticate});

  final Future<DemoProfile> Function(
    String email,
    String password, {
    String? name,
  })
  authenticate;
  @override
  State<SignupScreen> createState() => _SignupScreenState();
}

class _SignupScreenState extends State<SignupScreen> {
  final form = GlobalKey<FormState>();
  final name = TextEditingController();
  final email = TextEditingController();
  final password = TextEditingController();
  bool busy = false;
  String? error;

  @override
  void dispose() {
    name.dispose();
    email.dispose();
    password.dispose();
    super.dispose();
  }

  Future<void> submit() async {
    if (busy || !form.currentState!.validate()) return;
    setState(() {
      busy = true;
      error = null;
    });
    try {
      final profile = await widget.authenticate(
        email.text.trim(),
        password.text,
        name: name.text.trim(),
      );
      if (mounted) Navigator.of(context).pop<DemoProfile>(profile);
    } catch (exception) {
      if (mounted) setState(() => error = exception.toString());
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(),
    body: PopScope(canPop: !busy, child: body(context)),
  );

  Widget body(BuildContext context) => _PageBody(
    width: 460,
    children: [
      const Align(alignment: Alignment.centerLeft, child: _Brand()),
      const SizedBox(height: 24),
      const _Heading(
        'Create your account',
        'Enter your details to get started.',
      ),
      const SizedBox(height: 24),
      Form(
        key: form,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            TextFormField(
              controller: name,
              textCapitalization: TextCapitalization.words,
              textInputAction: TextInputAction.next,
              decoration: const InputDecoration(labelText: 'Full name'),
              validator: _requiredText,
            ),
            const SizedBox(height: 14),
            TextFormField(
              controller: email,
              keyboardType: TextInputType.emailAddress,
              textInputAction: TextInputAction.next,
              decoration: const InputDecoration(labelText: 'Email'),
              validator: _emailError,
            ),
            const SizedBox(height: 14),
            TextFormField(
              controller: password,
              obscureText: true,
              textInputAction: TextInputAction.next,
              decoration: const InputDecoration(
                labelText: 'Password',
                helperText: 'Use at least 8 characters.',
              ),
              validator: (value) => (value ?? '').length < 8
                  ? 'Enter at least 8 characters.'
                  : null,
            ),
            const SizedBox(height: 14),
            TextFormField(
              obscureText: true,
              onFieldSubmitted: (_) => submit(),
              decoration: const InputDecoration(labelText: 'Confirm password'),
              validator: (value) =>
                  value == password.text ? null : 'Passwords must match.',
            ),
            const SizedBox(height: 22),
            if (error case final message?)
              Text(
                message,
                style: TextStyle(color: Theme.of(context).colorScheme.error),
              ),
            FilledButton(
              onPressed: busy ? null : submit,
              child: Text(busy ? 'Creating account…' : 'Create account'),
            ),
          ],
        ),
      ),
    ],
  );
}

const _ink = Color(0xFF102F35);

const _teal = Color(0xFF00675F);

const _muted = Color(0xFF50676A);

class _PageBody extends StatelessWidget {
  const _PageBody({required this.children, this.width = 680});
  final List<Widget> children;
  final double width;

  @override
  Widget build(BuildContext context) => SafeArea(
    child: SingleChildScrollView(
      padding: const EdgeInsets.fromLTRB(22, 22, 22, 32),
      child: Center(
        child: ConstrainedBox(
          constraints: BoxConstraints(maxWidth: width),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: children,
          ),
        ),
      ),
    ),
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

class _Brand extends StatelessWidget {
  const _Brand();
  @override
  Widget build(BuildContext context) => Row(
    mainAxisSize: MainAxisSize.min,
    children: [
      Container(
        padding: const EdgeInsets.all(9),
        decoration: BoxDecoration(
          color: _teal,
          borderRadius: BorderRadius.circular(12),
        ),
        child: const Icon(Icons.water_drop_outlined, color: Colors.white),
      ),
      const SizedBox(width: 10),
      const Text(
        'AnemoScan',
        style: TextStyle(
          fontSize: 22,
          fontWeight: FontWeight.w800,
          color: _ink,
        ),
      ),
    ],
  );
}

String? _requiredText(String? value) =>
    (value ?? '').trim().isEmpty ? 'This field is required.' : null;

String? _emailError(String? value) {
  final email = (value ?? '').trim();
  return RegExp(r'^[^\s@]+@[^\s@]+\.[^\s@]+$').hasMatch(email)
      ? null
      : 'Enter a valid email address.';
}
