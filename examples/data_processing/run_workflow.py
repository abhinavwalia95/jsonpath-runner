import json
import os
from pathlib import Path
from jsonpath_runner import Workflow

def main():
    # Setup paths
    base_dir = Path(__file__).parent
    workflow_path = base_dir / "workflow.json"
    input_path = base_dir / "input.json"
    history_dir = base_dir / "history"
    
    # Load workflow definition
    with open(workflow_path) as f:
        workflow_def = json.load(f)
    
    # Load input data
    with open(input_path) as f:
        input_data = json.load(f)
    
    # Create workflow instance with history directory
    workflow = Workflow(
        definition=workflow_def,
        history_dir=str(history_dir)
    )
    
    try:
        # Execute workflow
        result = workflow.execute(input_data)
        
    except Exception as e:
        print(f"\nError: {str(e)}")
        exit(1)

if __name__ == "__main__":
    main()