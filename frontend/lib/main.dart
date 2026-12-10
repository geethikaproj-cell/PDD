import 'package:flutter/material.dart';

import 'api_service.dart';
import 'screens/splash_screen.dart';
import 'screens/history_screen.dart';
import 'screens/home_screen.dart';
import 'screens/login_screen.dart';
import 'screens/profile_screen.dart';
import 'screens/result_screen.dart';
import 'screens/scan_screen.dart';
import 'screens/settings_screen.dart';

void main() => runApp(const AnemoScan());

class AnemoScan extends StatelessWidget {
  const AnemoScan({super.key});
  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'AnemoScan',
    debugShowCheckedModeBanner: false,
    theme: _anemoTheme(),
    home: const SplashScreen(nextScreen: Workspace()),
  );
}

class Workspace extends StatefulWidget {
  const Workspace({super.key});
  @override
  State<Workspace> createState() => _WorkspaceState();
}

class _WorkspaceState extends State<Workspace> {
  final api = ApiService();
  DemoProfile? profile;
  int historyVersion = 0;
  String? historyError;

  @override
  void dispose() {
    api.close();
    super.dispose();
  }

  void enter(DemoProfile value) {
    setState(() {
      profile = value;
      historyError = null;
    });
    refreshHistory();
  }

  Future<void> refreshHistory() async {
    final version = ++historyVersion;
    try {
      final items = await api.history();
      if (!mounted || version != historyVersion || profile == null) return;
      setState(() {
        records
          ..clear()
          ..addAll(items);
        historyError = null;
      });
    } catch (error) {
      if (mounted && version == historyVersion && profile != null) {
        setState(() => historyError = error.toString());
      }
    }
  }

  Future<int> clearHistory() async {
    final pending = await api.clearHistory();
    if (!mounted) return pending;
    ++historyVersion;
    setState(() {
      records.clear();
      historyError = null;
    });
    return pending;
  }

  void addScan(ScanRecord record) {
    ++historyVersion;
    setState(() {
      records.removeWhere((item) => item.id == record.id);
      records.insert(0, record);
    });
    refreshHistory();
  }

  final records = <ScanRecord>[];
  int selected = 0;

  void select(int index) => setState(() => selected = index);

  Future<void> signOut() async {
    try {
      await api.signOut();
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              'Signed out on this device. Server sign-out failed: $error',
            ),
          ),
        );
      }
    } finally {
      if (mounted) {
        ++historyVersion;
        setState(() {
          profile = null;
          records.clear();
          selected = 0;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final account = profile;
    if (account == null) {
      return LoginScreen(onEnter: enter, authenticate: api.authenticate);
    }

    return Scaffold(
      appBar: AppBar(
        title: const _Brand(),
        actions: [
          IconButton(
            tooltip: 'Settings',
            icon: const Icon(Icons.settings_outlined),
            onPressed: () {
              Navigator.of(context).push<void>(
                MaterialPageRoute(
                  builder: (_) => SettingsScreen(onClearHistory: clearHistory),
                ),
              );
            },
          ),
        ],
      ),
      body: IndexedStack(
        index: selected,
        sizing: StackFit.expand,
        children: [
          HomeScreen(
            profile: account,
            count: records.length,
            onScan: () => select(1),
            onHistory: () => select(2),
          ),
          ScanScreen(api: api, onComplete: addScan),
          HistoryScreen(
            records: records,
            onScan: () => select(1),
            error: historyError,
            onRefresh: refreshHistory,
            loadPhoto: api.loadPhoto,
          ),
          ProfileScreen(
            profile: account,
            onSave: (value) async {
              final updated = await api.saveProfile(value);
              if (mounted) setState(() => profile = updated);
            },
            onSignOut: signOut,
          ),
        ],
      ),
      bottomNavigationBar: NavigationBar(
        selectedIndex: selected,
        onDestinationSelected: select,
        destinations: const [
          NavigationDestination(
            icon: Icon(Icons.home_outlined),
            selectedIcon: Icon(Icons.home),
            label: 'Home',
          ),
          NavigationDestination(
            icon: Icon(Icons.qr_code_scanner),
            label: 'Scan',
          ),
          NavigationDestination(icon: Icon(Icons.history), label: 'History'),
          NavigationDestination(
            icon: Icon(Icons.person_outline),
            selectedIcon: Icon(Icons.person),
            label: 'Profile',
          ),
        ],
      ),
    );
  }
}

const _ink = Color(0xFF102F35);

const _teal = Color(0xFF00675F);

const _mist = Color(0xFFF3F7F6);

const _mint = Color(0xFFDDF3ED);

ThemeData _anemoTheme() {
  final scheme = ColorScheme.fromSeed(seedColor: _teal).copyWith(
    primary: _teal,
    surface: Colors.white,
    onSurface: _ink,
    secondaryContainer: _mint,
    onSecondaryContainer: _ink,
  );
  return ThemeData(
    colorScheme: scheme,
    scaffoldBackgroundColor: _mist,
    appBarTheme: const AppBarTheme(
      backgroundColor: _mist,
      surfaceTintColor: Colors.transparent,
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: Colors.white,
      border: OutlineInputBorder(borderRadius: BorderRadius.circular(16)),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(16),
        borderSide: const BorderSide(color: Color(0xFFB9CCC9)),
      ),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        minimumSize: const Size(0, 52),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(15)),
      ),
    ),
    textTheme: const TextTheme(
      headlineLarge: TextStyle(
        fontWeight: FontWeight.w800,
        letterSpacing: -1.3,
        height: 1.1,
      ),
      headlineSmall: TextStyle(fontWeight: FontWeight.w800, letterSpacing: -.5),
      titleMedium: TextStyle(fontWeight: FontWeight.w700),
      bodyMedium: TextStyle(height: 1.45),
    ),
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
