# Copilot Ontology Firewall 🛡️

> Stop Microsoft Copilot agents from making production AI failures.
> Production-ready semantic validation layer built on OWL ontologies.

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com/)
[![OWL](https://img.shields.io/badge/OWL-rdflib%207.x-orange.svg)](https://rdflib.readthedocs.io/)
[![Azure](https://img.shields.io/badge/Azure-Container%20Apps-0078D4.svg)](https://azure.microsoft.com/en-us/products/container-apps/)
[![Tests](https://github.com/cloudbadal007/copilot-ontology-firewall/actions/workflows/test.yml/badge.svg)](https://github.com/cloudbadal007/copilot-ontology-firewall/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## The Problem in One Sentence

A Copilot agent approved a **$1.8M vendor contract** it had no authorization to approve — because it matched keywords ("approve", "contract") not semantics. The user had Procurement Manager authority (limit $500K). The agent had no understanding of role-based value thresholds.

## What This Does

- **Entity check**: Confirms entity types (e.g., `VendorContract`) are formally defined in the OWL ontology.
- **State check**: Enforces valid state transitions (e.g., `Draft` → `submit` → `InReview`; cannot skip to `Approved`).
- **Authorization check**: Role-based access control with value thresholds (Manager ≤ $500K approve, Director any value).

## Quick Start (Under 5 Minutes)

```bash
git clone https://github.com/cloudbadal007/copilot-ontology-firewall.git
cd copilot-ontology-firewall
pip install -r requirements.txt
python examples/01_basic_validation.py
```

## Architecture

```
User → Copilot Studio → Firewall API → [Entity] → [State] → [Auth] → Execute / Reject
                                              ↓         ↓         ↓
                                         OWL check  State machine  RBAC + thresholds
```

## The Three Validators

| Validator | Purpose | Example |
|-----------|---------|---------|
| **Entity** | Is the entity type in the ontology? | `firewall.validate_entity("VendorContract")` |
| **State** | Is the transition valid? | `firewall.validate_state_transition("VendorContract", "Draft", "submit")` |
| **Authorization** | Can the role perform the action at this value? | `firewall.validate_authorization("ProcurementManager", "approve", 450_000)` |

## Copilot Studio Integration

See [copilot_connector/connector_setup_guide.md](copilot_connector/connector_setup_guide.md) for step-by-step setup.

## Deployment

See [deployment/deployment_guide.md](deployment/deployment_guide.md) for Azure Container Apps, Docker Compose, and Kubernetes.

## Article Series

- **Part 1**: Why Every AI Agent Needs an Ontology
- **Part 2**: OntoGuard — I Built an Ontology Firewall in 48 Hours
- **Part 3**: [The Ontology Firewall: Why Enterprise AI Agents Are Failing in Production](https://medium.com/@cloudpankaj/the-ontology-firewall-why-enterprise-ai-agents-are-failing-in-production-and-the-architecture-7d4a13bbfaaf)
- **Part 4**: I Built an Ontology Firewall for Microsoft Copilot in 48 Hours (this repo)

## Connect With The Author

- [Medium](https://medium.com/@cloudpankaj)
- [LinkedIn](https://www.linkedin.com/in/pankaj-kumar-551b52a/)
- [X (Twitter)](https://x.com/CloudyPankaj)
- [Substack](https://badalaiworld.substack.com/)
- [GitHub](https://github.com/cloudbadal007)
- [YouTube](https://www.youtube.com/@TheCivicStack)

## Related Project

This repo extends and complements [github.com/cloudbadal007/ontology-firewall](https://github.com/cloudbadal007/ontology-firewall) (the original general-purpose firewall) with a Microsoft Copilot-specific integration layer.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT License. See [LICENSE](LICENSE).
