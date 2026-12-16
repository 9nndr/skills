// FlutterYard viewer — a local server for the agent state dashboard.
//
//   dart run viewer/serve.dart [project-dir] [--port 4321] [--no-open]
//
// Zero dependencies: dart:io only, same as skills/architecture/scripts/
// check_layers.dart. It needs no pubspec, and it runs wherever Flutter runs —
// which in a Flutter project is guaranteed.
//
// It serves two things:
//   GET /          the dashboard (viewer/app.html)
//   GET /events    server-sent events, tailing .flutteryard/run/events.jsonl
//
// The hooks append to that file. This process only ever reads it.

import 'dart:async';
import 'dart:convert';
import 'dart:io';

const _defaultPort = 4321;

Future<void> main(List<String> args) async {
  var port = _defaultPort;
  var open = true;
  final positional = <String>[];

  for (var i = 0; i < args.length; i++) {
    switch (args[i]) {
      case '--port':
        if (i + 1 < args.length) port = int.tryParse(args[++i]) ?? _defaultPort;
      case '--no-open':
        open = false;
      case '-h':
      case '--help':
        stdout.writeln(
          'Usage: dart run viewer/serve.dart [project-dir] '
          '[--port N] [--no-open]',
        );
        return;
      default:
        if (!args[i].startsWith('-')) positional.add(args[i]);
    }
  }

  final projectDir = Directory(
    positional.isEmpty ? Directory.current.path : positional.first,
  ).absolute;

  if (!projectDir.existsSync()) {
    stderr.writeln('viewer: no such directory: ${projectDir.path}');
    exit(66);
  }

  final runDir = _findRunDir(projectDir);
  final eventsFile = File('${runDir.path}/events.jsonl');
  final page = _locatePage();

  if (page == null) {
    stderr.writeln('viewer: cannot find app.html next to serve.dart');
    exit(70);
  }

  HttpServer server;
  try {
    server = await HttpServer.bind(InternetAddress.loopbackIPv4, port);
  } on SocketException catch (e) {
    stderr.writeln('viewer: cannot bind port $port — ${e.osError?.message}');
    stderr.writeln('        try --port ${port + 1}');
    exit(70);
  }

  final url = 'http://localhost:$port';
  stdout
    ..writeln('FlutterYard viewer')
    ..writeln('  project  ${projectDir.path}')
    ..writeln(
      '  events   ${eventsFile.path}'
      '${eventsFile.existsSync() ? '' : '  (not created yet — it appears on the first hook)'}',
    )
    ..writeln('  serving  $url')
    ..writeln('')
    ..writeln('  Ctrl-C to stop.');

  if (open) unawaited(_openBrowser(url));

  // Not awaited: /events never returns while a browser is attached, so awaiting
  // the handler here would stop the server accepting anything else — including
  // the page itself on a second tab.
  await for (final req in server) {
    unawaited(_handle(req, eventsFile, page, projectDir));
  }
}

Future<void> _handle(
  HttpRequest req,
  File eventsFile,
  File page,
  Directory projectDir,
) async {
  try {
    switch (req.uri.path) {
      case '/events':
        await _streamEvents(req, eventsFile);
      case '/health':
        req.response
          ..headers.contentType = ContentType.json
          ..write(
            jsonEncode({
              'ok': true,
              'events': eventsFile.existsSync(),
              'project': projectDir.path,
            }),
          );
        await req.response.close();
      case '/':
      case '/index.html':
        req.response
          ..headers.contentType = ContentType.html
          ..headers.set('cache-control', 'no-store')
          ..write(page.readAsStringSync());
        await req.response.close();
      default:
        req.response.statusCode = HttpStatus.notFound;
        await req.response.close();
    }
  } catch (_) {
    // A disconnected browser is normal, not an error worth printing.
    try {
      await req.response.close();
    } catch (_) {}
  }
}

/// Walk up for an existing `.flutteryard`, else assume it belongs at the root
/// of the project we were pointed at. Creating it here means the viewer can be
/// started before the first hook ever fires.
Directory _findRunDir(Directory project) {
  var d = project;
  while (true) {
    final candidate = Directory('${d.path}/.flutteryard');
    if (candidate.existsSync()) {
      return Directory('${candidate.path}/run')..createSync(recursive: true);
    }
    if (Directory('${d.path}/.git').existsSync()) break;
    final parent = d.parent;
    if (parent.path == d.path) break;
    d = parent;
  }
  return Directory('${project.path}/.flutteryard/run')
    ..createSync(recursive: true);
}

