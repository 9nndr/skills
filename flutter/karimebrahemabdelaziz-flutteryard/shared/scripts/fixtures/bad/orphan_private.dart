// FIXTURE — 1 violation: orphan-private.
// The dead end one-widget-per-file creates. Dart privacy is per-library, so
// a private widget alone in a file cannot be referenced by anything.

import 'package:flutter/material.dart';

class _CardHeader extends StatelessWidget {
  const _CardHeader();

  @override
  Widget build(BuildContext context) => const SizedBox.shrink();
}
