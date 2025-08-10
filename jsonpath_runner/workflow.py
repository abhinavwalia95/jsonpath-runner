import logging
import os
from typing import Any, Dict, Optional, TypeVar
from uuid import uuid4

from .states import state_factory
from .exceptions import WorkflowError, ValidationError
from .history import ActivityHistory
from .validation import SchemaValidator

T = TypeVar('T', bound=Dict[str, Any])

# Configure root logger for readable output
logging.basicConfig(
    level=os.environ.get('LOG_LEVEL', 'INFO'),
    format='%(message)s'
)

class Workflow:
    def __init__(
        self,
        definition: Dict[str, Any],
        history_dir: Optional[str] = None,
        input_schema: Optional[Dict[str, Any]] = None,
        output_schema: Optional[Dict[str, Any]] = None
    ):
        self.definition = definition
        self.history = ActivityHistory(history_dir)
        self.validator = SchemaValidator()
        self.input_schema = None
        self.output_schema = None
        self._validate_definition()
    
    def _validate_definition(self) -> None:
        try:
            self.validator.validate_workflow(self.definition)
        except ValidationError as e:
            raise WorkflowError(f"Invalid workflow definition: {str(e)}")
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        # Initialize execution
        execution_id = str(uuid4())
        self.history.start_execution(execution_id)
        current_state = self.definition["StartAt"]
        current_data = input_data
        
        try:
            while True:
                # Get state definition
                if current_state not in self.definition["States"]:
                    raise WorkflowError(
                        f"State '{current_state}' not found in workflow definition"
                    )
                state_def = self.definition["States"][current_state]
                state_type = state_def.get("Type")
                
                # Execute state
                self.history.log_state_entry(
                    execution_id, current_state, state_type, current_data
                )
                
                state = state_factory.create_state(state_type, state_def)
                result = state.execute(current_data)
                self.history.log_state_exit(execution_id, current_state, result)
                
                # Handle state completion
                if state.is_terminal():
                    self.history.complete_execution(execution_id, result)
                    return result
                
                # Move to next state
                current_state = state.next_state()
                current_data = result
                
        except Exception as e:
            self.history.fail_execution(execution_id, str(e))
            raise