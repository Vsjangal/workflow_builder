"""
ETL Pipeline Demo - Shows X-Ray tracking data transformation workflow
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import os
from typing import Dict, Any, List
from xray.core import XRayContext


def extract_data(source_config: Dict[str, Any], trace) -> List[Dict[str, Any]]:
    """Step 1: Extract data from source"""
    # Simulate data extraction
    records = [
        {"id": 1, "name": "John Doe", "email": "john@example.com", "age": "30", "country": "USA"},
        {"id": 2, "name": "Jane Smith", "email": "jane@", "age": "25", "country": "UK"},
        {"id": 3, "name": "Bob Johnson", "email": "bob@example.com", "age": "invalid", "country": "Canada"},
        {"id": 4, "name": None, "email": "unknown@example.com", "age": "45", "country": "USA"},
        {"id": 5, "name": "Alice Brown", "email": "alice@example.com", "age": "28", "country": "Australia"},
    ]
    
    trace.add_step(
        step_name="extract",
        input_data={
            "source_type": source_config["type"],
            "source_location": source_config["location"],
            "query": source_config.get("query", "SELECT * FROM users")
        },
        output_data={
            "records_extracted": len(records),
            "sample_record": records[0] if records else None
        },
        reasoning=f"Extracted {len(records)} records from {source_config['type']} source",
        extraction_method="full_scan",
        extraction_time_ms=234,
        source_metadata={
            "last_modified": "2025-12-26T09:00:00Z",
            "table_size_mb": 15.3
        }
    )
    
    return records


def transform_data(records: List[Dict[str, Any]], trace) -> Dict[str, Any]:
    """Step 2: Transform and validate data"""
    transformed = []
    errors = []
    
    validation_rules = [
        {"rule": "email_format", "field": "email", "pattern": "@"},
        {"rule": "age_numeric", "field": "age", "type": "int"},
        {"rule": "name_required", "field": "name", "required": True}
    ]
    
    for record in records:
        record_errors = []
        
        # Validate email
        if "@" not in record.get("email", ""):
            record_errors.append({
                "field": "email",
                "error": "invalid_format",
                "value": record.get("email")
            })
        
        # Validate age
        try:
            age = int(record.get("age", 0))
            record["age"] = age
        except (ValueError, TypeError):
            record_errors.append({
                "field": "age",
                "error": "not_numeric",
                "value": record.get("age")
            })
        
        # Validate name
        if not record.get("name"):
            record_errors.append({
                "field": "name",
                "error": "required_field_missing",
                "value": None
            })
        
        if record_errors:
            errors.append({
                "record_id": record.get("id"),
                "errors": record_errors
            })
        else:
            # Transform: normalize email, add timestamp
            record["email"] = record["email"].lower()
            record["processed_at"] = "2025-12-26T10:00:00Z"
            transformed.append(record)
    
    trace.add_step(
        step_name="transform",
        input_data={"records_count": len(records)},
        output_data={
            "transformed_records": len(transformed),
            "error_records": len(errors),
            "success_rate": (len(transformed) / len(records)) * 100
        },
        reasoning=f"Applied validation and transformation rules. {len(transformed)} valid, {len(errors)} with errors",
        validation_rules=validation_rules,
        transformations_applied=[
            "email_normalization",
            "age_type_conversion",
            "timestamp_addition"
        ],
        errors=errors,
        error_summary={
            "email_format_errors": sum(1 for e in errors if any(err["field"] == "email" for err in e["errors"])),
            "age_type_errors": sum(1 for e in errors if any(err["field"] == "age" for err in e["errors"])),
            "name_missing_errors": sum(1 for e in errors if any(err["field"] == "name" for err in e["errors"]))
        }
    )
    
    return {"transformed": transformed, "errors": errors}


def load_data(records: List[Dict[str, Any]], destination_config: Dict[str, Any], trace) -> Dict[str, Any]:
    """Step 3: Load data to destination"""
    loaded_count = len(records)
    
    trace.add_step(
        step_name="load",
        input_data={"records_to_load": loaded_count},
        output_data={
            "records_loaded": loaded_count,
            "destination": destination_config["location"],
            "load_completed_at": "2025-12-26T10:01:00Z"
        },
        reasoning=f"Successfully loaded {loaded_count} records to {destination_config['type']} destination",
        load_method="bulk_insert",
        load_time_ms=456,
        destination_metadata={
            "table_name": destination_config["table"],
            "partition_key": "country",
            "write_mode": "append"
        },
        performance_metrics={
            "throughput_records_per_sec": loaded_count / 0.456,
            "data_size_mb": 0.5
        }
    )
    
    return {"loaded": loaded_count}


def run_etl_pipeline(source_config: Dict[str, Any], destination_config: Dict[str, Any], 
                     execution_id: str = None, storage_path: str = None):
    """Execute complete ETL pipeline"""
    try:
        from django.conf import settings
        storage_path = storage_path or getattr(settings, 'XRAY_STORAGE_PATH', 'xray_data')
    except ImportError:
        if storage_path is None:
            storage_path = str(Path(__file__).parent.parent / 'xray_data')
    
    from xray.core import XRay, XRayContext
    xray = XRay(storage_path=storage_path)
    
    with XRayContext(xray=xray, execution_id=execution_id, metadata={
        "workflow": "etl_pipeline",
        "workflow_type": "data_pipeline",
        "source": source_config["type"],
        "destination": destination_config["type"]
    }) as trace:
        # Extract
        records = extract_data(source_config, trace)
        
        # Transform
        result = transform_data(records, trace)
        
        # Load
        load_result = load_data(result["transformed"], destination_config, trace)
        
        return {
            "execution_id": trace.execution_id,
            "total_extracted": len(records),
            "total_loaded": load_result["loaded"],
            "total_errors": len(result["errors"])
        }


if __name__ == "__main__":
    source = {
        "type": "postgresql",
        "location": "postgres://localhost/users_db",
        "query": "SELECT * FROM users WHERE active = true"
    }
    
    destination = {
        "type": "data_warehouse",
        "location": "warehouse://prod/analytics",
        "table": "users_clean"
    }
    
    result = run_etl_pipeline(source, destination)
    print(f"Execution ID: {result['execution_id']}")
    print(f"Loaded: {result['total_loaded']}, Errors: {result['total_errors']}")