File? _locatePage() {
  final self = File(Platform.script.toFilePath()).parent.path;
  for (final p in ['$self/app.html', 'viewer/app.html', 'app.html']) {
    final f = File(p);
    if (f.existsSync()) return f;
  }
  return null;
}

/// How long one SSE connection is allowed to live before the server closes it
/// and lets the browser reconnect. See the note on disconnects below.
const _streamLife = Duration(minutes: 15);

/// Idle gap after which a comment line is sent, purely to keep the connection
/// from being reaped by anything in between.
const _heartbeat = Duration(seconds: 15);

/// Tail the JSONL file over SSE.
///
/// Polling beats File.watch() here: watch semantics differ across platforms and
/// editors, and a stat every 300ms on one small file costs nothing. Truncation
/// is the case that matters — a new session rewrites the file from zero, and
/// the client has to be told to start over rather than fed garbage.
///
/// Two things dart:io makes you say out loud:
///
///   * `bufferOutput` defaults to true, and a buffered HttpResponse holds the
///     body back regardless of `flush()`. Without the line below the browser
///     receives the headers and then nothing, forever.
///   * A closed browser is NOT observable here. `res.done` does not complete
///     and `flush()` does not throw when the peer goes away, so a stream would
///     otherwise poll on behalf of a tab that closed an hour ago. Hence the
///     lifetime cap: every connection ends on its own, and EventSource
///     reconnects the ones that are still watching. The id on each event is the
///     byte offset it ended at, so a reconnect resumes there rather than
///     replaying the run into a timeline that already has it.
Future<void> _streamEvents(HttpRequest req, File file) async {
  final res = req.response;
  res.bufferOutput = false;
  res.headers
    ..set('content-type', 'text/event-stream')
    ..set('cache-control', 'no-cache')
    ..set('connection', 'keep-alive')
    ..set('x-accel-buffering', 'no');

  final resuming = int.tryParse(req.headers.value('last-event-id') ?? '');
  var offset = (resuming != null && resuming > 0) ? resuming : 0;
  var carry = '';

  void send(String event, String data, {int? id}) {
    if (id != null) res.write('id: $id\n');
    res.write('event: $event\ndata: $data\n\n');
  }

  // A resume point past the end of the file means the run was restarted while
  // this client was away: start over and tell it to clear.
  if (offset > 0 && (!file.existsSync() || file.lengthSync() < offset)) {
    offset = 0;
    send('reset', '{}');
  }

  send('hello', jsonEncode({'ok': true, 'resumed': offset > 0}));

  final life = Stopwatch()..start();
  var lastWrite = life.elapsed;

  while (life.elapsed < _streamLife) {
    try {
      if (!file.existsSync()) {
        offset = 0;
        carry = '';
      } else {
        final len = file.lengthSync();

        if (len < offset) {
          // Truncated: a new run began.
          offset = 0;
          carry = '';
          send('reset', '{}');
          lastWrite = life.elapsed;
        }

        if (len > offset) {
          final raf = file.openSync();
          try {
            raf.setPositionSync(offset);
            final bytes = raf.readSync(len - offset);
            // Where the bytes we are about to emit began, in the file.
            var cursor = offset - utf8.encode(carry).length;
            offset = len;
            final text = carry + utf8.decode(bytes, allowMalformed: true);
            final parts = text.split('\n');
            // A trailing fragment means the writer is mid-line; hold it.
            carry = parts.removeLast();
            for (final line in parts) {
              // Each event's id is the offset just past its own newline, so a
              // reconnect resumes at the next line — never mid-batch.
              cursor += utf8.encode(line).length + 1;
              final t = line.trim();
              if (t.isEmpty) continue;
              try {
                jsonDecode(t); // validate before forwarding
                send('event', t, id: cursor);
              } catch (_) {
                // Half-written or corrupt line: skip it, keep the stream alive.
              }
            }
            lastWrite = life.elapsed;
          } finally {
            raf.closeSync();
          }
        }
      }
      if (life.elapsed - lastWrite >= _heartbeat) {
        res.write(': ping\n\n');
        lastWrite = life.elapsed;
      }
      await res.flush();
    } catch (_) {
      break;
    }
    await Future<void>.delayed(const Duration(milliseconds: 300));
  }

  try {
    await res.close();
  } catch (_) {}
}

Future<void> _openBrowser(String url) async {
  await Future<void>.delayed(const Duration(milliseconds: 250));
  try {
    if (Platform.isMacOS) {
      await Process.run('open', [url]);
    } else if (Platform.isLinux) {
      await Process.run('xdg-open', [url]);
    } else if (Platform.isWindows) {
      await Process.run('cmd', ['/c', 'start', '', url]);
    }
  } catch (_) {
    // Headless or no browser: the URL is already printed.
  }
}
