// FIXTURE — 1 violation: widget-function.
// A widget-returning getter has exactly the same rebuild cost as a method,
// and is the form agents reach for when told "no _buildX methods".

import 'package:flutter/material.dart';

class OrderHeader extends StatelessWidget {
  const OrderHeader({super.key});

  Widget get _header => const Text('Order');

  @override
  Widget build(BuildContext context) => Column(children: [_header]);
}
