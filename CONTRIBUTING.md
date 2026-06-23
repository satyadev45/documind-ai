# Contributing Guide

Thank you for your interest in contributing to DocuMind AI!

## Code Style

### Python
- Follow PEP 8 guidelines
- Use type hints
- Maximum line length: 100 characters
- Use docstrings for functions and classes

### JavaScript/TypeScript
- Use ESLint configuration
- Use Prettier for formatting
- Follow React best practices
- Use functional components with hooks

## Commit Messages

Follow conventional commits:
```
type(scope): subject

body

footer
```

Examples:
- `feat(chat): add streaming responses`
- `fix(upload): handle large PDF files`
- `docs(readme): update installation guide`

## Testing

### Backend
```bash
pytest
```

### Frontend
```bash
npm test
```

## Pull Request Process

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes
4. Commit with clear messages
5. Push to your fork
6. Create a Pull Request with description

## Documentation

- Update README.md for user-facing changes
- Add docstrings to new functions
- Update API documentation if adding endpoints
- Include code examples for complex features

## Reporting Issues

Include:
- Clear description of the issue
- Steps to reproduce
- Expected vs actual behavior
- Screenshots/logs if applicable
- Your environment (OS, Python version, Node version)

## Contact

For questions, please open a GitHub issue.
