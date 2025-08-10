# JSONPath Runner

A Python library for running JSONPath-based workflows compatible with AWS Step Functions.

## Overview

JSONPath Runner allows you to:
- Execute state machine workflows locally
- Use JSONPath for data manipulation
- Run Python functions as Task states
- Handle conditional branching with Choice states
- Process input/output with path expressions
- Track execution history in JSON format

## Quick Links

### Getting Started
- [Installation](getting-started/installation.md) - Install and verify the package
- [Quick Start Guide](getting-started/quickstart.md) - Create your first workflow
- [Basic Concepts](getting-started/concepts.md) - Learn core concepts

### State Types
- [Task State](states/task.md) - Execute Python functions
- [Choice State](states/choice.md) - Implement conditional logic
- [Wait State](states/wait.md) - Add delays and timeouts
- [Pass State](states/pass.md) - Transform and pass data
- [Succeed State](states/succeed.md) - End successfully
- [Fail State](states/fail.md) - Handle failures

### Developer Guide
- [Input/Output Processing](guide/input-output.md) - Handle data flow
- [Error Handling](guide/error-handling.md) - Manage errors
- [Activity Logging](guide/logging.md) - Track execution
- [Path Expressions](guide/paths.md) - Use JSONPath

### Examples
- [Data Processing](examples/data-processing.md) - Process and validate data
- [Input Validation](examples/input-validation.md) - Validate inputs
- [Conditional Logic](examples/conditional-logic.md) - Branch workflows

## Features

### Local Execution
Run AWS Step Functions compatible workflows locally:
```python
workflow = Workflow(
    definition=workflow_def,
    history_dir="./history"
)
result = workflow.execute(input_data)
```

### JSONPath Support
Use JSONPath expressions for data handling:
```json
{
    "Type": "Task",
    "InputPath": "$.user.data",
    "ResultPath": "$.processed",
    "OutputPath": "$.processed.result"
}
```

### Python Task States
Execute Python functions as workflow tasks:
```python
def handler(event):
    result = process_data(event)
    return {"processed": True, "result": result}
```

### Activity History
Track execution with detailed JSON logs:
```json
{
    "executionId": "abc-123",
    "startTime": "2025-08-10T18:16:50.845Z",
    "status": "SUCCEEDED",
    "activities": [
        {
            "type": "StateEntered",
            "state": "ProcessData",
            "input": {"id": "123"}
        }
    ]
}
```

### Clean Output
Monitor execution with readable stdout:
```
Started workflow execution abc-123
→ Entering ValidateInput (Task)
← Completed ValidateInput
✓ Workflow execution completed successfully
```

## Installation

```bash
pip install jsonpath-runner
```

## Basic Usage

1. Define workflow:
```json
{
    "StartAt": "ProcessData",
    "States": {
        "ProcessData": {
            "Type": "Task",
            "Resource": "./process.py",
            "End": true
        }
    }
}
```

2. Create handler:
```python
def handler(event):
    return {
        "processed": True,
        "result": process_data(event)
    }
```

3. Run workflow:
```python
from jsonpath_runner import Workflow

workflow = Workflow(definition=workflow_def)
result = workflow.execute({"data": {"id": "123"}})
```

## Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.