"""
Example: Creating a Custom Workflow with X-Ray

This demonstrates how EASY it is to add a new workflow:
1. Import XRay
2. Wrap your workflow with XRayContext
3. Call trace.add_step() with whatever data makes sense
4. Run it - the dashboard automatically visualizes it!

"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from xray.core import XRay, XRayContext


def your_custom_step_1(data, trace):
    """Your business logic here"""
    result = {"processed": data["input"] * 2}
    
    trace.add_step(
        step_name="custom_processing",
        input_data={"input": data["input"]},
        output_data=result,
        reasoning="Doubled the input value",
        custom_metric=42,
        any_field_you_want="goes here"
    )
    
    return result


def your_custom_step_2(data, trace):
    """More business logic"""
    result = {"final": data["processed"] + 10}
    
    trace.add_step(
        step_name="custom_finalization",
        input_data=data,
        output_data=result,
        reasoning="Added 10 to the result",
        your_custom_data=["can", "be", "anything"]
    )
    
    return result


def run_your_custom_workflow(input_value: int):
    """Execute your workflow with X-Ray tracking"""
    storage_path = str(Path(__file__).parent.parent / 'xray_data')
    xray = XRay(storage_path=storage_path)
    
    with XRayContext(xray=xray, metadata={"workflow": "your_custom_workflow"}) as trace:
        result1 = your_custom_step_1({"input": input_value}, trace)
        result2 = your_custom_step_2(result1, trace)
        
        return {
            "execution_id": trace.execution_id,
            "result": result2
        }


if __name__ == "__main__":
    result = run_your_custom_workflow(5)
    print(f"Execution ID: {result['execution_id']}")
    print(f"Result: {result['result']}")
    print("\n✅ Check the dashboard - your workflow is automatically visualized!")
    print("   No UI changes needed!")

