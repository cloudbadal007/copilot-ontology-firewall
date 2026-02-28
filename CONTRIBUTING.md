# Contributing to Copilot Ontology Firewall

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Development Setup

```bash
git clone https://github.com/cloudbadal007/copilot-ontology-firewall.git
cd copilot-ontology-firewall
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
```

## Code Style

- **Formatting**: Use `black` for code formatting. Run `black .` before committing.
- **Imports**: Use `isort` for import ordering. Run `isort .` before committing.
- **Type hints**: All functions must have type hints on parameters and return values.
- **Docstrings**: All public functions and classes must have docstrings.

## Running Tests

```bash
pytest tests/ -v
```

All tests must pass before submitting a pull request.

## Pull Request Process

1. Fork the repository and create a feature branch.
2. Make your changes with clear, atomic commits.
3. Ensure all tests pass and code is formatted.
4. Update documentation if you change public APIs.
5. Submit a pull request with a clear description of the change.
6. Address any review feedback.

## Adding New Ontology Domains

See `ontology/README.md` for guidance on extending the ontology with new entity types, states, and roles.

## Questions?

Open a GitHub Discussion or reach out via [LinkedIn](https://www.linkedin.com/in/pankaj-kumar-551b52a/).
