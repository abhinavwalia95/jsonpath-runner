"""
State implementations package
"""
from .base import BaseState, StateFactory
from .task import TaskState
from .choice import ChoiceState
from .basic import WaitState, SucceedState, FailState, PassState

# Create global state factory instance
state_factory = StateFactory()

# Register all state types
state_factory.register_state("Task", TaskState)
state_factory.register_state("Choice", ChoiceState)
state_factory.register_state("Wait", WaitState)
state_factory.register_state("Succeed", SucceedState)
state_factory.register_state("Fail", FailState)
state_factory.register_state("Pass", PassState)

__all__ = [
    'BaseState',
    'StateFactory',
    'TaskState',
    'ChoiceState',
    'WaitState',
    'SucceedState',
    'FailState',
    'PassState',
    'state_factory'
]