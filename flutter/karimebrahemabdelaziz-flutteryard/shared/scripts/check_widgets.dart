// FlutterYard widget structure + catalogue check.
//
// Enforces mechanically what Gate 1 already asks for in prose:
//
//     one widget per file · no widget-returning helpers ·
//     a story · a golden · every locale the project ships
//
// Pure dart:io — no dependencies, runnable in any Flutter/Dart package or in CI.
//
//   dart run check_widgets.dart lib                        # every rule
//   dart run check_widgets.dart lib/a.dart lib/b.dart      # specific files
//   dart run check_widgets.dart lib --rules single-widget,widget-function
//   dart run check_widgets.dart lib --quiet                # violations only
//
// Rules:
//   single-widget    exactly one widget class per file, private included
//   widget-function  no named declaration returning Widget except build/overrides
//   orphan-private   a private widget alone in a file is unreachable
//   missing-story    no Widgetbook story or @UseCase for the widget
//   missing-golden   no golden test covers the widget
//   locale-coverage  the Widgetbook LocalizationAddon is missing a shipped locale
//
// Exit: 0 pass · 1 violations · 64 usage.
//
// Deliberately conservative. Like check_layers.dart it reports what it can
// prove from source text, and stays quiet when it cannot prove anything — a
// verifier with false positives gets disabled within a week.

import 'dart:io';

const _allRules = <String>[
  'single-widget',
  'widget-function',
  'orphan-private',
  'missing-story',
  'missing-golden',
  'locale-coverage',
];

/// The widget base classes `require-story-for-widget.sh` recognises. Kept
/// deliberately identical so the hook and this script never disagree about
/// what counts as a widget.
const _widgetBases = <String>{
  'StatelessWidget',
  'StatefulWidget',
  'ConsumerWidget',
  'ConsumerStatefulWidget',
  'HookWidget',
  'HookConsumerWidget',
  'StatefulHookConsumerWidget',
};

/// Markers that prove a file actually asserts a golden, in any of the three
/// frameworks the profile allows (`alchemist | golden_toolkit | flutter_test`).
const _goldenMarkers = <String>[
  'matchesGoldenFile',
  'goldenTest(',
  'screenMatchesGolden',
  'multiScreenGolden',
];

final _classRe = RegExp(
  r'^\s*(?:abstract\s+|base\s+|final\s+|sealed\s+|interface\s+)*'
  r'class\s+([A-Za-z_][A-Za-z0-9_]*)\s*(?:<[^>]*>)?\s+extends\s+'
  r'([A-Za-z_][A-Za-z0-9_]*)',
  multiLine: true,
);

final _widgetFnRe = RegExp(
  r'^[ \t]*(?:static[ \t]+)?(Widget\??|List<Widget>\??)[ \t]+'
  r'(get[ \t]+)?([A-Za-z_][A-Za-z0-9_]*)[ \t]*(?:\(|=>|\{)',
  multiLine: true,
);

final _localeRe = RegExp(r'''Locale\(\s*['"]([A-Za-z]{2,3})['"]''');

class Violation {
  Violation(this.file, this.line, this.rule, this.detail);
  final String file;
  final int line;
  final String rule;
  final String detail;

  @override
  String toString() => '  $file:$line\n    [$rule] $detail';
}

class Widget {
  Widget(this.name, this.line);
  final String name;
  final int line;
  bool get isPrivate => name.startsWith('_');
}

