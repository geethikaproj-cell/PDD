import 'package:flutter/material.dart';

import 'profile_screen.dart';
import 'signup_screen.dart';

class LoginScreen extends StatefulWidget {
  const LoginScreen({
    super.key,
    required this.onEnter,
    required this.authenticate,
  });
  final ValueChanged<DemoProfile> onEnter;
  final Future<DemoProfile> Function(
    String email,
    String password, {
    String? name,
  })
  authenticate;

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final form = GlobalKey<FormState>();
  final email = TextEditingController();
  final password = TextEditingController();
  bool busy = false;
  String? error;
  bool hidePassword = true;

  @override
  void dispose() {
    email.dispose();
    password.dispose();
    super.dispose();
  }

  Future<void> signIn() async {
    if (busy || !form.currentState!.validate()) return;
    setState(() {
      busy = true;
      error = null;
    });
    try {
      final profile = await widget.authenticate(
        email.text.trim(),
        password.text,
      );
      if (mounted) widget.onEnter(profile);
    } catch (exception) {
      if (mounted) setState(() => error = exception.toString());
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    body: _PageBody(
      width: 460,
      children: [
        const Align(alignment: Alignment.centerLeft, child: _Brand()),
        const SizedBox(height: 36),
        const _Heading('Welcome back', 'Hemoglobin Assessment Suit'),
        const SizedBox(height: 24),
        Form(
          key: form,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              TextFormField(
                controller: email,
                keyboardType: TextInputType.emailAddress,
                textInputAction: TextInputAction.next,
                decoration: const InputDecoration(
                  labelText: 'Email',
                  prefixIcon: Icon(Icons.mail_outline),
                ),
                validator: _emailError,
              ),
              const SizedBox(height: 14),
              TextFormField(
                controller: password,
                obscureText: hidePassword,
                enableSuggestions: false,
                autocorrect: false,
                onFieldSubmitted: (_) => signIn(),
                decoration: InputDecoration(
                  labelText: 'Password',
                  prefixIcon: const Icon(Icons.lock_outline),
                  suffixIcon: IconButton(
                    tooltip: hidePassword ? 'Show password' : 'Hide password',
                    icon: Icon(
                      hidePassword
                          ? Icons.visibility_outlined
                          : Icons.visibility_off_outlined,
                    ),
                    onPressed: () =>
                        setState(() => hidePassword = !hidePassword),
                  ),
                ),
                validator: _requiredText,
              ),
              const SizedBox(height: 20),
              if (error case final message?)
                Text(
                  message,
                  style: TextStyle(color: Theme.of(context).colorScheme.error),
                ),
              FilledButton(
                onPressed: busy ? null : signIn,
                child: Text(busy ? 'Signing in…' : 'Sign in'),
              ),
            ],
          ),
        ),
        TextButton(
          onPressed: busy
              ? null
              : () async {
                  final profile = await Navigator.of(context).push<DemoProfile>(
                    MaterialPageRoute(
                      builder: (_) =>
                          SignupScreen(authenticate: widget.authenticate),
                    ),
                  );
                  if (mounted && profile != null) widget.onEnter(profile);
                },
          child: const Text('Create an account'),
        ),
      ],
    ),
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
