"""
Tests for Task state implementation
"""
import pytest
from pathlib import Path

from ..states.task import TaskState
from ..exceptions import StateError, ResourceError

@pytest.fixture
def test_handler_path():
    return str(Path(__file__).parent / "test_resources" / "test_handler.py")

def test_task_state_execution(test_handler_path):
    """Should execute Python handler successfully"""
    state = TaskState({
        "Type": "Task",
        "Resource": test_handler_path
    })
    
    input_data = {"test": "data"}
    result = state.execute(input_data)
    
    assert result["processed"] is True
    assert result["input"] == input_data
    assert result["added_value"] == 42

def test_task_state_nonexistent_resource():
    """Should handle nonexistent resource path"""
    state = TaskState({
        "Type": "Task",
        "Resource": "nonexistent.py"
    })
    
    with pytest.raises(ResourceError) as exc:
        state.execute({})
    assert "not found" in str(exc.value)

def test_task_state_invalid_python():
    """Should handle invalid Python code"""
    invalid_path = Path(__file__).parent / "test_resources" / "invalid.py"
    invalid_path.write_text("this is not valid python code")
    
    state = TaskState({
        "Type": "Task",
        "Resource": str(invalid_path)
    })
    
    with pytest.raises(ResourceError) as exc:
        state.execute({})
    assert "Failed to load" in str(exc.value)
    
    invalid_path.unlink()  # Cleanup

def test_task_state_missing_handler():
    """Should handle missing handler function"""
    no_handler_path = Path(__file__).parent / "test_resources" / "no_handler.py"
    no_handler_path.write_text("# No handler function defined")
    
    state = TaskState({
        "Type": "Task",
        "Resource": str(no_handler_path)
    })
    
    with pytest.raises(ResourceError) as exc:
        state.execute({})
    assert "handler" in str(exc.value)
    
    no_handler_path.unlink()  # Cleanup

def test_task_state_handler_error():
    """Should handle handler execution errors"""
    error_path = Path(__file__).parent / "test_resources" / "error_handler.py"
    error_path.write_text("""
def handler(event):
    raise ValueError("Test error")
""")
    
    state = TaskState({
        "Type": "Task",
        "Resource": str(error_path)
    })
    
    with pytest.raises(StateError) as exc:
        state.execute({})
    assert "Test error" in str(exc.value)
    
    error_path.unlink()  # Cleanup