void main(List<String> args) {
  // Single pass: --rules takes a value, so it cannot be filtered positionally.
  final positional = <String>[];
  var quiet = false;
  var rules = _allRules;

  for (var i = 0; i < args.length; i++) {
    final a = args[i];
    if (a == '--quiet') {
      quiet = true;
    } else if (a == '--rules' || a.startsWith('--rules=')) {
      final value = a.startsWith('--rules=')
          ? a.substring('--rules='.length)
          : (i + 1 < args.length ? args[++i] : '');
      final requested = value
          .split(',')
          .map((r) => r.trim())
          .where((r) => r.isNotEmpty)
          .toList();
      final unknown = requested.where((r) => !_allRules.contains(r)).toList();
      if (unknown.isNotEmpty) {
        stderr.writeln('check_widgets: unknown rule(s): ${unknown.join(', ')}');
        stderr.writeln('  available: ${_allRules.join(', ')}');
        exit(64);
      }
      if (requested.isNotEmpty) rules = requested;
    } else if (a == '-h' || a == '--help') {
      stdout.writeln(
        'Usage: dart run check_widgets.dart <paths…> '
        '[--rules ${_allRules.join(',')}] [--quiet]',
      );
      exit(0);
    } else if (a.startsWith('-')) {
      stderr.writeln('check_widgets: unknown flag: $a');
      exit(64);
    } else {
      positional.add(a);
    }
  }

  if (positional.isEmpty) positional.add('lib');

  final files = <File>[];
  for (final p in positional) {
    final dir = Directory(p);
    final file = File(p);
    if (dir.existsSync()) {
      files.addAll(
        dir
            .listSync(recursive: true)
            .whereType<File>()
            .where((f) => f.path.endsWith('.dart')),
      );
    } else if (file.existsSync()) {
      files.add(file);
    } else {
      stderr.writeln('check_widgets: no such file or directory: $p');
      exit(64);
    }
  }

  final targets = files.where((f) => !_isSkipped(_normalize(f.path))).toList()
    ..sort((a, b) => a.path.compareTo(b.path));

  final root = _packageRoot(positional.first);
  final ctx = _Context.load(root, rules);
  final violations = <Violation>[];

  for (final file in targets) {
    final path = _normalize(file.path);
    final shown = _rel(path, root);
    final raw = file.readAsStringSync();
    final src = _blankCommentsAndStrings(raw);
    final widgets = _widgetsIn(src);

    // --- single-widget ---------------------------------------------------
    if (rules.contains('single-widget') && widgets.length > 1) {
      final names = widgets.map((w) => w.name).join(', ');
      for (final w in widgets.skip(1)) {
        violations.add(
          Violation(
            shown,
            w.line,
            'single-widget',
            'this file declares ${widgets.length} widgets ($names) — one widget '
                'per file. Move `${w.name}` to its own file.',
          ),
        );
      }
    }

    // --- orphan-private --------------------------------------------------
    if (rules.contains('orphan-private') &&
        widgets.length == 1 &&
        widgets.first.isPrivate &&
        !src.contains('part of ')) {
      final w = widgets.first;
      violations.add(
        Violation(
          shown,
          w.line,
          'orphan-private',
          '`${w.name}` is private and alone in this file, so no other library '
              'can reference it. Dart privacy is per-library: rename it to '
              '`${w.name.substring(1)}`.',
        ),
      );
    }

    // --- widget-function -------------------------------------------------
    if (rules.contains('widget-function')) {
      for (final m in _widgetFnRe.allMatches(src)) {
        final name = m.group(3)!;
        if (name == 'build' || name == 'Function') continue;
        if (_precededByOverride(src, m.start)) continue;
        final line = _lineAt(src, m.start);
        final kind = m.group(2) != null ? 'getter' : 'method';
        violations.add(
          Violation(
            shown,
            line,
            'widget-function',
            '$kind `$name` returns ${m.group(1)} — a widget-returning $kind '
                'rebuilds with its parent every time and can never be const. '
                'Extract it into a widget class.',
          ),
        );
      }
    }

    // --- missing-story ---------------------------------------------------
    if (rules.contains('missing-story') && ctx.canCheckCatalogue) {
      for (final w in widgets) {
        if (ctx.hasStory(path, w.name)) continue;
        violations.add(
          Violation(
            shown,
            w.line,
            'missing-story',
            '`${w.name}` has no Widgetbook entry — Gate 1 requires a story '
                'covering every state across every theme, locale and breakpoint. '
                'Expected `${_storySibling(shown)}` or an `@UseCase(type: ${w.name})`.',
          ),
        );
      }
    }

    // --- missing-golden --------------------------------------------------
    if (rules.contains('missing-golden') && ctx.canCheckGoldens) {
      for (final w in widgets) {
        if (ctx.hasGolden(path, w.name)) continue;
        violations.add(
          Violation(
            shown,
            w.line,
            'missing-golden',
            '`${w.name}` is not covered by any golden test — Gate 1 requires a '
                'golden per scenario × mode.',
          ),
        );
      }
    }
  }

  // --- locale-coverage (repo-level, reported once) ------------------------
  if (rules.contains('locale-coverage') && ctx.canCheckLocales) {
    final missing = ctx.shippedLocales
        .where((l) => !ctx.catalogueLocales.contains(l))
        .toList();
    if (missing.isNotEmpty) {
      violations.add(
        Violation(
          ctx.widgetbookAppPath!,
          1,
          'locale-coverage',
          'the Widgetbook LocalizationAddon does not cover '
              '${missing.join(', ')} — the profile says this app ships '
              '${ctx.shippedLocales.join(', ')}. A widget is not verified in a '
              'locale it was never rendered in.',
        ),
      );
    }
  }

  if (!quiet) {
    stdout.writeln(
      'check_widgets: ${targets.length} file(s), '
      'rules: ${rules.join(', ')}',
    );
    for (final s in ctx.skips) {
      stdout.writeln('  SKIPPED  $s');
    }
  }

  if (violations.isEmpty) {
    stdout.writeln('check_widgets: PASS — 0 widget violations');
    exit(0);
  }

  final byRule = <String, int>{};
  for (final v in violations) {
    byRule[v.rule] = (byRule[v.rule] ?? 0) + 1;
  }

  stdout.writeln('check_widgets: FAIL — ${violations.length} violation(s)\n');
  for (final v in violations) {
    stdout.writeln(v);
  }
  stdout.writeln('\nBy rule:');
  byRule.forEach((rule, n) => stdout.writeln('  $rule: $n'));
  exit(1);
}

