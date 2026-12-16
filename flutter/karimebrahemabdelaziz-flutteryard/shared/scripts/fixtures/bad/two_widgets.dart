// FIXTURE — 1 violation: single-widget.
// Two public widgets in one file.

import 'package:flutter/material.dart';

class ProductCard extends StatelessWidget {
  const ProductCard({super.key});

  @override
  Widget build(BuildContext context) => const SizedBox.shrink();
}

class ProductBadge extends StatelessWidget {
  const ProductBadge({super.key});

  @override
  Widget build(BuildContext context) => const SizedBox.shrink();
}
