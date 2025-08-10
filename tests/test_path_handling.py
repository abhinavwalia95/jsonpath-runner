"""
Tests for JSONPath handling in states
"""
import pytest
from datetime import datetime

from jsonpath_runner.states.base import BaseState
from jsonpath_runner.states.task import TaskState
from jsonpath_runner.states.basic import PassState
from jsonpath_runner.exceptions import StateError

class TestState(BaseState):
    """Test state for path handling"""
    def _execute(self, input_data):
        return {"result": "test"}

def test_input_path_basic():
    """Should extract data using InputPath"""
    state = TestState({
        "Type": "Test",
        "InputPath": "$.data"
    })
    
    result = state.execute({
        "data": {"value": 42},
        "other": "ignored"
    })
    
    assert result == {"value": 42}

def test_input_path_missing():
    """Should return empty dict for missing InputPath"""
    state = TestState({
        "Type": "Test",
        "InputPath": "$.missing"
    })
    
    result = state.execute({"data": 42})
    assert result == {}

def test_result_path_basic():
    """Should store result at ResultPath"""
    state = TestState({
        "Type": "Test",
        "ResultPath": "$.output"
    })
    
    result = state.execute({"input": 42})
    assert result == {
        "input": 42,
        "output": {"result": "test"}
    }

def test_result_path_nested():
    """Should create nested structure for ResultPath"""
    state = TestState({
        "Type": "Test",
        "ResultPath": "$.nested.output"
    })
    
    result = state.execute({"input": 42})
    assert result == {
        "input": 42,
        "nested": {
            "output": {"result": "test"}
        }
    }

def test_result_path_root():
    """Should replace entire output for root ResultPath"""
    state = TestState({
        "Type": "Test",
        "ResultPath": "$"
    })
    
    result = state.execute({"input": 42})
    assert result == {"result": "test"}

def test_output_path_basic():
    """Should extract data using OutputPath"""
    state = TestState({
        "Type": "Test",
        "ResultPath": "$.output",
        "OutputPath": "$.output"
    })
    
    result = state.execute({"input": 42})
    assert result == {"result": "test"}

def test_output_path_missing():
    """Should return empty dict for missing OutputPath"""
    state = TestState({
        "Type": "Test",
        "OutputPath": "$.missing"
    })
    
    result = state.execute({"input": 42})
    assert result == {}

def test_all_paths():
    """Should apply InputPath, ResultPath, and OutputPath in order"""
    state = TestState({
        "Type": "Test",
        "InputPath": "$.data",
        "ResultPath": "$.output",
        "OutputPath": "$.output.result"
    })
    
    result = state.execute({
        "data": {"value": 42},
        "other": "ignored"
    })
    
    assert result == "test"

def test_pass_state_paths():
    """Should handle paths in Pass state"""
    state = PassState({
        "Type": "Pass",
        "InputPath": "$.data",
        "Result": {"value": "passed"},
        "ResultPath": "$.output",
        "OutputPath": "$.output"
    })
    
    result = state.execute({
        "data": {"original": 42},
        "other": "ignored"
    })
    
    assert result == {"value": "passed"}

def test_task_state_paths():
    """Should handle paths in Task state with mock handler"""
    def mock_handler(input_data):
        return {"processed": input_data["value"] * 2}
    
    state = TaskState({
        "Type": "Task",
        "Resource": "mock",
        "InputPath": "$.data",
        "ResultPath": "$.output",
        "OutputPath": "$.output"
    })
    state.handler = mock_handler
    
    result = state.execute({
        "data": {"value": 21},
        "other": "ignored"
    })
    
    assert result == {"processed": 42}

def test_invalid_jsonpath():
    """Should handle invalid JSONPath expressions"""
    with pytest.raises(StateError) as exc:
        TestState({
            "Type": "Test",
            "InputPath": "$..[invalid"
        })
    assert "Invalid JSONPath expression" in str(exc.value)