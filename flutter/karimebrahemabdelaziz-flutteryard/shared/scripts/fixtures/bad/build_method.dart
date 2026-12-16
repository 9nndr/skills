// FIXTURE — 1 violation: widget-function.
// The most common Flutter performance mistake: a method returning a Widget
// rebuilds with its parent every time and can never be const.

import 'package:flutter/material.dart';

class CheckoutSummary extends StatelessWidget {
  const CheckoutSummary({super.key});

  Widget _buildRow(String label) {
    return Row(children: [Text(label)]);
  }

  @override
  Widget build(BuildContext context) {
    return Column(children: [_buildRow('Total')]);
  }
}
