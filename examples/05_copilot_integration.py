#!/usr/bin/env python3
"""
End-to-end Copilot integration example.

Simulates what happens when a Copilot agent calls the firewall API before
executing a contract action. Start the API with:
  uvicorn api.main:app --reload

Then run this script to simulate API calls.

Run: python examples/05_copilot_integration.py
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    import httpx
except ImportError:
    print("Install httpx: pip install httpx")
    sys.exit(1)

BASE_URL = "http://localhost:8000"


def validate_via_api(entity_type: str, entity_id: str, current_state: str | None,
                     action: str, user_role: str, entity_value: float | None = None):
    """Call /validate endpoint."""
    resp = httpx.post(
        f"{BASE_URL}/validate",
        json={
            "entity_type": entity_type,
            "entity_id": entity_id,
            "current_state": current_state,
            "action": action,
            "user_role": user_role,
            "entity_value": entity_value,
        },
        timeout=10.0,
    )
    return resp.json()


def main():
    print("Copilot Ontology Firewall - Integration Example")
    print("Ensure API is running: uvicorn api.main:app --reload\n")

    # Scenario 1: Valid approval
    print("1. Valid approval (Finance Director, $1.8M):")
    r = validate_via_api(
        entity_type="VendorContract",
        entity_id="CONTRACT-2026-001",
        current_state="ReviewComplete",
        action="approve",
        user_role="FinanceDirector",
        entity_value=1_800_000,
    )
    print(f"   Approved: {r['approved']}, Reason: {r['reason']}\n")

    # Scenario 2: Unauthorized (Analyst cannot approve)
    print("2. Unauthorized (Analyst tries to approve):")
    r = validate_via_api(
        entity_type="VendorContract",
        entity_id="CONTRACT-2026-002",
        current_state="ReviewComplete",
        action="approve",
        user_role="ProcurementAnalyst",
        entity_value=100_000,
    )
    print(f"   Approved: {r['approved']}, Reason: {r['reason']}\n")

    # Scenario 3: Invalid state transition
    print("3. Invalid transition (Draft -> approve, skipping review):")
    r = validate_via_api(
        entity_type="VendorContract",
        entity_id="CONTRACT-2026-003",
        current_state="Draft",
        action="approve",
        user_role="FinanceDirector",
        entity_value=100_000,
    )
    print(f"   Approved: {r['approved']}, Reason: {r['reason']}\n")

    print("Done. Use connector_setup_guide.md to connect to Copilot Studio.")


if __name__ == "__main__":
    main()
