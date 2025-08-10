"""
Tests for workflow execution functionality
"""
import pytest
from datetime import datetime, timezone
import time
from pathlib import Path

from jsonpath_runner.workflow import Workflow
from jsonpath_runner.exceptions import WorkflowError, ValidationError

@pytest.fixture
def mock_handler_path(tmp_path):
    """Create a mock handler file"""
    handler_code = """
def handler(event):
    return {
        "processed": True,
        "value": event.get("value", 0) * 2
    }
"""
    handler_path = tmp_path / "mock_handler.py"
    handler_path.write_text(handler_code)
    return str(handler_path)

@pytest.fixture
def complete_workflow_def(mock_handler_path):
    """Create a workflow using all state types"""
    return {
        "Comment": "Test all state types",
        "StartAt": "ProcessInput",
        "States": {
            "ProcessInput": {
                "Type": "Task",
                "Resource": mock_handler_path,
                "InputPath": "$.data",
                "ResultPath": "$.processed",
                "Next": "CheckResult"
            },
            "CheckResult": {
                "Type": "Choice",
                "Choices": [
                    {
                        "Variable": "$.processed.processed",
                        "BooleanEquals": True,
                        "Next": "WaitState"
                    }
                ],
                "Default": "FailState"
            },
            "WaitState": {
                "Type": "Wait",
                "Seconds": 1,
                "Next": "PassState"
            },
            "PassState": {
                "Type": "Pass",
                "Result": {
                    "status": "completed",
                    "timestamp": "2023-01-01T00:00:00Z"
                },
                "ResultPath": "$.status",
                "Next": "SucceedState"
            },
            "SucceedState": {
                "Type": "Succeed"
            },
            "FailState": {
                "Type": "Fail",
                "Error": "ProcessingError",
                "Cause": "Processing failed"
            }
        }
    }

def test_complete_workflow(complete_workflow_def):
    """Should execute workflow with all state types"""
    workflow = Workflow(complete_workflow_def)
    
    input_data = {
        "data": {
            "value": 21
        }
    }
    
    start_time = time.time()
    result = workflow.execute(input_data)
    elapsed = time.time() - start_time
    
    # Verify execution time (Wait state)
    assert elapsed >= 1
    
    # Verify final state
    assert result["data"]["value"] == 21
    assert result["processed"]["processed"] is True
    assert result["processed"]["value"] == 42
    assert result["status"]["status"] == "completed"

def test_workflow_validation_error(complete_workflow_def):
    """Should validate workflow definition"""
    invalid_def = complete_workflow_def.copy()
    invalid_def["States"]["InvalidState"] = {
        "Type": "Unknown"
    }
    
    with pytest.raises(WorkflowError) as exc:
        Workflow(invalid_def)
    assert "Invalid workflow definition" in str(exc.value)

def test_workflow_execution_error(complete_workflow_def, mock_handler_path):
    """Should handle execution errors"""
    # Create handler that raises error
    error_code = """
def handler(event):
    raise ValueError("Test error")
"""
    Path(mock_handler_path).write_text(error_code)
    
    workflow = Workflow(complete_workflow_def)
    
    with pytest.raises(WorkflowError) as exc:
        workflow.execute({"data": {"value": 42}})
    assert "Test error" in str(exc.value)

def test_workflow_choice_default(complete_workflow_def):
    """Should use default choice path"""
    workflow = Workflow(complete_workflow_def)
    
    # Set processed=False to trigger default path
    input_data = {
        "data": {
            "value": 21
        },
        "processed": {
            "processed": False
        }
    }
    
    with pytest.raises(WorkflowError) as exc:
        workflow.execute(input_data)
    assert "ProcessingError" in str(exc.value)

def test_workflow_history(complete_workflow_def, tmp_path):
    """Should record execution history"""
    history_path = str(tmp_path / "history.json")
    workflow = Workflow(
        complete_workflow_def,
        history_path=history_path
    )
    
    input_data = {
        "data": {
            "value": 21
        }
    }
    
    workflow.execute(input_data)
    
    # Verify history file exists
    history_file = Path(history_path)
    assert history_file.exists()
    
    # Cleanup
    history_file.unlink()