#!/bin/bash
# Compose Multiplatform dependency check and parse one-click script
# Usage: ./compose-multiplatform-check-and-parse.sh VERSION [VERSION ...]
# Example: ./compose-multiplatform-check-and-parse.sh 1.10.0
#          ./compose-multiplatform-check-and-parse.sh 1.8.2 1.9.3 1.10.0

set -e

# Check if version number parameter is provided
if [ $# -eq 0 ]; then
	echo "Error: At least one version number must be specified"
	echo "Usage: $0 VERSION [VERSION ...]"
	echo "Example: $0 1.10.0"
	echo "         $0 1.8.2 1.9.3 1.10.0"
	exit 1
fi

# Get all version number parameters
VERSIONS=("$@")

# Set paths (script is in scripts/ directory, need to go back to project root)
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILL_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
PROJECT_DIR="${SKILL_DIR}/assets/dependency-checker"
RESULTS_DIR="${PROJECT_DIR}/compose-multiplatform-checker/results"
REFERENCES_DIR="${SKILL_DIR}/references"
PARSE_SCRIPT="${SCRIPT_DIR}/compose-multiplatform-parse-dependencies.py"

# Enter project directory
cd "$PROJECT_DIR"

# Create necessary directories (if they don't exist)
mkdir -p "$RESULTS_DIR"
mkdir -p "$REFERENCES_DIR"

# Process each version
success_count=0
fail_count=0

for CMP_VERSION in "${VERSIONS[@]}"; do
	OUTPUT_FILE="${RESULTS_DIR}/compose-multiplatform-dependencies-${CMP_VERSION}.txt"
	REPORT_FILE="${REFERENCES_DIR}/compose-multiplatform-dependencies-${CMP_VERSION}.md"

	echo ""
	echo "=== Processing version ${CMP_VERSION} ==="

	# Step 1: Generate dependency tree (if it doesn't exist or is empty)
	if [ ! -f "$OUTPUT_FILE" ] || [ ! -s "$OUTPUT_FILE" ]; then
		echo "Generating dependency tree for ${CMP_VERSION}..."

		# Execute Gradle command and extract dependency tree
		GRADLE_OUTPUT=$(./gradlew :compose-multiplatform-checker:dependencies \
			--configuration commonMainResolvableDependenciesMetadata \
			-Pcmp.version=$CMP_VERSION \
			--console=plain 2>&1)

		# Extract dependency tree section from output and write directly to file
		echo "$GRADLE_OUTPUT" | sed -n '/^commonMainResolvableDependenciesMetadata$/,/^$/p' | sed '$d' >"$OUTPUT_FILE"

		# Check if file was successfully generated
		if [ ! -s "$OUTPUT_FILE" ]; then
			echo "[FAIL] ${CMP_VERSION} failed or version does not exist (output is empty)"
			fail_count=$((fail_count + 1))
			continue
		fi

		lines=$(wc -l <"$OUTPUT_FILE" | tr -d ' ')
		echo "[OK] Dependency tree generation completed (${lines} lines)"
		echo "Output file: ${OUTPUT_FILE}"
	else
		lines=$(wc -l <"$OUTPUT_FILE" | tr -d ' ')
		echo "[OK] Dependency tree already exists (${lines} lines), skipping generation"
		echo "File: ${OUTPUT_FILE}"
	fi

	# Step 2: Generate dependency report
	echo "Generating dependency report for ${CMP_VERSION}..."

	# Call Python script to generate report
	if python3 "$PARSE_SCRIPT" "$CMP_VERSION" 2>&1; then
		if [ -f "$REPORT_FILE" ]; then
			echo "[OK] Dependency report generation completed"
			echo "Report file: ${REPORT_FILE}"
			success_count=$((success_count + 1))
		else
			echo "[FAIL] ${CMP_VERSION} report generation failed (file not created)"
			fail_count=$((fail_count + 1))
		fi
	else
		echo "[FAIL] ${CMP_VERSION} report generation failed"
		fail_count=$((fail_count + 1))
	fi
done

echo ""
echo "=== Processing Complete ==="
echo "Success: ${success_count} versions"
if [ $fail_count -gt 0 ]; then
	echo "Failed: ${fail_count} versions"
	exit 1
fi
