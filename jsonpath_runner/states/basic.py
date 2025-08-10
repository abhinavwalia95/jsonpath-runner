from typing import Any, Dict
from datetime import datetime, timezone
import time

from jsonpath_ng import parse
from .base import BaseState
from ..exceptions import StateError

def parse_timestamp(timestamp_str: str) -> datetime:
    dt = datetime.fromisoformat(timestamp_str.rstrip('Z'))
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt

class WaitState(BaseState):
    def __init__(self, state_def: Dict[str, Any]):
        super().__init__(state_def)
        self._validate_wait_def()
        
        self.seconds = state_def.get("Seconds")
        self.timestamp = state_def.get("Timestamp")
        self.timestamp_path = (
            parse(state_def["TimestampPath"]) 
            if "TimestampPath" in state_def 
            else None
        )

    def _validate_wait_def(self):
        wait_options = sum(
            1 for x in ["Seconds", "Timestamp", "TimestampPath"]
            if self.state_def.get(x) is not None
        )
        if wait_options != 1:
            raise StateError(
                "Wait state must include exactly one of: "
                "Seconds, Timestamp, or TimestampPath"
            )

    def _get_wait_time(self, input_data: Dict[str, Any]) -> float:
        try:
            if self.seconds is not None:
                return max(0, float(self.seconds))
                
            if self.timestamp is not None:
                target_time = parse_timestamp(self.timestamp)
            else:
                matches = self.timestamp_path.find(input_data)
                if not matches:
                    raise StateError(
                        f"TimestampPath not found in input: {self.timestamp_path}"
                    )
                target_time = parse_timestamp(matches[0].value)
                
            wait_seconds = (target_time - datetime.now(timezone.utc)).total_seconds()
            return max(0, wait_seconds)
            
        except Exception as e:
            if isinstance(e, StateError):
                raise
            raise StateError(f"Failed to calculate wait time: {str(e)}") from e

    def _execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        time.sleep(self._get_wait_time(input_data))
        return input_data

class SucceedState(BaseState):
    def __init__(self, state_def: Dict[str, Any]):
        super().__init__(state_def)
        self.next_state_name = None

    def _execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        return input_data

class FailState(BaseState):
    def __init__(self, state_def: Dict[str, Any]):
        super().__init__(state_def)
        self.next_state_name = None
        self.error = state_def.get("Error", "FailStateError")
        self.cause = state_def.get("Cause", "Execution failed")

    def _execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        raise StateError(f"{self.error}: {self.cause}")

class PassState(BaseState):
    def __init__(self, state_def: Dict[str, Any]):
        super().__init__(state_def)
        self.result = state_def.get("Result")

    def _execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        return self.result if self.result is not None else input_data