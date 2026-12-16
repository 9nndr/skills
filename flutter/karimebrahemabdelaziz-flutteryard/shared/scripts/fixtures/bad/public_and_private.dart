// FIXTURE — 1 violation: single-widget.
// Private sub-widgets are still widgets. Under one-widget-per-file this must
// be split, which makes _CardHeader public — the privacy consequence.

import 'package:flutter/material.dart';

class ProductCard extends StatelessWidget {
  const ProductCard({super.key});

  @override
  Widget build(BuildContext context) => const Column(
        children: [_CardHeader()],
      );
}

class _CardHeader extends StatelessWidget {
  const _CardHeader();

  @override
  Widget build(BuildContext context) => const SizedBox.shrink();
}
