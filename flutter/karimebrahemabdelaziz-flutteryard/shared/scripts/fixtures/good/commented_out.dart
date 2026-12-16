// FIXTURE — clean. Everything that looks like a violation here is inside a
// comment or a string literal. This is the case check_layers.dart cannot
// handle and check_widgets.dart blanks before matching.

import 'package:flutter/material.dart';

class PriceTag extends StatelessWidget {
  const PriceTag({required this.label, super.key});

  final String label;

  // Widget _buildOldRow() => const SizedBox();
  // Widget get _oldHeader => const SizedBox();

  /* An older revision had:
     class SecondWidget extends StatelessWidget {}
     Widget _buildFooter() => const SizedBox();
  */

  @override
  Widget build(BuildContext context) {
    const hint = 'class Ghost extends StatelessWidget — in a string';
    return Text('$label $hint');
  }
}
