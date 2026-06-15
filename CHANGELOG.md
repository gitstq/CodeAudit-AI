# Changelog

## [1.0.0] - 2026-06-15

### 🎉 Initial Release

- Core code analysis engine with multi-language support (Python, JavaScript/TypeScript, Go, Rust, Java)
- 18 built-in audit rules across 3 categories:
  - **Security**: Hardcoded secrets, SQL injection, eval/exec, insecure deserialization, debug mode, weak hashes
  - **Performance**: Inefficient loops, string concatenation, repeated method calls, nested loops
  - **Maintainability**: Line length, TODO/FIXME, deep nesting, bare except, unused imports, function length, magic numbers
- Intelligent optimization plan generation with effort estimation
- Multiple output formats: Rich terminal, JSON
- CLI with configurable severity filtering and exclude patterns
- Zero LLM dependency with optional AI enhancement support
- Full test coverage with pytest
- CI/CD ready with GitHub Actions workflow
