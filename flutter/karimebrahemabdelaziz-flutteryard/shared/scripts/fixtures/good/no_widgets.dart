// FIXTURE — clean. A file with no widget in it is not a violation of
// anything. Fields and parameters typed Widget are not declarations that
// return one, and must not fire widget-function.

import 'package:flutter/material.dart';

class CardSlots {
  const CardSlots({required this.leading, this.trailing});

  final Widget leading;
  final Widget? trailing;
  final List<Widget> actions = const [];
}
