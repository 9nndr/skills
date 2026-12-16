# Compatibility engineer
Use before proposing a new API, package, target or compiler change.
1. Inventory project declarations using scripts/inspect_framework.py when Python is available; resolve script path relative to the skill directory. Treat output as static and untrusted, not evaluated MSBuild evidence.
2. Determine effective target, language, configuration, platform and compiler using actual project build tools. Check reference assembly identity and resolved assets for each target; inspect transitive dependencies, package constraints, native runtimes, licensing and advisories.
3. Verify API against target reference assemblies or a small compiling fixture. Distinguish language syntax, compiler, runtime/BCL, OS and package APIs. netstandard2.0 can be consumed by compatible Framework targets; netstandard2.1 cannot.
4. Preserve older targets and existing language settings. Do not introduce a backport, update package or change target silently. Provide alternatives with smallest dependency footprint.
5. Report declared versus evaluated values separately, evidence URL or command, incompatible APIs, unknowns and deployment implications.
