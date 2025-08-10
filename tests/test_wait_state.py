"""
Tests for Wait state implementation
"""
import pytest
from datetime import datetime, timezone, timedelta
import time

from jsonpath_runner.states.basic import WaitState
from jsonpath_runner.exceptions import StateError

def test_wait_seconds():
    """Should wait specified number of seconds"""
    state = WaitState({
        "Type": "Wait",
        "Seconds": 0.1
    })
    
    start_time = time.time()
    result = state.execute({"test": "data"})
    elapsed = time.time() - start_time
    
    assert elapsed >= 0.1
    assert result == {"test": "data"}  # Should preserve input

def test_wait_timestamp():
    """Should wait until specified timestamp"""
    future = datetime.now(timezone.utc) + timedelta(seconds=0.1)
    
    state = WaitState({
        "Type": "Wait",
        "Timestamp": future.isoformat()
    })
    
    start_time = time.time()
    result = state.execute({"test": "data"})
    elapsed = time.time() - start_time
    
    assert elapsed >= 0.1
    assert result == {"test": "data"}

def test_wait_timestamp_path():
    """Should wait until timestamp from input"""
    future = datetime.now(timezone.utc) + timedelta(seconds=0.1)
    
    state = WaitState({
        "Type": "Wait",
        "TimestampPath": "$.wait_until"
    })
    
    input_data = {
        "test": "data",
        "wait_until": future.isoformat()
    }
    
    start_time = time.time()
    result = state.execute(input_data)
    elapsed = time.time() - start_time
    
    assert elapsed >= 0.1
    assert result == input_data

def test_wait_past_timestamp():
    """Should not wait for past timestamps"""
    past = datetime.now(timezone.utc) - timedelta(seconds=60)
    
    state = WaitState({
        "Type": "Wait",
        "Timestamp": past.isoformat()
    })
    
    start_time = time.time()
    result = state.execute({"test": "data"})
    elapsed = time.time() - start_time
    
    assert elapsed < 0.1  # Should return immediately
    assert result == {"test": "data"}

def test_wait_missing_timestamp_path():
    """Should handle missing TimestampPath"""
    state = WaitState({
        "Type": "Wait",
        "TimestampPath": "$.missing"
    })
    
    with pytest.raises(StateError) as exc:
        state.execute({"test": "data"})
    assert "TimestampPath not found" in str(exc.value)

def test_wait_invalid_timestamp():
    """Should handle invalid timestamp format"""
    state = WaitState({
        "Type": "Wait",
        "Timestamp": "invalid-timestamp"
    })
    
    with pytest.raises(StateError) as exc:
        state.execute({"test": "data"})
    assert "fromisoformat" in str(exc.value)

def test_wait_validation():
    """Should validate wait state definition"""
    # Missing wait specification
    with pytest.raises(StateError) as exc:
        WaitState({
            "Type": "Wait"
        })
    assert "must include exactly one of" in str(exc.value)
    
    # Multiple wait specifications
    with pytest.raises(StateError) as exc:
        WaitState({
            "Type": "Wait",
            "Seconds": 1,
            "Timestamp": "2023-01-01T00:00:00Z"
        })
    assert "must include exactly one of" in str(exc.value)

def test_wait_negative_seconds():
    """Should handle negative seconds"""
    state = WaitState({
        "Type": "Wait",
        "Seconds": -1
    })
    
    start_time = time.time()
    result = state.execute({"test": "data"})
    elapsed = time.time() - start_time
    
    assert elapsed < 0.1  # Should return immediately
    assert result == {"test": "data"}