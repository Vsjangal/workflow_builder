from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from xray.core import XRay
import os
from django.conf import settings
from demo.competitor_selection import find_competitor
from demo.approval_workflow import run_approval_workflow
from demo.etl_pipeline import run_etl_pipeline
from demo.fraud_detection import run_fraud_detection


@api_view(['GET'])
def list_executions(request):
    xray = XRay(storage_path=getattr(settings, 'XRAY_STORAGE_PATH', 'xray_data'))
    traces = xray.list_traces()
    return Response(traces)


@api_view(['GET'])
def get_execution(request, execution_id):
    xray = XRay(storage_path=getattr(settings, 'XRAY_STORAGE_PATH', 'xray_data'))
    trace = xray.load_trace(execution_id)
    
    if trace is None:
        return Response(
            {"error": "Execution not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    
    return Response(trace)


@api_view(['DELETE'])
def delete_execution(request, execution_id):
    xray = XRay(storage_path=getattr(settings, 'XRAY_STORAGE_PATH', 'xray_data'))
    storage_path = getattr(settings, 'XRAY_STORAGE_PATH', 'xray_data')
    file_path = os.path.join(storage_path, f"{execution_id}.json")
    
    if os.path.exists(file_path):
        os.remove(file_path)
        return Response({"message": "Execution deleted"})
    
    return Response(
        {"error": "Execution not found"},
        status=status.HTTP_404_NOT_FOUND
    )


@api_view(['POST'])
def run_demo(request):
    demo_type = request.data.get('demo_type', 'competitor_selection')
    storage_path = getattr(settings, 'XRAY_STORAGE_PATH', 'xray_data')
    
    try:
        if demo_type == 'competitor_selection':
            reference_product = request.data.get('reference_product', {
                "asin": "B0XYZ123",
                "title": "Stainless Steel Water Bottle 32oz Insulated",
                "category": "Sports & Outdoors",
                "price": 29.99,
                "rating": 4.2,
                "reviews": 1247,
            })
            result = find_competitor(reference_product, storage_path=storage_path)
            
        elif demo_type == 'approval_workflow':
            request_data = request.data.get('request_data', {
                "requester": "John Doe",
                "item": "MacBook Pro M3",
                "amount": 2500,
                "justification": "Development machine for new project"
            })
            result = run_approval_workflow(request_data, storage_path=storage_path)
            
        elif demo_type == 'etl_pipeline':
            source_config = request.data.get('source_config', {
                "type": "postgresql",
                "location": "postgres://localhost/users_db",
                "query": "SELECT * FROM users WHERE active = true"
            })
            destination_config = request.data.get('destination_config', {
                "type": "data_warehouse",
                "location": "warehouse://prod/analytics",
                "table": "users_clean"
            })
            result = run_etl_pipeline(source_config, destination_config, storage_path=storage_path)
            
        elif demo_type == 'fraud_detection':
            transaction = request.data.get('transaction', {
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
            })
            user_history = request.data.get('user_history', {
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
            })
            result = run_fraud_detection(transaction, user_history, storage_path=storage_path)
            
        else:
            return Response(
                {"error": f"Unknown demo_type: {demo_type}"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        return Response(result)
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
