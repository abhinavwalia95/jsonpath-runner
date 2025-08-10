"""
Tests for Choice state implementation
"""
import pytest
from datetime import datetime, timezone

from jsonpath_runner.states.choice import ChoiceState
from jsonpath_runner.exceptions import StateError

def test_string_comparison():
    """Should evaluate string comparisons"""
    state = ChoiceState({
        "Type": "Choice",
        "Choices": [
            {
                "Variable": "$.type",
                "StringEquals": "test",
                "Next": "TestState"
            },
            {
                "Variable": "$.type",
                "StringGreaterThan": "sample",
                "Next": "GreaterState"
            },
            {
                "Variable": "$.type",
                "StringLessThan": "zebra",
                "Next": "LessState"
            }
        ],
        "Default": "DefaultState"
    })
    
    # Test equals
    result = state.execute({"type": "test"})
    assert state.next_state() == "TestState"
    
    # Test greater than
    result = state.execute({"type": "test"})
    assert state.next_state() == "GreaterState"
    
    # Test less than
    result = state.execute({"type": "apple"})
    assert state.next_state() == "LessState"
    
    # Test default
    result = state.execute({"type": "zebra"})
    assert state.next_state() == "DefaultState"

def test_numeric_comparison():
    """Should evaluate numeric comparisons"""
    state = ChoiceState({
        "Type": "Choice",
        "Choices": [
            {
                "Variable": "$.value",
                "NumericEquals": 42,
                "Next": "EqualsState"
            },
            {
                "Variable": "$.value",
                "NumericGreaterThan": 100,
                "Next": "GreaterState"
            },
            {
                "Variable": "$.value",
                "NumericLessThanEquals": 0,
                "Next": "LessEqualsState"
            }
        ]
    })
    
    # Test equals
    result = state.execute({"value": 42})
    assert state.next_state() == "EqualsState"
    
    # Test greater than
    result = state.execute({"value": 150})
    assert state.next_state() == "GreaterState"
    
    # Test less than or equals
    result = state.execute({"value": 0})
    assert state.next_state() == "LessEqualsState"

def test_boolean_comparison():
    """Should evaluate boolean conditions"""
    state = ChoiceState({
        "Type": "Choice",
        "Choices": [
            {
                "Variable": "$.flag",
                "BooleanEquals": True,
                "Next": "TrueState"
            }
        ],
        "Default": "FalseState"
    })
    
    # Test true
    result = state.execute({"flag": True})
    assert state.next_state() == "TrueState"
    
    # Test false
    result = state.execute({"flag": False})
    assert state.next_state() == "FalseState"

def test_timestamp_comparison():
    """Should evaluate timestamp comparisons"""
    now = datetime.now(timezone.utc)
    past = now.replace(hour=now.hour - 1).isoformat()
    future = now.replace(hour=now.hour + 1).isoformat()
    
    state = ChoiceState({
        "Type": "Choice",
        "Choices": [
            {
                "Variable": "$.timestamp",
                "TimestampGreaterThan": past,
                "Next": "FutureState"
            }
        ],
        "Default": "PastState"
    })
    
    # Test future timestamp
    result = state.execute({"timestamp": future})
    assert state.next_state() == "FutureState"
    
    # Test past timestamp
    result = state.execute({"timestamp": past})
    assert state.next_state() == "PastState"

def test_missing_variable():
    """Should handle missing JSONPath variable"""
    state = ChoiceState({
        "Type": "Choice",
        "Choices": [
            {
                "Variable": "$.missing",
                "StringEquals": "test",
                "Next": "TestState"
            }
        ],
        "Default": "DefaultState"
    })
    
    result = state.execute({"other": "value"})
    assert state.next_state() == "DefaultState"

def test_invalid_choice_rule():
    """Should validate choice rules"""
    with pytest.raises(StateError):
        ChoiceState({
            "Type": "Choice",
            "Choices": [
                {
                    "Variable": "$.value",
                    "Next": "TestState"
                    # Missing comparison operator
                }
            ]
        })

def test_type_conversion():
    """Should handle type conversion in comparisons"""
    state = ChoiceState({
        "Type": "Choice",
        "Choices": [
            {
                "Variable": "$.number",
                "NumericEquals": "42",  # String that should be converted
                "Next": "TestState"
            }
        ]
    })
    
    result = state.execute({"number": 42})  # Integer
    assert state.next_state() == "TestState"