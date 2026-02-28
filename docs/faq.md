# FAQ

## Why "Ontology Firewall"?

The firewall sits between the AI agent and enterprise systems. It blocks actions that are semantically invalid (wrong entity type), violate state machines (invalid transitions), or exceed authorization (role/value thresholds). "Ontology" because the entity model is formally defined in OWL.

## What's the $1.8M vendor contract example?

A Copilot agent approved a $1.8M vendor contract because it matched keywords ("approve", "contract") but the user had only Procurement Manager authority (limit $500K). The agent had no semantic understanding of authorization thresholds. This firewall blocks such actions.

## Can I use this with other AI platforms besides Copilot?

Yes. The API is REST. Any agent (Salesforce Agentforce, custom LLM app, etc.) can call `/validate` before executing actions. The connector schema and setup guide are Copilot-specific.

## How do I add a new entity type?

1. Add the class to your OWL ontology.
2. Add state machine transitions in `state_machine.py` (or rely on parent fallback).
3. Add auth rules if the entity has value thresholds.

## Does this replace database constraints?

No. It's a pre-action gate. Database constraints still apply when data is written. The firewall prevents invalid actions from ever reaching the system.

## How does this relate to github.com/cloudbadal007/ontology-firewall?

This repo extends the original general-purpose ontology firewall with a Microsoft Copilot-specific integration layer (Custom Connector, topic flow examples, deployment for Azure).
