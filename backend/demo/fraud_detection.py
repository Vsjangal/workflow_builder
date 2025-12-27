"""
Fraud Detection Demo - Shows X-Ray tracking a security/risk assessment workflow
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from typing import Dict, Any, List
from xray.core import XRayContext


def analyze_transaction_pattern(transaction: Dict[str, Any], user_history: Dict[str, Any], trace) -> Dict[str, Any]:
    """Step 1: Analyze transaction patterns against user behavior"""
    
    avg_transaction = user_history["avg_transaction_amount"]
    transaction_amount = transaction["amount"]
    amount_deviation = abs(transaction_amount - avg_transaction) / avg_transaction if avg_transaction > 0 else 0
    
    patterns_analyzed = [
        {
            "pattern": "transaction_size",
            "risk_level": "high" if amount_deviation > 3 else "medium" if amount_deviation > 1.5 else "low",
            "detail": f"Amount ${transaction_amount} vs avg ${avg_transaction} (deviation: {amount_deviation:.2f}x)"
        },
        {
            "pattern": "transaction_frequency",
            "risk_level": "medium" if user_history["daily_transactions"] > 10 else "low",
            "detail": f"{user_history['daily_transactions']} transactions today vs avg {user_history['avg_daily_transactions']}"
        },
        {
            "pattern": "merchant_category",
            "risk_level": "low" if transaction["merchant_category"] in user_history["common_categories"] else "medium",
            "detail": f"Category '{transaction['merchant_category']}' {'is' if transaction['merchant_category'] in user_history['common_categories'] else 'is not'} in user's common categories"
        }
    ]
    
    high_risk_count = sum(1 for p in patterns_analyzed if p["risk_level"] == "high")
    medium_risk_count = sum(1 for p in patterns_analyzed if p["risk_level"] == "medium")
    
    overall_risk = "high" if high_risk_count > 0 else "medium" if medium_risk_count > 1 else "low"
    risk_score = (high_risk_count * 30) + (medium_risk_count * 15)
    
    trace.add_step(
        step_name="pattern_analysis",
        input_data={
            "transaction_id": transaction["id"],
            "amount": transaction["amount"],
            "merchant": transaction["merchant"],
            "user_id": user_history["user_id"]
        },
        output_data={
            "risk_level": overall_risk,
            "risk_score": risk_score,
            "patterns_flagged": high_risk_count + medium_risk_count
        },
        reasoning=f"Analyzed behavioral patterns: {high_risk_count} high-risk, {medium_risk_count} medium-risk indicators detected",
        patterns_analyzed=patterns_analyzed,
        behavioral_baseline={
            "avg_transaction": avg_transaction,
            "common_categories": user_history["common_categories"],
            "account_age_days": user_history["account_age_days"]
        }
    )
    
    return {
        "risk_level": overall_risk,
        "risk_score": risk_score,
        "patterns": patterns_analyzed
    }


def check_location_anomalies(transaction: Dict[str, Any], user_history: Dict[str, Any], trace) -> Dict[str, Any]:
    """Step 2: Check for location-based anomalies"""
    
    current_location = transaction["location"]
    last_location = user_history["last_transaction_location"]
    home_country = user_history["home_country"]
    
    checks = []
    flags = []
    
    if current_location["country"] != last_location["country"]:
        time_diff_hours = 2
        distance_km = 8000
        
        is_impossible = distance_km > time_diff_hours * 900
        
        checks.append({
            "check": "impossible_travel",
            "flagged": is_impossible,
            "severity": "critical" if is_impossible else "none",
            "detail": f"{distance_km}km in {time_diff_hours}h from {last_location['city']}, {last_location['country']} to {current_location['city']}, {current_location['country']}"
        })
        
        if is_impossible:
            flags.append("impossible_travel")
    
    is_high_risk_country = current_location["country"] in ["Country-X", "Country-Y"]
    checks.append({
        "check": "high_risk_location",
        "flagged": is_high_risk_country,
        "severity": "high" if is_high_risk_country else "none",
        "detail": f"Transaction in {current_location['country']} {'(high-risk country)' if is_high_risk_country else '(normal country)'}"
    })
    
    if is_high_risk_country:
        flags.append("high_risk_country")
    
    is_foreign = current_location["country"] != home_country
    checks.append({
        "check": "foreign_transaction",
        "flagged": is_foreign,
        "severity": "medium" if is_foreign else "none",
        "detail": f"Transaction in {current_location['country']}, user home country is {home_country}"
    })
    
    if is_foreign:
        flags.append("foreign_country")
    
    critical_flags = sum(1 for c in checks if c.get("severity") == "critical")
    high_flags = sum(1 for c in checks if c.get("severity") == "high")
    
    location_risk_score = (critical_flags * 40) + (high_flags * 20) + (len(flags) * 5)
    location_risk = "critical" if critical_flags > 0 else "high" if high_flags > 0 else "medium" if len(flags) > 0 else "low"
    
    trace.add_step(
        step_name="location_analysis",
        input_data={
            "current_location": current_location,
            "last_location": last_location
        },
        output_data={
            "risk_level": location_risk,
            "risk_score": location_risk_score,
            "flags": flags
        },
        reasoning=f"Location analysis detected {len(flags)} anomalies: {', '.join(flags) if flags else 'none'}",
        location_checks=checks,
        geolocation_data={
            "ip_address": transaction.get("ip_address", "203.0.113.42"),
            "device_location_match": True,
            "vpn_detected": False
        }
    )
    
    return {
        "risk_level": location_risk,
        "risk_score": location_risk_score,
        "flags": flags
    }


def ml_model_scoring(transaction: Dict[str, Any], pattern_result: Dict[str, Any], 
                     location_result: Dict[str, Any], trace) -> Dict[str, Any]:
    """Step 3: ML model evaluation"""
    
    features = {
        "amount": transaction["amount"],
        "merchant_category": transaction["merchant_category"],
        "pattern_risk_score": pattern_result["risk_score"],
        "location_risk_score": location_result["risk_score"],
        "time_of_day": transaction["hour"],
        "day_of_week": transaction["day_of_week"]
    }
    
    fraud_probability = 0.72 if pattern_result["risk_score"] > 30 or location_result["risk_score"] > 40 else 0.23
    
    feature_importance = [
        {"feature": "pattern_risk_score", "importance": 0.35, "contribution": pattern_result["risk_score"] * 0.35},
        {"feature": "location_risk_score", "importance": 0.30, "contribution": location_result["risk_score"] * 0.30},
        {"feature": "amount", "importance": 0.15, "contribution": (transaction["amount"] / 1000) * 0.15},
        {"feature": "time_of_day", "importance": 0.10, "contribution": 0.05},
        {"feature": "merchant_category", "importance": 0.10, "contribution": 0.03}
    ]
    
    trace.add_step(
        step_name="ml_scoring",
        input_data={
            "features": features,
            "feature_count": len(features)
        },
        output_data={
            "fraud_probability": fraud_probability,
            "confidence": 0.89,
            "model_version": "v2.3.1"
        },
        reasoning=f"ML model predicts {fraud_probability:.2%} fraud probability based on {len(features)} features",
        model_details={
            "model_type": "gradient_boosted_trees",
            "training_date": "2025-12-01",
            "accuracy": 0.94,
            "precision": 0.91,
            "recall": 0.87
        },
        feature_importance=feature_importance,
        prediction_explainability={
            "top_fraud_indicators": [
                f"High pattern risk score: {pattern_result['risk_score']}",
                f"Location anomalies: {', '.join(location_result['flags']) if location_result['flags'] else 'none'}"
            ],
            "shap_values": {
                "pattern_risk": 0.42,
                "location_risk": 0.38,
                "amount": 0.12
            }
        }
    )
    
    return {
        "fraud_probability": fraud_probability,
        "confidence": 0.89
    }


def make_decision(transaction: Dict[str, Any], ml_result: Dict[str, Any], 
                 pattern_result: Dict[str, Any], location_result: Dict[str, Any], trace) -> Dict[str, Any]:
    """Step 4: Final decision with rule-based override"""
    
    fraud_prob = ml_result["fraud_probability"]
    
    decision_rules = [
        {
            "rule": "high_fraud_probability",
            "triggered": fraud_prob > 0.7,
            "action": "block",
            "detail": f"Fraud probability {fraud_prob:.2%} exceeds 70% threshold"
        },
        {
            "rule": "medium_fraud_with_location_risk",
            "triggered": fraud_prob > 0.5 and location_result["risk_level"] in ["critical", "high"],
            "action": "block",
            "detail": f"Medium fraud risk ({fraud_prob:.2%}) combined with {location_result['risk_level']} location risk"
        },
        {
            "rule": "impossible_travel",
            "triggered": "impossible_travel" in location_result.get("flags", []),
            "action": "block",
            "detail": "Impossible travel detected - must be fraudulent"
        },
        {
            "rule": "low_risk",
            "triggered": fraud_prob < 0.3 and pattern_result["risk_level"] == "low",
            "action": "approve",
            "detail": f"Low fraud risk ({fraud_prob:.2%}) with normal patterns"
        }
    ]
    
    triggered_rules = [r for r in decision_rules if r["triggered"]]
    
    if any(r["action"] == "block" for r in triggered_rules):
        decision = "blocked"
        action_reason = triggered_rules[0]["detail"]
    elif any(r["action"] == "approve" for r in triggered_rules):
        decision = "approved"
        action_reason = "Transaction approved - low risk indicators"
    else:
        decision = "review"
        action_reason = f"Moderate risk ({fraud_prob:.2%}) requires manual review"
    
    trace.add_step(
        step_name="final_decision",
        input_data={
            "fraud_probability": fraud_prob,
            "pattern_risk": pattern_result["risk_level"],
            "location_risk": location_result["risk_level"]
        },
        output_data={
            "decision": decision,
            "requires_manual_review": decision == "review",
            "decided_at": "2025-12-27T14:30:00Z"
        },
        reasoning=action_reason,
        decision_rules=decision_rules,
        triggered_rules=[r["rule"] for r in triggered_rules],
        risk_summary={
            "overall_risk": "high" if decision == "blocked" else "medium" if decision == "review" else "low",
            "fraud_probability": fraud_prob,
            "pattern_risk_score": pattern_result["risk_score"],
            "location_risk_score": location_result["risk_score"],
            "total_risk_score": pattern_result["risk_score"] + location_result["risk_score"]
        },
        next_steps={
            "blocked": ["Send SMS alert to customer", "Lock card temporarily", "Require verification"],
            "review": ["Queue for analyst review", "Request additional verification"],
            "approved": ["Process transaction normally"]
        }[decision]
    )
    
    return {
        "decision": decision,
        "reason": action_reason
    }


def run_fraud_detection(transaction: Dict[str, Any], user_history: Dict[str, Any], 
                       execution_id: str = None, storage_path: str = None):
    """Execute complete fraud detection workflow"""
    try:
        from django.conf import settings
        storage_path = storage_path or getattr(settings, 'XRAY_STORAGE_PATH', 'xray_data')
    except ImportError:
        if storage_path is None:
            storage_path = str(Path(__file__).parent.parent / 'xray_data')
    
    from xray.core import XRay, XRayContext
    xray = XRay(storage_path=storage_path)
    
    with XRayContext(xray=xray, execution_id=execution_id, metadata={
        "workflow": "fraud_detection",
        "workflow_type": "security_analysis",
        "transaction_id": transaction["id"],
        "user_id": user_history["user_id"]
    }) as trace:
        pattern_result = analyze_transaction_pattern(transaction, user_history, trace)
        
        location_result = check_location_anomalies(transaction, user_history, trace)
        
        ml_result = ml_model_scoring(transaction, pattern_result, location_result, trace)
        
        decision_result = make_decision(transaction, ml_result, pattern_result, location_result, trace)
        
        return {
            "execution_id": trace.execution_id,
            "decision": decision_result["decision"],
            "reason": decision_result["reason"]
        }


if __name__ == "__main__":
    transaction = {
        "id": "TXN-2025-12-27-8392",
        "amount": 2450.00,
        "merchant": "Electronics Store",
        "merchant_category": "Electronics",
        "location": {
            "city": "London",
            "country": "UK",
            "coordinates": {"lat": 51.5074, "lon": -0.1278}
        },
        "ip_address": "203.0.113.42",
        "hour": 14,
        "day_of_week": "Friday"
    }
    
    user_history = {
        "user_id": "USER-5231",
        "avg_transaction_amount": 85.50,
        "daily_transactions": 3,
        "avg_daily_transactions": 2.5,
        "common_categories": ["Groceries", "Gas Stations", "Restaurants"],
        "home_country": "USA",
        "account_age_days": 487,
        "last_transaction_location": {
            "city": "New York",
            "country": "USA",
            "coordinates": {"lat": 40.7128, "lon": -74.0060}
        }
    }
    
    result = run_fraud_detection(transaction, user_history)
    print(f"Execution ID: {result['execution_id']}")
    print(f"Decision: {result['decision']}")
    print(f"Reason: {result['reason']}")

