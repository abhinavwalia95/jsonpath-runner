"""
JSONPath Runner - A Python library for running JSONPath-based workflows
"""
from .workflow import Workflow
from .exceptions import WorkflowError, StateError, ValidationError, ResourceError

__version__ = "1.0.0"

__all__ = [
    "Workflow",
    "WorkflowError",
    "StateError",
    "ValidationError",
    "ResourceError"
]