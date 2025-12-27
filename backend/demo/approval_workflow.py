"""
Approval Workflow Demo - Shows X-Ray tracking a multi-step approval process
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import os
from typing import Dict, Any
from xray.core import XRayContext


def submit_request(request_data: Dict[str, Any], trace) -> Dict[str, Any]:
    """Step 1: Submit a purchase request"""
    request_id = "REQ-2025-001"
    
    trace.add_step(
        step_name="submit_request",
        input_data={
            "requester": request_data["requester"],
            "item": request_data["item"],
            "amount": request_data["amount"],
            "justification": request_data["justification"]
        },
        output_data={
            "request_id": request_id,
            "status": "pending_manager_approval",
            "created_at": "2025-12-26T10:00:00Z"
        },
        reasoning=f"Created purchase request {request_id} for ${request_data['amount']}"
    )
    
    return {"request_id": request_id, "status": "pending_manager_approval"}


def manager_approval(request_id: str, request_data: Dict[str, Any], trace) -> Dict[str, Any]:
    """Step 2: Manager reviews and approves/rejects"""
    approved = request_data["amount"] <= 5000
    
    conditions_checked = [
        {
            "condition": "within_budget",
            "result": approved,
            "detail": f"${request_data['amount']} {'<=' if approved else '>'} $5000 manager limit"
        },
        {
            "condition": "valid_category",
            "result": True,
            "detail": "Category 'Equipment' is valid"
        },
        {
            "condition": "required_fields_complete",
            "result": True,
            "detail": "All required fields provided"
        }
    ]
    
    trace.add_step(
        step_name="manager_approval",
        input_data={"request_id": request_id},
        output_data={
            "decision": "approved" if approved else "rejected",
            "approver": "Sarah Johnson",
            "comments": "Approved - within budget limits" if approved else "Rejected - exceeds manager approval limit",
            "approved_at": "2025-12-26T10:15:00Z"
        },
        reasoning=f"Manager {'approved' if approved else 'rejected'} request based on amount threshold",
        approver="Sarah Johnson",
        approver_role="Engineering Manager",
        decision="approved" if approved else "rejected",
        decision_factors=conditions_checked,
        next_step="finance_approval" if approved and request_data["amount"] > 1000 else "complete"
    )
    
    return {
        "decision": "approved" if approved else "rejected",
        "next_step": "finance_approval" if approved and request_data["amount"] > 1000 else "complete"
    }


def finance_approval(request_id: str, request_data: Dict[str, Any], trace) -> Dict[str, Any]:
    """Step 3: Finance team final approval for large amounts"""
    budget_available = 100000
    
    financial_checks = [
        {
            "check": "budget_availability",
            "passed": True,
            "detail": f"Budget available: ${budget_available}, Requested: ${request_data['amount']}"
        },
        {
            "check": "quarterly_spending",
            "passed": True,
            "detail": "Q4 spending within limits"
        },
        {
            "check": "vendor_approved",
            "passed": True,
            "detail": "Vendor is on approved list"
        }
    ]
    
    approved = all(check["passed"] for check in financial_checks)
    
    trace.add_step(
        step_name="finance_approval",
        input_data={"request_id": request_id},
        output_data={
            "decision": "approved" if approved else "rejected",
            "approver": "Michael Chen",
            "budget_remaining": budget_available - request_data["amount"],
            "approved_at": "2025-12-26T10:30:00Z"
        },
        reasoning=f"Finance {'approved' if approved else 'rejected'} after reviewing budget and vendor status",
        approver="Michael Chen",
        approver_role="Finance Director",
        decision="approved" if approved else "rejected",
        financial_checks=financial_checks,
        budget_impact={
            "before": budget_available,
            "after": budget_available - request_data["amount"],
            "percentage_used": (request_data["amount"] / budget_available) * 100
        }
    )
    
    return {"decision": "approved" if approved else "rejected"}


def run_approval_workflow(request_data: Dict[str, Any], execution_id: str = None, storage_path: str = None):
    """Execute complete approval workflow"""
    try:
        from django.conf import settings
        storage_path = storage_path or getattr(settings, 'XRAY_STORAGE_PATH', 'xray_data')
    except ImportError:
        if storage_path is None:
            storage_path = str(Path(__file__).parent.parent / 'xray_data')
    
    from xray.core import XRay, XRayContext
    xray = XRay(storage_path=storage_path)
    
    with XRayContext(xray=xray, execution_id=execution_id, metadata={
        "workflow": "approval_workflow",
        "workflow_type": "multi_step_approval"
    }) as trace:
        # Step 1: Submit request
        result = submit_request(request_data, trace)
        
        # Step 2: Manager approval
        result = manager_approval(result["request_id"], request_data, trace)
        
        # Step 3: Finance approval (if needed)
        if result["next_step"] == "finance_approval":
            result = finance_approval("REQ-2025-001", request_data, trace)
        
        return {
            "execution_id": trace.execution_id,
            "final_decision": result["decision"]
        }


if __name__ == "__main__":
    request = {
        "requester": "John Doe",
        "item": "MacBook Pro M3",
        "amount": 2500,
        "justification": "Development machine for new project"
    }
    
    result = run_approval_workflow(request)
    print(f"Execution ID: {result['execution_id']}")
    print(f"Final Decision: {result['final_decision']}")

