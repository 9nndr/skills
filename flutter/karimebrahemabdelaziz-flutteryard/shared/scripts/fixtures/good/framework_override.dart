// FIXTURE — clean. SearchDelegate forces you to override four methods that
// return Widget. They are the API, not the anti-pattern, and @override is
// what tells the rule apart.

import 'package:flutter/material.dart';

class ProductSearchDelegate extends StatelessWidget {
  const ProductSearchDelegate({super.key});

  @override
  Widget build(BuildContext context) => const SizedBox.shrink();

  @override
  Widget buildSuggestions(BuildContext context) => const SizedBox.shrink();

  @override
  Widget buildResults(BuildContext context) => const SizedBox.shrink();

  @override
  Widget buildLeading(BuildContext context) => const BackButton();

  @override
  List<Widget> buildActions(BuildContext context) => const [];
}
