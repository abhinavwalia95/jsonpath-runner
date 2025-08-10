"""
Tests for logging configuration and output
"""
import json
import logging
import os
from unittest.mock import patch, MagicMock

import pytest

from jsonpath_runner.workflow import Workflow
from jsonpath_runner.history import ActivityHistory

@pytest.fixture
def basic_workflow_def():
    return {
        "StartAt": "Pass",
        "States": {
            "Pass": {
                "Type": "Pass",
                "End": True
            }
        }
    }

def test_log_level_from_env():
    """Should use LOG_LEVEL from environment"""
    with patch.dict(os.environ, {'LOG_LEVEL': 'DEBUG'}):
        workflow = Workflow({"StartAt": "Pass", "States": {"Pass": {"Type": "Pass", "End": True}}})
        assert logging.getLogger('jsonpath_runner.workflow').getEffectiveLevel() == logging.DEBUG

def test_default_log_level():
    """Should use INFO as default log level"""
    if 'LOG_LEVEL' in os.environ:
        del os.environ['LOG_LEVEL']
    
    workflow = Workflow({"StartAt": "Pass", "States": {"Pass": {"Type": "Pass", "End": True}}})
    assert logging.getLogger('jsonpath_runner.workflow').getEffectiveLevel() == logging.INFO

def test_activity_logging(caplog):
    """Should log activity events to stdout"""
    caplog.set_level(logging.INFO)
    
    history = ActivityHistory()
    history.start_execution("test-id")
    
    # Verify log entry
    assert len(caplog.records) == 1
    record = caplog.records[0]
    event = json.loads(record.message)
    assert event["type"] == "ExecutionStarted"
    assert event["executionId"] == "test-id"
    assert "timestamp" in event

def test_workflow_execution_logging(caplog, basic_workflow_def):
    """Should log complete workflow execution"""
    caplog.set_level(logging.INFO)
    
    workflow = Workflow(basic_workflow_def)
    workflow.execute({"test": "data"})
    
    # Verify execution logs
    records = [json.loads(r.message) for r in caplog.records]
    events = [r["type"] for r in records]
    
    assert "ExecutionStarted" in events
    assert "StateEntered" in events
    assert "StateExited" in events
    assert "ExecutionSucceeded" in events

def test_error_logging(caplog):
    """Should log execution errors"""
    caplog.set_level(logging.ERROR)
    
    # Create workflow that will fail
    workflow_def = {
        "StartAt": "Fail",
        "States": {
            "Fail": {
                "Type": "Fail",
                "Error": "TestError",
                "Cause": "Test failure"
            }
        }
    }
    
    workflow = Workflow(workflow_def)
    
    with pytest.raises(Exception):
        workflow.execute({})
    
    assert "Workflow execution failed" in caplog.text
    assert "TestError" in caplog.text

def test_debug_logging(caplog):
    """Should log debug information when enabled"""
    caplog.set_level(logging.DEBUG)
    
    workflow = Workflow({
        "StartAt": "Wait",
        "States": {
            "Wait": {
                "Type": "Wait",
                "Seconds": 0,
                "End": True
            }
        }
    })
    
    workflow.execute({})
    
    assert any("Executing state: Wait" in r.message for r in caplog.records)

def test_log_formatting():
    """Should format log messages as JSON"""
    history = ActivityHistory()
    
    with patch('logging.Logger.info') as mock_info:
        history.start_execution("test-id")
        
        # Verify JSON formatting
        mock_info.assert_called_once()
        log_msg = mock_info.call_args[0][0]
        
        # Should be valid JSON
        event = json.loads(log_msg)
        assert isinstance(event, dict)
        assert "type" in event
        assert "timestamp" in event
        assert "executionId" in event