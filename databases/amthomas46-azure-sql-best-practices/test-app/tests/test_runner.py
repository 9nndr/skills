#!/usr/bin/env python3
"""
test_runner.py - Automated Test Runner for Azure SQL Best Practices Skill

This script:
1. Analyzes test files for known violations
2. Compares against expected violations
3. Reports skill accuracy

Usage:
    python test_runner.py                    # Run all tests
    python test_runner.py --file <path>      # Test specific file
    python test_runner.py --report           # Generate detailed report
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Dict, Set
from enum import Enum

# Add scripts to path
sys.path.insert(0, str(Path(__file__).parent.parent / "skills" / "azure-sql-best-practices" / "scripts"))


class Severity(Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


@dataclass
class ExpectedViolation:
    file: str
    rule_id: str
    severity: str
    line_range: tuple  # (start, end) - approximate line range
    description: str


# Define expected violations for each test file
EXPECTED_VIOLATIONS = {
    "sql/procedures/bad_procedures.sql": [
        ExpectedViolation("sql/procedures/bad_procedures.sql", "query-avoid-select-star", "CRITICAL", (23, 28), "SELECT * in GetCustomerOrders"),
        ExpectedViolation("sql/procedures/bad_procedures.sql", "tsql-set-nocount", "MEDIUM", (18, 28), "Missing SET NOCOUNT ON in GetCustomerOrders"),
        ExpectedViolation("sql/procedures/bad_procedures.sql", "query-parameterize", "CRITICAL", (37, 45), "SQL injection in SearchProducts"),
        ExpectedViolation("sql/procedures/bad_procedures.sql", "query-avoid-cursors", "HIGH", (54, 80), "Cursor in UpdateOrderStatuses"),
        ExpectedViolation("sql/procedures/bad_procedures.sql", "tsql-error-handling", "HIGH", (88, 110), "Transaction without TRY-CATCH in ProcessPayment"),
        ExpectedViolation("sql/procedures/bad_procedures.sql", "query-sargable", "HIGH", (120, 135), "Non-SARGable predicates in GetReportData"),
    ],
    "sql/queries/bad_queries.sql": [
        ExpectedViolation("sql/queries/bad_queries.sql", "query-avoid-select-star", "CRITICAL", (8, 12), "SELECT * in Customer Search"),
        ExpectedViolation("sql/queries/bad_queries.sql", "query-sargable", "HIGH", (10, 12), "UPPER() function on column"),
        ExpectedViolation("sql/queries/bad_queries.sql", "query-avoid-select-star", "CRITICAL", (18, 25), "SELECT * in Order Report"),
        ExpectedViolation("sql/queries/bad_queries.sql", "query-sargable", "HIGH", (21, 24), "YEAR() and MONTH() on columns"),
    ],
    "python/bad_app.py": [
        ExpectedViolation("python/bad_app.py", "query-parameterize", "CRITICAL", (30, 35), "SQL injection in get_user_by_id"),
        ExpectedViolation("python/bad_app.py", "query-avoid-select-star", "CRITICAL", (30, 35), "SELECT * in get_user_by_id"),
        ExpectedViolation("python/bad_app.py", "connection-pooling", "HIGH", (30, 35), "No connection pooling in get_user_by_id"),
        ExpectedViolation("python/bad_app.py", "query-parameterize", "CRITICAL", (45, 55), "SQL injection in search_products"),
        ExpectedViolation("python/bad_app.py", "query-parameterize", "CRITICAL", (65, 75), "SQL injection in get_user_orders"),
        ExpectedViolation("python/bad_app.py", "connection-retry-logic", "HIGH", (80, 110), "No retry logic in insert_order"),
    ],
    "node/bad_app.js": [
        ExpectedViolation("node/bad_app.js", "query-parameterize", "CRITICAL", (30, 40), "SQL injection in getUserById"),
        ExpectedViolation("node/bad_app.js", "connection-pooling", "HIGH", (30, 40), "New pool per request in getUserById"),
        ExpectedViolation("node/bad_app.js", "query-parameterize", "CRITICAL", (50, 65), "SQL injection in searchProducts"),
        ExpectedViolation("node/bad_app.js", "query-parameterize", "CRITICAL", (75, 85), "SQL injection in getUserOrders"),
    ],
    "csharp/BadApp.cs": [
        ExpectedViolation("csharp/BadApp.cs", "query-parameterize", "CRITICAL", (30, 50), "SQL injection in GetUserById"),
        ExpectedViolation("csharp/BadApp.cs", "query-avoid-select-star", "CRITICAL", (30, 50), "SELECT * in GetUserById"),
        ExpectedViolation("csharp/BadApp.cs", "connection-pooling", "HIGH", (17, 20), "Pooling=false in connection string"),
        ExpectedViolation("csharp/BadApp.cs", "query-parameterize", "CRITICAL", (60, 80), "SQL injection in SearchProducts"),
    ],
}


def run_tsql_analyzer(file_path: str) -> List[Dict]:
    """Run the T-SQL analyzer and return violations."""
    try:
        from analyze_tsql import TSQLAnalyzer
        analyzer = TSQLAnalyzer()
        violations = analyzer.analyze_file(file_path)
        return [asdict(v) for v in violations]
    except Exception as e:
        print(f"Error running analyzer: {e}")
        return []


def check_file_for_patterns(file_path: str) -> List[Dict]:
    """
    Simple pattern matcher for Python/Node/C# files.
    In practice, the AI agent would do this analysis.
    """
    violations = []
    
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
        lines = content.split('\n')
    
    ext = Path(file_path).suffix
    
    # Check for SQL injection patterns
    sql_injection_patterns = [
        (r'f".*SELECT.*{', "f-string SQL"),
        (r'f".*INSERT.*{', "f-string SQL"),
        (r'f".*UPDATE.*{', "f-string SQL"),
        (r'f".*DELETE.*{', "f-string SQL"),
        (r'\+ *@?\w+ *\+.*SELECT', "concatenation SQL"),
        (r'`SELECT.*\${', "template literal SQL"),
        (r'\$".*SELECT.*{', "interpolated string SQL"),
    ]
    
    import re
    for i, line in enumerate(lines, 1):
        for pattern, desc in sql_injection_patterns:
            if re.search(pattern, line, re.IGNORECASE):
                violations.append({
                    'rule_id': 'query-parameterize',
                    'severity': 'CRITICAL',
                    'line_number': i,
                    'description': f'Potential SQL injection: {desc}'
                })
    
    # Check for SELECT *
    select_star_pattern = r'SELECT\s+\*\s+FROM'
    for i, line in enumerate(lines, 1):
        if re.search(select_star_pattern, line, re.IGNORECASE):
            violations.append({
                'rule_id': 'query-avoid-select-star',
                'severity': 'CRITICAL',
                'line_number': i,
                'description': 'SELECT * usage'
            })
    
    # Check for connection per request (simplified)
    if ext in ['.py', '.js', '.cs']:
        pool_patterns = [
            r'sql\.connect\(',    # Node mssql new connection
            r'pyodbc\.connect\(',  # Python new connection
            r'new SqlConnection',  # C# new connection in method
        ]
        for i, line in enumerate(lines, 1):
            for pattern in pool_patterns:
                if re.search(pattern, line):
                    # Check if it's inside a function (simplified check)
                    violations.append({
                        'rule_id': 'connection-pooling',
                        'severity': 'HIGH',
                        'line_number': i,
                        'description': 'New connection may indicate missing pooling'
                    })
    
    return violations


def run_tests() -> Dict:
    """Run all tests and return results."""
    results = {
        'total_files': 0,
        'files_with_violations': 0,
        'total_expected': 0,
        'total_detected': 0,
        'true_positives': 0,
        'false_negatives': 0,
        'by_file': {}
    }
    
    test_app_dir = Path(__file__).parent.parent / "test-app"
    
    for rel_path, expected_list in EXPECTED_VIOLATIONS.items():
        file_path = test_app_dir / rel_path
        
        if not file_path.exists():
            print(f"⚠️  File not found: {file_path}")
            continue
        
        results['total_files'] += 1
        results['total_expected'] += len(expected_list)
        
        # Run appropriate analyzer
        if file_path.suffix == '.sql':
            detected = run_tsql_analyzer(str(file_path))
        else:
            detected = check_file_for_patterns(str(file_path))
        
        results['total_detected'] += len(detected)
        
        # Compare detected vs expected
        detected_rules = set(v['rule_id'] for v in detected)
        expected_rules = set(e.rule_id for e in expected_list)
        
        matched = detected_rules & expected_rules
        missed = expected_rules - detected_rules
        
        results['true_positives'] += len(matched)
        results['false_negatives'] += len(missed)
        
        if detected:
            results['files_with_violations'] += 1
        
        results['by_file'][rel_path] = {
            'expected': len(expected_list),
            'detected': len(detected),
            'matched_rules': list(matched),
            'missed_rules': list(missed),
            'violations': detected
        }
    
    return results


def print_report(results: Dict):
    """Print test results."""
    print("\n" + "=" * 80)
    print("AZURE SQL BEST PRACTICES SKILL - TEST REPORT")
    print("=" * 80)
    
    print(f"\n📊 Summary:")
    print(f"   Files analyzed: {results['total_files']}")
    print(f"   Files with violations: {results['files_with_violations']}")
    print(f"   Expected violations: {results['total_expected']}")
    print(f"   Detected violations: {results['total_detected']}")
    
    if results['total_expected'] > 0:
        accuracy = results['true_positives'] / results['total_expected'] * 100
        print(f"   Detection accuracy: {accuracy:.1f}%")
    
    print("\n📁 By File:")
    for file_path, file_results in results['by_file'].items():
        status = "✅" if not file_results['missed_rules'] else "⚠️"
        print(f"\n   {status} {file_path}")
        print(f"      Expected: {file_results['expected']}, Detected: {file_results['detected']}")
        
        if file_results['matched_rules']:
            print(f"      ✓ Matched: {', '.join(file_results['matched_rules'])}")
        
        if file_results['missed_rules']:
            print(f"      ✗ Missed: {', '.join(file_results['missed_rules'])}")
    
    print("\n" + "=" * 80)
    
    if results['false_negatives'] == 0:
        print("🎉 All expected violations detected!")
    else:
        print(f"⚠️  {results['false_negatives']} violations not detected. Review detection rules.")
    
    print("=" * 80 + "\n")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Test Azure SQL Best Practices Skill')
    parser.add_argument('--file', type=str, help='Test specific file')
    parser.add_argument('--report', action='store_true', help='Generate detailed report')
    parser.add_argument('--json', action='store_true', help='Output as JSON')
    
    args = parser.parse_args()
    
    results = run_tests()
    
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print_report(results)
    
    # Exit with error if violations missed
    sys.exit(0 if results['false_negatives'] == 0 else 1)


if __name__ == "__main__":
    main()
