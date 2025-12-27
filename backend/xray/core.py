import json
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional
from pathlib import Path
import threading


class XRayTrace:
    def __init__(self, execution_id: Optional[str] = None):
        self.execution_id = execution_id or str(uuid.uuid4())
        self.steps: List[Dict[str, Any]] = []
        self.start_time = datetime.now()
        self.end_time: Optional[datetime] = None
        self.metadata: Dict[str, Any] = {}
        self._lock = threading.Lock()

    def add_step(
        self,
        step_name: str,
        input_data: Optional[Dict[str, Any]] = None,
        output_data: Optional[Dict[str, Any]] = None,
        reasoning: Optional[str] = None,
        **kwargs: Any
    ):
        """
        Record a step in the execution trace.
        
        Args:
            step_name: Name/identifier for this step
            input_data: Data that went into this step
            output_data: Data produced by this step
            reasoning: Human-readable explanation of the decision/logic
            **kwargs: Any additional custom fields for this step
        
        Common patterns (optional):
            - filters_applied: For filtering steps
            - evaluations: For evaluation/validation steps
            - ranking_criteria: For ranking steps
            - ranked_candidates: For ranking results
            - selection: For final selection
            - approver: For approval workflows
            - decision: For decision workflows
            - error: For error/exception information
            - metrics: For performance/business metrics
        """
        step = {
            "step": step_name,
            "timestamp": datetime.now().isoformat(),
            "input": input_data or {},
            "output": output_data or {},
        }

        if reasoning:
            step["reasoning"] = reasoning

        # Add all custom fields
        for key, value in kwargs.items():
            if value is not None:
                step[key] = value

        with self._lock:
            self.steps.append(step)

    def end(self):
        self.end_time = datetime.now()

    def to_dict(self) -> Dict[str, Any]:
        duration = None
        if self.end_time:
            duration = (self.end_time - self.start_time).total_seconds()

        return {
            "execution_id": self.execution_id,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_seconds": duration,
            "steps": self.steps,
            "metadata": self.metadata,
        }


class XRayStorage:
    def __init__(self, storage_path: str = "xray_data"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    def save(self, trace: XRayTrace):
        trace_dict = trace.to_dict()
        file_path = self.storage_path / f"{trace.execution_id}.json"

        with self._lock:
            with open(file_path, "w") as f:
                json.dump(trace_dict, f, indent=2)

    def load(self, execution_id: str) -> Optional[Dict[str, Any]]:
        file_path = self.storage_path / f"{execution_id}.json"
        if not file_path.exists():
            return None

        with open(file_path, "r") as f:
            return json.load(f)

    def list_all(self) -> List[Dict[str, Any]]:
        traces = []
        for file_path in self.storage_path.glob("*.json"):
            try:
                with open(file_path, "r") as f:
                    trace = json.load(f)
                    traces.append({
                        "execution_id": trace.get("execution_id"),
                        "start_time": trace.get("start_time"),
                        "end_time": trace.get("end_time"),
                        "duration_seconds": trace.get("duration_seconds"),
                        "step_count": len(trace.get("steps", [])),
                    })
            except Exception:
                continue

        return sorted(traces, key=lambda x: x.get("start_time", ""), reverse=True)


class XRay:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, storage_path: str = "xray_data"):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(XRay, cls).__new__(cls)
                    cls._instance.storage = XRayStorage(storage_path)
                    cls._instance.active_traces: Dict[str, XRayTrace] = {}
        return cls._instance

    def start_trace(self, execution_id: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None) -> XRayTrace:
        trace = XRayTrace(execution_id)
        if metadata:
            trace.metadata = metadata
        self.active_traces[trace.execution_id] = trace
        return trace

    def get_trace(self, execution_id: str) -> Optional[XRayTrace]:
        return self.active_traces.get(execution_id)

    def end_trace(self, execution_id: str, save: bool = True):
        trace = self.active_traces.get(execution_id)
        if trace:
            trace.end()
            if save:
                self.storage.save(trace)
            del self.active_traces[execution_id]
            return trace
        return None

    def save_trace(self, trace: XRayTrace):
        self.storage.save(trace)

    def load_trace(self, execution_id: str) -> Optional[Dict[str, Any]]:
        return self.storage.load(execution_id)

    def list_traces(self) -> List[Dict[str, Any]]:
        return self.storage.list_all()


class XRayContext:
    def __init__(self, xray: XRay, execution_id: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None):
        self.xray = xray
        self.trace = xray.start_trace(execution_id, metadata)
        self.execution_id = self.trace.execution_id

    def __enter__(self):
        return self.trace

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.xray.end_trace(self.execution_id, save=True)

