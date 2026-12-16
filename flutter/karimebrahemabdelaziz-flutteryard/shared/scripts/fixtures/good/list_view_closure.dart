// FIXTURE — clean. Not compiled; check_widgets.dart reads it as text.
//
// Closures returning widgets are REQUIRED by ListView.builder and friends.
// If widget-function ever fires here, the rule is broken.

import 'package:flutter/material.dart';

class ProductList extends StatelessWidget {
  const ProductList({required this.items, super.key});

  final List<String> items;

  @override
  Widget build(BuildContext context) {
    return ListView.builder(
      itemCount: items.length,
      itemBuilder: (context, index) => ListTile(title: Text(items[index])),
      separatorBuilder: (context, index) {
        return const Divider();
      },
    );
  }
}