/// Everything the cross-file rules need, resolved once.
class _Context {
  _Context({
    required this.skips,
    required this.storyTypes,
    required this.storyFiles,
    required this.goldenNames,
    required this.catalogueDrivenGoldens,
    required this.shippedLocales,
    required this.catalogueLocales,
    required this.widgetbookAppPath,
    required this.canCheckCatalogue,
    required this.canCheckGoldens,
    required this.canCheckLocales,
  });

  final List<String> skips;
  final Set<String> storyTypes; // v3 @UseCase(type: X)
  final Set<String> storyFiles; // v4 <name>.stories.dart paths
  final Set<String> goldenNames; // widget names named in a golden test
  final bool catalogueDrivenGoldens; // a runner that goldens every story
  final List<String> shippedLocales;
  final Set<String> catalogueLocales;
  final String? widgetbookAppPath;
  final bool canCheckCatalogue;
  final bool canCheckGoldens;
  final bool canCheckLocales;

  bool hasStory(String widgetPath, String name) {
    if (storyFiles.contains(_canonical(_storySibling(widgetPath)))) return true;
    return storyTypes.contains(name);
  }

  bool hasGolden(String widgetPath, String name) {
    // A runner that walks the generated catalogue goldens every story, so a
    // catalogued widget is covered without being named anywhere.
    if (catalogueDrivenGoldens && hasStory(widgetPath, name)) return true;
    return goldenNames.contains(name);
  }

