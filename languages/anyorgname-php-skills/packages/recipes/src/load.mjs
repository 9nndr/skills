import fs from 'node:fs';
import path from 'node:path';
import { paths, readYaml, listDirs } from '@php-skills/core';

/** List recipe ids (directories under recipes/ that contain recipe.yaml). */
export function listRecipes() {
  return listDirs(paths.recipes)
    .filter((d) => d !== 'schemas' && fs.existsSync(path.join(paths.recipes, d, 'recipe.yaml')))
    .sort();
}

export function recipeFile(id) {
  return path.join(paths.recipes, id, 'recipe.yaml');
}

export function loadRecipe(id) {
  const file = recipeFile(id);
  if (!fs.existsSync(file)) return null;
  return { ...readYaml(file), _file: file };
}

export function loadAllRecipes() {
  return listRecipes().map(loadRecipe);
}

/** Set of recipe node ids: "recipe/{id}". */
export function recipeNodeIds() {
  return new Set(listRecipes().map((id) => `recipe/${id}`));
}
