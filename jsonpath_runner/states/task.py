import importlib.util
import sys
from pathlib import Path
from typing import Any, Dict, Callable

from .base import BaseState
from ..exceptions import StateError, ResourceError

def load_handler(script_path: Path) -> Callable:
    if not script_path.is_absolute():
        script_path = Path.cwd() / script_path

    if not script_path.exists():
        raise ResourceError(f"Python script not found: {script_path}")
        
    try:
        # Load module
        module_name = f"jsonpath_runner.handlers.{script_path.stem}"
        spec = importlib.util.spec_from_file_location(module_name, script_path)
        if spec is None or spec.loader is None:
            raise ResourceError(f"Failed to load script: {script_path}")
            
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        
        # Get handler function
        if not hasattr(module, "handler"):
            raise ResourceError(
                f"Python script must define a 'handler' function: {script_path}"
            )
            
        return module.handler
        
    except Exception as e:
        raise ResourceError(f"Failed to load Python script: {str(e)}")

class TaskState(BaseState):
    def __init__(self, state_def: Dict[str, Any]):
        super().__init__(state_def)
        
        # Validate Resource field
        resource = state_def.get("Resource")
        if not isinstance(resource, str):
            raise StateError("Resource must be a string path to Python script")
            
        # Load handler
        self.resource_path = Path(resource)
        self.handler = load_handler(self.resource_path)
        
        # Cache timeout setting
        self.timeout_seconds = state_def.get("TimeoutSeconds")
        if self.timeout_seconds is not None and self.timeout_seconds <= 0:
            raise StateError("TimeoutSeconds must be positive")

    def _execute(self, input_data: Dict[str, Any]) -> Any:
        try:
            result = self.handler(input_data)
            if not isinstance(result, dict):
                raise StateError(
                    f"Handler must return a dictionary, got: {type(result)}"
                )
            return result
        except Exception as e:
            if isinstance(e, StateError):
                raise
            raise StateError(f"Task execution failed: {str(e)}") from e