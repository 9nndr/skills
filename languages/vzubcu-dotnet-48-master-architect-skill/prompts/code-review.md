# Code Review Prompt for .NET 4.8

Review the following .NET Framework 4.8 code for:

1. **SOLID Principles**: Single Responsibility? Open/Closed?
2. **Thread Safety**: Dispatcher.Invoke/Control.Invoke used correctly? ConfigureAwait(false) where captured context is unnecessary?
3. **Memory Management**: Owned resources disposed? WCF Close/Abort? Event handler leaks?
4. **Security**: OS TLS policy and protocol negotiation? Parameterized queries? Input validation?
5. **Null Safety**: Null checks present? ?? throw pattern?
6. **Async Safety**: No .Result/.Wait() on UI/ASP.NET threads?
7. **Testability**: Can this be unit tested? Dependencies injectable?
8. **C# Version**: Exact target/language, reference assemblies and package assets verified? No unapproved runtime or language changes?

Provide specific line-by-line feedback with severity: [CRITICAL], [WARNING], [INFO].
Suggest concrete fixes with code examples.
