## Development Principles

### General
- Understand the existing implementation before making changes.
- Follow the existing architecture and design philosophy.
- Do not introduce unnecessary abstractions, dependencies, or complexity.
- Prefer simple, maintainable implementations over clever solutions.
- Do not implement features that were not requested.

### Architecture
- Do not change the core architecture without discussing the proposal first.
- Maintain consistency between Engine, Scene, Gameobject, and Component APIs.
- Follow the existing context-based initialization pattern.
- Check component dependencies and initialization order before modifying component behavior.
- Do not introduce pygame.sprite unless explicitly requested.

### API Design
- Treat PyGamekit as a reusable framework, not just a game project.
- Prioritize API consistency, usability, and extensibility.
- Consider how framework users will interact with new features.
- Avoid breaking changes unless explicitly approved.
- Update the public API exports in package/__init__.py when necessary.

### Implementation Workflow
1. Inspect relevant source files and their dependencies.
2. Understand the current behavior and identify potential side effects.
3. Propose an implementation approach for significant changes.
4. Implement only the agreed scope.
5. Run appropriate tests or verification.
6. Summarize modified files, behavior changes, and remaining issues.

### Code Changes
- Preserve existing naming conventions and coding style.
- Add type hints where appropriate.
- Avoid duplicating existing functionality.
- Do not silently change existing public APIs.
- Update relevant documentation when behavior or APIs change.

### Git
- Never commit or push without explicit permission.
- Do not modify main directly.
- Preserve unrelated working-tree changes.
- Review the diff before considering a task complete.