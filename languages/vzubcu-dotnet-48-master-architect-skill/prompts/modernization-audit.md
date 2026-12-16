# Legacy Modernization Audit Prompt for .NET 4.8

Analyze this .NET Framework 4.8 codebase and provide a modernization roadmap:

1. **Architecture Assessment**: Is business logic coupled to System.Web/System.Windows.Forms?
2. **Technology Inventory**: List all legacy technologies (WebForms, WCF, EF6 EDMX, ASMX, Remoting).
3. **Extraction Feasibility**: What can be moved after verifying API and package compatibility?
4. **Migration Priority Matrix**: Rank by effort vs value (Quick Wins, Medium, Long-term).
5. **Risk Assessment**: What breaks if we migrate X? Rollback strategy?
6. **Testing Strategy**: Characterization tests needed? Coverage gaps?
7. **Target Architecture**: Compare maintenance with separately authorized modernization; justify each supported target and technology.
8. **Phase Plan**: Evidence-based increments with deliverables, rollback and validation criteria.

Output as structured markdown with tables and diagrams.
