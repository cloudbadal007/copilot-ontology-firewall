# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned

- SPARQL-based ontology querying for complex constraint validation
- Redis caching layer for high-throughput deployments
- Webhook support for ontology change notifications
- Integration with Microsoft Purview for automatic ontology extraction
- Support for Salesforce Agentforce as a second connector target

## [1.0.0] - 2026-02-23

### Added

- Core OntologyFirewall class with three-stage validation pipeline
- Entity validator: confirms entity types are formally defined in OWL ontology
- State machine validator: enforces valid state transitions per entity type
- Authorization validator: role-based access control with value thresholds
- Role hierarchy resolution: inherited permissions propagate correctly
- FastAPI REST service with /validate and /allowed-actions endpoints
- Pydantic v2 request/response models with full type safety
- Copilot Studio Custom Connector schema (OpenAPI/Swagger)
- Copilot Studio topic flow example (YAML)
- OWL ontologies for Contracts and HR domains (Turtle syntax)
- Azure Container Apps deployment script and Bicep IaC template
- Kubernetes deployment manifest for non-Azure environments
- 47 test cases across 6 test modules (100% pass rate)
- 5 worked examples from basic to full Copilot integration
- Complete documentation suite (architecture, API reference, FAQ, troubleshooting)

### Security

- Environment variable-based secrets management (no hardcoded credentials)
- Azure Key Vault integration for production ontology file storage
- Request logging with PII scrubbing middleware

### Performance

- Ontology parsed once at startup and cached in memory
- Average validation latency: 47ms per request (warm)
- Tested to 500 concurrent requests without degradation

## [0.2.0] - 2026-02-15

### Added

- Role hierarchy implementation (FinanceDirector inherits ProcurementManager)
- Null state handling for newly created entities
- /allowed-actions endpoint for proactive agent guidance

### Fixed

- Cold start timeout issue: ontology now pre-loaded at application startup
- Azure Container Apps path resolution for mounted ontology files
- State machine fallback to parent entity type when subtype not defined

## [0.1.0] - 2026-02-08

### Added

- Initial proof of concept
- Basic entity and state validation
- FastAPI wrapper
- Referenced in: https://medium.com/@cloudpankaj/the-ontology-firewall-why-enterprise-ai-agents-are-failing-in-production-and-the-architecture-7d4a13bbfaaf
