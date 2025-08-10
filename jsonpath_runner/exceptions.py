"""
Custom exceptions for jsonpath-runner
"""

class WorkflowError(Exception):
    """Base exception for workflow-related errors"""
    pass

class StateError(WorkflowError):
    """Exception raised for state-related errors"""
    pass

class ExecutionError(WorkflowError):
    """Exception raised for execution-related errors"""
    pass

class ValidationError(WorkflowError):
    """Exception raised for validation errors"""
    pass

class ResourceError(WorkflowError):
    """Exception raised for resource-related errors"""
    pass

class InputOutputError(WorkflowError):
    """Exception raised for input/output processing errors"""
    pass