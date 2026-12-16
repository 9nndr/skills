#!/usr/bin/env node
import { main } from '../src/cli.mjs';

main(process.argv.slice(2))
  .then((code) => process.exit(code || 0))
  .catch((err) => {
    console.error(`\x1b[31mfatal:\x1b[0m ${err.stack || err.message}`);
    process.exit(2);
  });
