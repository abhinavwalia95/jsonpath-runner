"""
jsonpath-runner - A Python library for running JSON-based workflows locally
"""

from .workflow import Workflow
from .states import TaskState, ChoiceState, WaitState, SucceedState, FailState, PassState
from .exceptions import WorkflowError, StateError, ExecutionError

__version__ = "0.1.0"
__all__ = [
    'Workflow',
    'TaskState',
    'ChoiceState',
    'WaitState',
    'SucceedState',
    'FailState',
    'PassState',
    'WorkflowError',
    'StateError',
    'ExecutionError'
]