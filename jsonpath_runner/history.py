import json
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

class ActivityHistory:
    def __init__(self, history_dir: Optional[str] = None):
        # Configure stdout logger for pretty format
        self.stdout_logger = logging.getLogger(f"{__name__}.stdout")
        stdout_handler = logging.StreamHandler()
        stdout_handler.setFormatter(logging.Formatter('%(message)s'))
        self.stdout_logger.addHandler(stdout_handler)
        self.stdout_logger.setLevel(logging.INFO)
        self.stdout_logger.propagate = False

        # Store history directory
        self.history_dir = history_dir
        self.current_file_logger = None
        self.current_execution_id = None

    def _get_timestamp(self) -> str:
        return datetime.utcnow().isoformat()

    def _setup_file_logger(self, execution_id: str):
        if not self.history_dir:
            return

        # Create history directory if it doesn't exist
        history_path = Path(self.history_dir)
        history_path.mkdir(parents=True, exist_ok=True)

        # Create new file for this execution
        file_path = history_path / f"{execution_id}.json"
        
        # Setup new file logger
        file_handler = logging.FileHandler(file_path)
        file_handler.setFormatter(logging.Formatter('%(message)s'))
        self.current_file_logger = logging.getLogger(f"{__name__}.file.{execution_id}")
        self.current_file_logger.addHandler(file_handler)
        self.current_file_logger.setLevel(logging.INFO)
        self.current_file_logger.propagate = False
        
        self.current_execution_id = execution_id

    def _write_to_file(self, content: Dict[str, Any]):
        if self.current_file_logger:
            json_str = json.dumps(content, indent=2)
            self.current_file_logger.info(json_str)

    def _log_activity(self, activity: Dict[str, Any], is_last: bool = False):
        # Add activity to file
        if self.current_file_logger:
            self.execution_data["activities"].append(activity)
            if is_last:
                self.execution_data["endTime"] = self._get_timestamp()
                self._write_to_file(self.execution_data)
        
        # Write pretty format to stdout
        activity_type = activity["type"]
        if activity_type == "ExecutionStarted":
            self.stdout_logger.info(f"Started workflow execution {self.current_execution_id}")
        elif activity_type == "StateEntered":
            self.stdout_logger.info(f"→ Entering {activity['state']} ({activity['stateType']})")
        elif activity_type == "StateExited":
            self.stdout_logger.info(f"← Completed {activity['state']}")
        elif activity_type == "ExecutionSucceeded":
            self.stdout_logger.info(f"✓ Workflow execution completed successfully")
        elif activity_type == "ExecutionFailed":
            self.stdout_logger.info(f"✗ Workflow execution failed: {activity['error']}")

    def start_execution(self, execution_id: str):
        # Setup new file logger for this execution
        self._setup_file_logger(execution_id)
        
        # Initialize execution data
        self.execution_data = {
            "executionId": execution_id,
            "startTime": self._get_timestamp(),
            "activities": []
        }
        
        activity = {
            "type": "ExecutionStarted",
            "timestamp": self.execution_data["startTime"]
        }
        self._log_activity(activity)

    def log_state_entry(self, execution_id: str, state_name: str, state_type: str, input_data: Dict[str, Any]):
        activity = {
            "type": "StateEntered",
            "timestamp": self._get_timestamp(),
            "state": state_name,
            "stateType": state_type,
            "input": input_data
        }
        self._log_activity(activity)

    def log_state_exit(self, execution_id: str, state_name: str, output_data: Dict[str, Any]):
        activity = {
            "type": "StateExited",
            "timestamp": self._get_timestamp(),
            "state": state_name,
            "output": output_data
        }
        self._log_activity(activity)

    def complete_execution(self, execution_id: str, output: Dict[str, Any]):
        activity = {
            "type": "ExecutionSucceeded",
            "timestamp": self._get_timestamp(),
            "output": output
        }
        self.execution_data["status"] = "SUCCEEDED"
        self._log_activity(activity, is_last=True)

    def fail_execution(self, execution_id: str, error: str):
        activity = {
            "type": "ExecutionFailed",
            "timestamp": self._get_timestamp(),
            "error": error
        }
        self.execution_data["status"] = "FAILED"
        self._log_activity(activity, is_last=True)