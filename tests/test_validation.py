"""
Tests for schema validation functionality
"""
import pytest
from pathlib import Path
import json

from ..validation import SchemaValidator
from ..exceptions import ValidationError
from ..workflow import Workflow

@pytest.fixture
def valid_workflow_def():
    return {
        "Comment": "Test workflow",
        "StartAt": "FirstState",
        "States": {
            "FirstState": {
                "Type": "Pass",
                "Next": "FinalState"
            },
            "FinalState": {
                "Type": "Succeed"
            }
        }
    }

@pytest.fixture
def validator():
    return SchemaValidator()

def test_validate_workflow_valid(validator, valid_workflow_def):
    """Should validate correct workflow definition"""
    validator.validate_workflow(valid_workflow_def)

def test_validate_workflow_invalid_missing_required(validator):
    """Should raise error for missing required fields"""
    invalid_def = {
        "States": {}
    }
    with pytest.raises(ValidationError) as exc:
        validator.validate_workflow(invalid_def)
    assert "StartAt" in str(exc.value)

def test_validate_workflow_invalid_state_type(validator):
    """Should raise error for invalid state type"""
    invalid_def = {
        "StartAt": "FirstState",
        "States": {
            "FirstState": {
                "Type": "InvalidType",
                "Next": "FinalState"
            },
            "FinalState": {
                "Type": "Succeed"
            }
        }
    }
    with pytest.raises(ValidationError) as exc:
        validator.validate_workflow(invalid_def)
    assert "Type" in str(exc.value)

def test_workflow_with_input_schema_valid():
    """Should validate workflow input against schema"""
    input_schema = {
        "type": "object",
        "required": ["name"],
        "properties": {
            "name": {"type": "string"},
            "age": {"type": "number"}
        }
    }
    
    workflow = Workflow(
        definition={
            "StartAt": "Pass",
            "States": {
                "Pass": {
                    "Type": "Pass",
                    "End": True
                }
            }
        },
        input_schema=input_schema
    )
    
    # Valid input
    workflow.execute({"name": "Test", "age": 25})
    
    # Invalid input
    with pytest.raises(ValidationError):
        workflow.execute({"age": "invalid"})

def test_workflow_with_output_schema():
    """Should validate workflow output against schema"""
    output_schema = {
        "type": "object",
        "required": ["result"],
        "properties": {
            "result": {"type": "number"}
        }
    }
    
    workflow = Workflow(
        definition={
            "StartAt": "Pass",
            "States": {
                "Pass": {
                    "Type": "Pass",
                    "Result": {"result": 42},
                    "End": True
                }
            }
        },
        output_schema=output_schema
    )
    
    # Should validate successfully
    result = workflow.execute({})
    assert result["result"] == 42

def test_workflow_with_invalid_output():
    """Should raise error for invalid workflow output"""
    output_schema = {
        "type": "object",
        "required": ["result"],
        "properties": {
            "result": {"type": "number"}
        }
    }
    
    workflow = Workflow(
        definition={
            "StartAt": "Pass",
            "States": {
                "Pass": {
                    "Type": "Pass",
                    "Result": {"result": "not a number"},
                    "End": True
                }
            }
        },
        output_schema=output_schema
    )
    
    with pytest.raises(ValidationError) as exc:
        workflow.execute({})
    assert "result" in str(exc.value)

def test_schema_not_found(validator):
    """Should handle missing schema file"""
    with pytest.raises(ValidationError) as exc:
        validator._load_schema("nonexistent")
    assert "not found" in str(exc.value)