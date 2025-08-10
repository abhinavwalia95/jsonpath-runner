# Quick Start Guide

This guide will help you create and run your first workflow using JSONPath Runner.

## Create a Simple Workflow

Create a file named `workflow.json`:

```json
{
    "Comment": "Simple data processing workflow",
    "StartAt": "ValidateInput",
    "States": {
        "ValidateInput": {
            "Type": "Task",
            "Resource": "./handlers/validate.py",
            "ResultPath": "$.validation",
            "Next": "CheckValidation"
        },
        "CheckValidation": {
            "Type": "Choice",
            "Choices": [
                {
                    "Variable": "$.validation.valid",
                    "BooleanEquals": true,
                    "Next": "ProcessData"
                }
            ],
            "Default": "ValidationFailed"
        },
        "ProcessData": {
            "Type": "Task",
            "Resource": "./handlers/process.py",
            "End": true
        },
        "ValidationFailed": {
            "Type": "Fail",
            "Error": "ValidationError",
            "Cause": "Input validation failed"
        }
    }
}
```

## Create Task Handlers

Create `handlers/validate.py`:

```python
def handler(event):
    # Validate input data
    if "data" not in event:
        return {"valid": False}
    return {"valid": True}
```

Create `handlers/process.py`:

```python
def handler(event):
    # Process the data
    return {
        "result": "Processed: " + str(event["data"])
    }
```

## Run the Workflow

Create `run_workflow.py`:

```python
import json
from pathlib import Path
from jsonpath_runner import Workflow

# Load workflow definition
with open("workflow.json") as f:
    workflow_def = json.load(f)

# Create workflow instance
workflow = Workflow(
    definition=workflow_def,
    history_dir="./history"  # Optional: Store execution history
)

# Input data
input_data = {
    "data": {
        "id": "test-123",
        "value": "hello world"
    }
}

# Execute workflow
result = workflow.execute(input_data)
print("Result:", json.dumps(result, indent=2))
```

## Execute and Monitor

Run the workflow:

```bash
python run_workflow.py
```

You'll see the execution progress in stdout:
```
Started workflow execution abc-123
→ Entering ValidateInput (Task)
← Completed ValidateInput
→ Entering ProcessData (Task)
← Completed ProcessData
✓ Workflow execution completed successfully
```

The execution history will be stored in JSON format under the `history` directory.

## Next Steps

- Learn about [State Types](../states/task.md)
- Understand [Input/Output Processing](../guide/input-output.md)
- Explore [Path Expressions](../guide/paths.md)