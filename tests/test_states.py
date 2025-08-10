"""
Tests for basic state implementations
"""
import pytest
from datetime import datetime, timedelta
import time

from ..states.basic import WaitState, SucceedState, FailState, PassState
from ..exceptions import StateError

def test_pass_state_basic():
    """Should pass input to output"""
    state = PassState({"Type": "Pass"})
    result = state.execute({"test": "data"})
    assert result == {"test": "data"}

def test_pass_state_with_result():
    """Should return specified result"""
    state = PassState({
        "Type": "Pass",
        "Result": {"value": 42}
    })
    result = state.execute({})
    assert result == {"value": 42}

def test_succeed_state():
    """Should end execution successfully"""
    state = SucceedState({"Type": "Succeed"})
    result = state.execute({"test": "data"})
    assert result == {"test": "data"}
    assert state.is_terminal()

def test_fail_state():
    """Should end execution with error"""
    state = FailState({
        "Type": "Fail",
        "Error": "CustomError",
        "Cause": "Test failure"
    })
    with pytest.raises(StateError) as exc:
        state.execute({})
    assert "CustomError" in str(exc.value)
    assert "Test failure" in str(exc.value)
    assert state.is_terminal()

def test_wait_state_seconds():
    """Should wait specified seconds"""
    state = WaitState({
        "Type": "Wait",
        "Seconds": 0.1
    })
    start_time = time.time()
    result = state.execute({"test": "data"})
    elapsed = time.time() - start_time
    assert elapsed >= 0.1
    assert result == {"test": "data"}

def test_wait_state_timestamp():
    """Should wait until timestamp"""
    future_time = datetime.utcnow() + timedelta(seconds=0.1)
    state = WaitState({
        "Type": "Wait",
        "Timestamp": future_time.isoformat() + "Z"
    })
    start_time = time.time()
    result = state.execute({"test": "data"})
    elapsed = time.time() - start_time
    assert elapsed >= 0.1
    assert result == {"test": "data"}

def test_wait_state_timestamp_path():
    """Should wait until timestamp from input"""
    future_time = datetime.utcnow() + timedelta(seconds=0.1)
    state = WaitState({
        "Type": "Wait",
        "TimestampPath": "$.wait_until"
    })
    input_data = {
        "wait_until": future_time.isoformat() + "Z",
        "test": "data"
    }
    start_time = time.time()
    result = state.execute(input_data)
    elapsed = time.time() - start_time
    assert elapsed >= 0.1
    assert result == input_data

def test_wait_state_invalid():
    """Should validate wait state definition"""
    with pytest.raises(StateError):
        WaitState({
            "Type": "Wait"
            # Missing required wait specification
        })