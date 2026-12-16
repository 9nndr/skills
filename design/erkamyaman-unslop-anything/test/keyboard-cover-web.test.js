"use strict";

const test = require("node:test");
const assert = require("node:assert");
const { scanSource, rules } = require("../skills/unslop-anything/scripts/detect.js");

const bare =
  'import { TextInput, View } from "react-native";\n\nexport default function Login() {\n  return (\n    <View>\n      <TextInput placeholder="Email" />\n    </View>\n  );\n}\n';

test("keyboard-cover stays quiet on web projects (issue #361)", () => {
  const rulesFor = (kind) =>
    scanSource(bare, "app/login.tsx", kind ? { kind } : undefined)
      .filter((f) => f.rule === "keyboard-cover")
      .map((f) => f.rule);
  assert.deepStrictEqual(rulesFor("web"), []);
  assert.deepStrictEqual(rulesFor("mobile"), ["keyboard-cover"]);
  assert.deepStrictEqual(rulesFor("universal"), ["keyboard-cover"]);
  assert.deepStrictEqual(rulesFor(), ["keyboard-cover"]);
});

test("keyboard-cover declares mobile and universal platforms (issue #361)", () => {
  const rule = rules.find((r) => r.id === "keyboard-cover");
  assert.ok(rule, "keyboard-cover rule is missing");
  assert.deepStrictEqual(rule.platforms, ["mobile", "universal"]);
});
