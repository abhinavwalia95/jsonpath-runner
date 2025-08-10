import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Dict, Any, Optional

from .workflow import Workflow

def setup_logging(level: str = "INFO") -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(message)s'
    )

def load_json_file(path: Path) -> Dict[str, Any]:
    try:
        with open(path) as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading JSON file {path}: {str(e)}", file=sys.stderr)
        sys.exit(1)

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Execute JSONPath-based workflows"
    )
    parser.add_argument(
        "workflow",
        type=Path,
        help="Path to workflow definition JSON file"
    )
    parser.add_argument(
        "input",
        type=Path,
        help="Path to input data JSON file"
    )
    parser.add_argument(
        "--history",
        type=Path,
        help="Path to save execution history (optional)"
    )
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Set logging level"
    )
    
    args = parser.parse_args()
    setup_logging(args.log_level)
    
    # Load workflow definition and input data
    workflow_def = load_json_file(args.workflow)
    input_data = load_json_file(args.input)
    
    try:
        # Create and execute workflow
        workflow = Workflow(
            definition=workflow_def,
            history_path=str(args.history) if args.history else None
        )
        
        result = workflow.execute(input_data)
        
        # Output result as JSON
        print(json.dumps(result, indent=2))
        sys.exit(0)
        
    except Exception as e:
        print(f"Error executing workflow: {str(e)}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()