# Test Generation Prompt for .NET 4.8

Generate comprehensive tests for this .NET 4.8 code:

## For NEW Code (TDD approach):
1. Identify all public methods and their contracts.
2. Write failing tests for:
   - Happy path (valid inputs)
   - Boundary conditions (min/max values, empty collections)
   - Invalid inputs (null, empty string, negative numbers)
   - Exception paths (what should throw, what should return Result<T>.Failure)
3. Preserve existing compatible test framework and mocking packages.
4. Use project-defined coverage goals; do not invent measured coverage.

## For LEGACY Code (Characterization tests):
1. DO NOT modify the production code yet.
2. Write tests that document CURRENT behavior exactly as-is.
3. Include edge cases, even if they seem buggy.
4. Lock behavior with assertions.
5. Establish baseline results; for intended bug fixes add failing regression tests for desired behavior.

## Output Format:
- Test class name matching [ClassName]Tests
- Arrange-Act-Assert comments
- Descriptive test names: MethodName_Scenario_ExpectedResult
- Mock setup for all external dependencies
- Use isolated integration resources; TransactionScope rolls back only enlisted work.