  static _Context load(String? root, List<String> rules) {
    final skips = <String>[];
    final storyTypes = <String>{};
    final storyFiles = <String>{};
    final goldenNames = <String>{};
    final catalogueLocales = <String>{};
    var catalogueDriven = false;
    String? wbApp;

    if (root == null) {
      skips.add('no pubspec.yaml found — cross-file rules not run');
      return _Context(
        skips: skips,
        storyTypes: storyTypes,
        storyFiles: storyFiles,
        goldenNames: goldenNames,
        catalogueDrivenGoldens: false,
        shippedLocales: const [],
        catalogueLocales: catalogueLocales,
        widgetbookAppPath: null,
        canCheckCatalogue: false,
        canCheckGoldens: false,
        canCheckLocales: false,
      );
    }

    final dartFiles = Directory(root)
        .listSync(recursive: true)
        .whereType<File>()
        .where((f) => f.path.endsWith('.dart'))
        .where((f) => !_normalize(f.path).contains('/build/'))
        .where((f) => !_normalize(f.path).contains('/.dart_tool/'))
        .toList();

    var anyGoldenFile = false;

    for (final f in dartFiles) {
      final path = _canonical(f.path);
      final rel = path.startsWith('$root/')
          ? path.substring(root.length + 1)
          : path;
      String content;
      try {
        content = f.readAsStringSync();
      } on FileSystemException {
        continue;
      }

      if (path.endsWith('.stories.dart')) storyFiles.add(path);

      if (content.contains('UseCase(')) {
        for (final m in RegExp(
          r'type:\s*([A-Za-z_][A-Za-z0-9_]*)',
        ).allMatches(content)) {
          storyTypes.add(m.group(1)!);
        }
      }

      if (content.contains('LocalizationAddon')) {
        wbApp ??= rel;
        for (final m in _localeRe.allMatches(content)) {
          catalogueLocales.add(m.group(1)!.toLowerCase());
        }
      }

      if (_goldenMarkers.any(content.contains)) {
        anyGoldenFile = true;
        // A runner that walks the generated catalogue covers every story
        // rather than naming widgets one by one.
        if (content.contains('directories.g.dart') ||
            content.contains('WidgetbookUseCase') ||
            content.contains('widgetbook_')) {
          catalogueDriven = true;
        }
        // Any capitalised identifier in a file that asserts a golden counts as
        // covered. Deliberately broad: `find.byType(PriceRow)` names the widget
        // without calling it, and over-matching here only ever suppresses a
        // report — never invents one.
        for (final m in RegExp(
          r'\b([A-Z][A-Za-z0-9_]*)\b',
        ).allMatches(content)) {
          goldenNames.add(m.group(1)!);
        }
      }
    }

    final hasCatalogue = storyFiles.isNotEmpty || storyTypes.isNotEmpty;
    if (rules.contains('missing-story') && !hasCatalogue) {
      skips.add(
        'missing-story — no Widgetbook catalogue found in this project',
      );
    }

    if (rules.contains('missing-golden') && !anyGoldenFile) {
      skips.add('missing-golden — no golden test found in this project');
    }

    final shipped = _shippedLocales(root);
    if (rules.contains('locale-coverage')) {
      if (shipped.isEmpty) {
        skips.add(
          'locale-coverage — no i18n.locales in .flutteryard/profile.md',
        );
      } else if (wbApp == null) {
        skips.add(
          'locale-coverage — no LocalizationAddon found in this project',
        );
      }
    }

    return _Context(
      skips: skips,
      storyTypes: storyTypes,
      storyFiles: storyFiles,
      goldenNames: goldenNames,
      catalogueDrivenGoldens: catalogueDriven,
      shippedLocales: shipped,
      catalogueLocales: catalogueLocales,
      widgetbookAppPath: wbApp,
      canCheckCatalogue: hasCatalogue,
      canCheckGoldens: anyGoldenFile,
      canCheckLocales: shipped.isNotEmpty && wbApp != null,
    );
  }
}

/// `i18n:\n  locales: [en, ar]` out of `.flutteryard/profile.md`.
List<String> _shippedLocales(String root) {
  final f = File('$root/.flutteryard/profile.md');
  if (!f.existsSync()) return const [];
  final lines = f.readAsLinesSync();
  var inI18n = false;
  for (final line in lines) {
    if (RegExp(r'^i18n:').hasMatch(line)) {
      inI18n = true;
      continue;
    }
    if (inI18n && RegExp(r'^\S').hasMatch(line)) inI18n = false;
    if (!inI18n) continue;
    final m = RegExp(r'^\s*locales:\s*\[(.*)\]').firstMatch(line);
    if (m != null) {
      return m
          .group(1)!
          .split(',')
          .map((s) => s.trim().replaceAll(RegExp("['\"]"), '').toLowerCase())
          .where((s) => s.isNotEmpty)
          .map((s) => s.split('-').first)
          .toList();
    }
  }
  return const [];
}

