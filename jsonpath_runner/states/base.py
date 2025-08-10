from typing import Any, Dict, Optional
from abc import ABC, abstractmethod
import copy

from jsonpath_ng import parse
from ..exceptions import StateError

class BaseState(ABC):
    def __init__(self, state_def: Dict[str, Any]):
        self.state_def = state_def
        self._validate_state_def()
        
        # Common state properties
        self.input_path = self._compile_jsonpath(state_def.get("InputPath", "$"))
        self.output_path = self._compile_jsonpath(state_def.get("OutputPath", "$"))
        self.result_path = state_def.get("ResultPath")
        self.next_state_name = state_def.get("Next")

    def _validate_state_def(self):
        if not isinstance(self.state_def, dict):
            raise StateError("State definition must be a dictionary")
        if "Type" not in self.state_def:
            raise StateError("State definition must include Type")

    def _compile_jsonpath(self, path: Optional[str]) -> Optional[Any]:
        if path is None:
            return None
        try:
            return parse(path)
        except Exception as e:
            raise StateError(f"Invalid JSONPath expression: {path}") from e

    def _apply_input_path(self, data: Dict[str, Any]) -> Dict[str, Any]:
        if self.input_path is None:
            return data
        try:
            matches = self.input_path.find(data)
            return matches[0].value if matches else {}
        except Exception as e:
            raise StateError(f"Error applying InputPath: {str(e)}") from e

    def _apply_result_path(self, input_data: Dict[str, Any], result: Any) -> Dict[str, Any]:
        if self.result_path is None or result is None:
            return input_data
            
        try:
            if self.result_path == "$":
                return result
                
            output = copy.deepcopy(input_data)
            current = output
            
            path_parts = self.result_path.lstrip('$.').split('.')
            for i, part in enumerate(path_parts[:-1]):
                if part not in current:
                    current[part] = {}
                current = current[part]
                
            current[path_parts[-1]] = result
            return output
            
        except Exception as e:
            raise StateError(f"Error applying ResultPath: {str(e)}") from e

    def _apply_output_path(self, data: Dict[str, Any]) -> Dict[str, Any]:
        if self.output_path is None:
            return data
        try:
            matches = self.output_path.find(data)
            return matches[0].value if matches else {}
        except Exception as e:
            raise StateError(f"Error applying OutputPath: {str(e)}") from e

    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        processed_input = self._apply_input_path(input_data)
        result = self._execute(processed_input)
        processed_result = self._apply_result_path(input_data, result)
        return self._apply_output_path(processed_result)

    @abstractmethod
    def _execute(self, input_data: Dict[str, Any]) -> Any:
        pass

    def next_state(self) -> Optional[str]:
        return self.next_state_name

    def is_terminal(self) -> bool:
        return self.next_state_name is None

class StateFactory:
    def __init__(self):
        self._state_types = {}

    def register_state(self, state_type: str, state_class: type):
        self._state_types[state_type] = state_class

    def create_state(self, state_type: str, state_def: Dict[str, Any]) -> BaseState:
        if state_type not in self._state_types:
            raise StateError(f"Unknown state type: {state_type}")
        return self._state_types[state_type](state_def)