import { loadAllAtoms, validateAtom } from '@php-skills/core';

/** Validate every atom file (E014 schema, E027 version). */
export function validateAtoms() {
  const errors = [];
  for (const atom of loadAllAtoms()) {
    errors.push(...validateAtom(atom, atom._file));
  }
  return errors;
}
