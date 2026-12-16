// FlutterYard layering check.
//
// Verifies the dependency direction the `architecture` skill defines:
//
//     presentation ──▶ domain ◀── data          (domain depends on nothing)
//
// Pure dart:io — no dependencies, runnable in any Flutter/Dart package or in CI.
//
//   dart run check_layers.dart [lib]            # exits 1 on violations
//   dart run check_layers.dart lib --quiet      # only print violations
//
// Deliberately conservative: it reports what it can prove from import paths.
// It is a boundary tripwire, not a full architecture analysis.

import 'dart:io';

/// Packages that must never appear in `domain/` — they drag Flutter, IO, or a
/// specific persistence/transport choice into what should be pure Dart.
const _infraPackages = <String>{
  'flutter',
  'flutter_test',
  'dio',
  'http',
  'chopper',
  'retrofit',
  'graphql_flutter',
  'shared_preferences',
  'hive',
  'hive_flutter',
  'isar',
  'sqflite',
  'drift',
  'firebase_core',
  'cloud_firestore',
  'firebase_auth',
  'firebase_storage',
  'flutter_secure_storage',
  'path_provider',
  'connectivity_plus',
  'flutter_riverpod',
  'hooks_riverpod',
  'flutter_bloc',
  'provider',
  'get',
};

final _importRe = RegExp(
  r'''^\s*(?:import|export)\s+['"]([^'"]+)['"]''',
  multiLine: true,
);

class Violation {
  Violation(this.file, this.line, this.rule, this.detail);
  final String file;
  final int line;
  final String rule;
  final String detail;

  @override
  String toString() => '  $file:$line\n    [$rule] $detail';
}

void main(List<String> args) {
  final positional = args.where((a) => !a.startsWith('-')).toList();
  final quiet = args.contains('--quiet');
  final root = positional.isEmpty ? 'lib' : positional.first;

  final dir = Directory(root);
  if (!dir.existsSync()) {
    stderr.writeln('check_layers: no such directory: $root');
    exit(64);
  }

  final packageName = _readPackageName();
  final files =
      dir
          .listSync(recursive: true)
          .whereType<File>()
          .where((f) => f.path.endsWith('.dart'))
          .where((f) => !_isGenerated(f.path))
          .toList()
        ..sort((a, b) => a.path.compareTo(b.path));

  final violations = <Violation>[];

  for (final file in files) {
    final path = _normalize(file.path);
    final layer = _layerOf(path);
    final feature = _featureOf(path);
    final content = file.readAsStringSync();

    for (final match in _importRe.allMatches(content)) {
      final uri = match.group(1)!;
      if (uri.startsWith('dart:')) continue;

      final line =
          '\n'.allMatches(content.substring(0, match.start)).length + 1;
      final target = _resolve(uri, path, packageName);

      // --- Rule 1: domain must be pure -----------------------------------
      if (layer == 'domain' && uri.startsWith('package:')) {
        final pkg = uri.substring(8).split('/').first;
        if (_infraPackages.contains(pkg)) {
          violations.add(
            Violation(
              path,
              line,
              'domain-purity',
              'domain imports `package:$pkg` — domain must be pure Dart with no '
                  'framework, transport, or persistence dependency.',
            ),
          );
          continue;
        }
      }

      if (target == null) continue;
      final targetLayer = _layerOf(target);
      final targetFeature = _featureOf(target);

      // --- Rule 2: dependency direction ----------------------------------
      if (layer == 'domain' &&
          (targetLayer == 'data' || targetLayer == 'presentation')) {
        violations.add(
          Violation(
            path,
            line,
            'dependency-direction',
            'domain imports $targetLayer (`$uri`) — the arrow points inward: '
                'data and presentation depend on domain, never the reverse.',
          ),
        );
        continue;
      }
      if (layer == 'data' && targetLayer == 'presentation') {
        violations.add(
          Violation(
            path,
            line,
            'dependency-direction',
            'data imports presentation (`$uri`) — the data layer must not know '
                'the UI exists.',
          ),
        );
        continue;
      }

      // --- Rule 3: feature encapsulation ---------------------------------
      if (feature != null &&
          targetFeature != null &&
          feature != targetFeature &&
          (targetLayer == 'data' || targetLayer == 'presentation')) {
        violations.add(
          Violation(
            path,
            line,
            'feature-encapsulation',
            'feature `$feature` reaches into `$targetFeature/$targetLayer` (`$uri`) — '
                'cross-feature access goes through core, a shared domain interface, '
                'or the feature\'s public barrel.',
          ),
        );
        continue;
      }

      // --- Rule 4: escaping relative imports -----------------------------
      if (uri.startsWith('../../')) {
        violations.add(
          Violation(
            path,
            line,
            'relative-import',
            'deep relative import (`$uri`) — use a package: import so the '
                'boundary is visible.',
          ),
        );
      }
    }
  }

  if (!quiet) {
    stdout.writeln(
      'check_layers: ${files.length} files under $root'
      '${packageName == null ? '' : ' (package: $packageName)'}',
    );
  }

  if (violations.isEmpty) {
    stdout.writeln('check_layers: PASS — 0 layering violations');
    exit(0);
  }

  final byRule = <String, int>{};
  for (final v in violations) {
    byRule[v.rule] = (byRule[v.rule] ?? 0) + 1;
  }

  stdout.writeln('check_layers: FAIL — ${violations.length} violation(s)\n');
  for (final v in violations) {
    stdout.writeln(v);
  }
  stdout.writeln('\nBy rule:');
  byRule.forEach((rule, n) => stdout.writeln('  $rule: $n'));
  exit(1);
}

bool _isGenerated(String path) {
  const suffixes = [
    '.g.dart',
    '.freezed.dart',
    '.mocks.dart',
    '.gr.dart',
    '.config.dart',
  ];
  if (suffixes.any(path.endsWith)) return true;
  return path.contains('/build/') || path.contains('/.dart_tool/');
}

String _normalize(String path) => path.replaceAll(r'\', '/');

/// `domain` | `data` | `presentation` | null
String? _layerOf(String path) {
  for (final layer in const ['domain', 'data', 'presentation']) {
    if (path.contains('/$layer/') || path.startsWith('$layer/')) return layer;
  }
  return null;
}

/// The feature name for `.../features/<name>/...`, else null.
String? _featureOf(String path) {
  final m = RegExp(r'(?:^|/)features/([^/]+)/').firstMatch(path);
  return m?.group(1);
}

/// Resolve an import URI to a repo-relative path under lib/, or null if it
/// points outside this package.
String? _resolve(String uri, String fromPath, String? packageName) {
  if (uri.startsWith('package:')) {
    final rest = uri.substring(8);
    final slash = rest.indexOf('/');
    if (slash < 0) return null;
    final pkg = rest.substring(0, slash);
    if (packageName == null || pkg != packageName) return null;
    return 'lib/${rest.substring(slash + 1)}';
  }
  if (uri.startsWith('dart:')) return null;

  // Relative import: resolve against the importing file's directory.
  final segments = <String>[...fromPath.split('/')..removeLast()];
  for (final part in uri.split('/')) {
    if (part == '.' || part.isEmpty) continue;
    if (part == '..') {
      if (segments.isNotEmpty) segments.removeLast();
    } else {
      segments.add(part);
    }
  }
  return segments.join('/');
}

String? _readPackageName() {
  final f = File('pubspec.yaml');
  if (!f.existsSync()) return null;
  for (final line in f.readAsLinesSync()) {
    final m = RegExp(r'^name:\s*([A-Za-z0-9_]+)').firstMatch(line);
    if (m != null) return m.group(1);
  }
  return null;
}
