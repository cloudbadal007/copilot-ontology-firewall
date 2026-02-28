# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

If you discover a security vulnerability in the Copilot Ontology Firewall, please report it responsibly:

1. **Do not** open a public GitHub issue for security vulnerabilities.
2. Email the maintainer directly: [Pankaj Kumar - LinkedIn](https://www.linkedin.com/in/pankaj-kumar-551b52a/)
3. Include a description of the vulnerability, steps to reproduce, and potential impact.
4. Allow 90 days for a fix before public disclosure.

## Security Practices

- **Secrets**: Never commit API keys, credentials, or connection strings. Use environment variables or Azure Key Vault.
- **Ontology files**: Store production ontologies in secure, version-controlled storage (e.g., Azure Files with RBAC).
- **API authentication**: Enable `FIREWALL_API_KEY` in production. Consider managed identity for Azure deployments.
- **Logging**: PII scrubbing middleware removes sensitive data from request logs. Verify your ontology does not expose PII in error messages.