List<Widget> _widgetsIn(String src) {
  final out = <Widget>[];
  for (final m in _classRe.allMatches(src)) {
    if (!_widgetBases.contains(m.group(2))) continue;
    out.add(Widget(m.group(1)!, _lineAt(src, m.start)));
  }
  return out;
}

/// True when the declaration at [offset] is preceded by `@override`.
///
/// Overriding a framework method that returns a Widget — `buildSuggestions`,
/// `buildTransitions` — is required by the API, not the anti-pattern this rule
/// is looking for.
bool _precededByOverride(String src, int offset) {
  final before = src.substring(0, offset);
  final lines = before.split('\n');
  for (var i = lines.length - 1; i >= 0 && i >= lines.length - 4; i--) {
    final t = lines[i].trim();
    if (t.isEmpty) continue;
    return t.startsWith('@override') || t.contains('@override');
  }
  return false;
}

int _lineAt(String src, int offset) =>
    '\n'.allMatches(src.substring(0, offset)).length + 1;

String _storySibling(String widgetPath) {
  final noExt = widgetPath.substring(0, widgetPath.length - '.dart'.length);
  return '$noExt.stories.dart';
}

/// Replace the contents of comments and string literals with spaces, keeping
/// every newline so line numbers still line up. Without this, a commented-out
/// `// Widget _buildRow()` reports as a violation.
String _blankCommentsAndStrings(String src) {
  final out = StringBuffer();
  var i = 0;
  while (i < src.length) {
    final c = src[i];
    final next = i + 1 < src.length ? src[i + 1] : '';

    if (c == '/' && next == '/') {
      while (i < src.length && src[i] != '\n') {
        out.write(' ');
        i++;
      }
      continue;
    }
    if (c == '/' && next == '*') {
      out.write('  ');
      i += 2;
      while (i < src.length &&
          !(src[i] == '*' && i + 1 < src.length && src[i + 1] == '/')) {
        out.write(src[i] == '\n' ? '\n' : ' ');
        i++;
      }
      if (i < src.length) {
        out.write('  ');
        i += 2;
      }
      continue;
    }
    if (c == "'" || c == '"') {
      final triple = src.startsWith(c * 3, i);
      final delim = triple ? c * 3 : c;
      out.write(' ' * delim.length);
      i += delim.length;
      while (i < src.length) {
        if (src[i] == r'\' && !triple) {
          out.write('  ');
          i += 2;
          continue;
        }
        if (src.startsWith(delim, i)) {
          out.write(' ' * delim.length);
          i += delim.length;
          break;
        }
        out.write(src[i] == '\n' ? '\n' : ' ');
        i++;
      }
      continue;
    }
    out.write(c);
    i++;
  }
  return out.toString();
}

bool _isSkipped(String path) {
  const suffixes = [
    '.g.dart',
    '.freezed.dart',
    '.mocks.dart',
    '.gr.dart',
    '.config.dart',
    '.stories.dart',
  ];
  if (suffixes.any(path.endsWith)) return true;
  if (path.endsWith('_test.dart')) return true;
  return path.contains('/build/') ||
      path.contains('/.dart_tool/') ||
      path.contains('/test/');
}

String _normalize(String path) => path.replaceAll(r'\', '/');

/// Absolute, slash-normalised. Story lookup compares paths that arrive from two
/// different places — the command line and a recursive listing — so both sides
/// have to be reduced to the same basis or a widget with a story reports as
/// missing one.
String _canonical(String path) => _normalize(File(path).absolute.path);

/// Repo-relative for display. Absolute paths in a hook message are noise.
String _rel(String path, String? root) {
  if (root == null) return path;
  final c = _canonical(path);
  return c.startsWith('$root/') ? c.substring(root.length + 1) : path;
}

/// Nearest ancestor directory containing a pubspec.yaml, or null.
String? _packageRoot(String start) {
  var dir = Directory(start).existsSync()
      ? Directory(start).absolute
      : File(start).absolute.parent;
  while (true) {
    if (File('${dir.path}/pubspec.yaml').existsSync()) {
      return _normalize(dir.path);
    }
    final parent = dir.parent;
    if (parent.path == dir.path) return null;
    dir = parent;
  }
}
