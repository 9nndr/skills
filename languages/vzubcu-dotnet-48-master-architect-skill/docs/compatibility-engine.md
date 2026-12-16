# Compatibility inventory

Run `python scripts/inspect_framework.py /path/to/solution` (Python 3.9+). Use `--no-source` to omit heuristic C# scans. JSON output is deterministic for an unchanged checkout; exit 0 means no findings at the configured threshold, 1 findings, 2 invalid input. `--fail-on warning|error|never` selects the threshold.

It inventories classic/SDK projects, declared target/language/platform properties, imports, packages.config, PackageReference and existing restore asset target names, resolved direct/transitive package library IDs and compile/runtime asset paths. It flags mixed/older/unresolved targets, selected package/API candidates and unsupported-scope literal declarations. It never builds, restores, modifies source, evaluates MSBuild, resolves symbols, confirms package compatibility, or reads app/web.config values (configuration filenames are inventoried). Heuristics can be false positives or miss issues. Verify with Windows MSBuild and the actual target packs. Use a trusted checkout, not untrusted massive filesystems. For installed skill use the bundled copy under scripts/.

On a recent Windows MSBuild, query evaluated properties (when supported) with MSBuild.exe Project.csproj -getProperty:TargetFramework,TargetFrameworkVersion,LangVersion,PlatformTarget -p:Configuration=Release; older MSBuild may require a diagnostic build or preprocessed project. Do not execute MSBuild on an untrusted project.

Next evidence: evaluate each relevant configuration/platform with MSBuild, examine actual reference and restore assets, compile and run tests, verify deployment/runtime separately.
