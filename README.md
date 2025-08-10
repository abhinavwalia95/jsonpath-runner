# JSONPath Runner

A Python library for running JSONPath-based workflows compatible with AWS Step Functions syntax. This library allows you to define and execute state machines locally using Python, with support for JSONPath for data manipulation and flow control.

## Features

- Compatible with AWS Step Functions JSONPath syntax
- Supports multiple state types:
  - Task (executes local Python functions)
  - Choice (conditional branching with JSONPath)
  - Wait (time-based pauses)
  - Pass (data transformation)
  - Succeed (successful termination)
  - Fail (error termination)
- Input/Output processing using JSONPath
- JSON Schema validation for workflow definitions
- Execution history tracking

## Installation

```bash
pip install jsonpath-runner
```

## Quick Start

Here's a simple example of using jsonpath-runner:

```python
from jsonpath_runner import Workflow

# Define a state machine
workflow_def = {
    "Comment": "A simple workflow example",
    "StartAt": "ProcessData",
    "States": {
        "ProcessData": {
            "Type": "Task",
            "Resource": "./handlers/process.py",
            "Next": "CheckResult"
        },
        "CheckResult": {
            "Type": "Choice",
            "Choices": [
                {
                    "Variable": "$.status",
                    "StringEquals": "success",
                    "Next": "SucceedState"
                }
            ],
            "Default": "FailState"
        },
        "SucceedState": {
            "Type": "Succeed"
        },
        "FailState": {
            "Type": "Fail",
            "Error": "ProcessingError",
            "Cause": "Data processing failed"
        }
    }
}

# Create and execute the workflow
workflow = Workflow(workflow_def)
result = workflow.execute({"data": "test"})
```

## State Types

### Task State

Task states execute local Python functions. The Python file must define a `handler` function that takes a single argument (the input data) and returns the result:

```python
# handlers/process.py
def handler(event):
    return {
        "status": "success",
        "processed_data": event["data"].upper()
    }
```

### Choice State

Choice states enable conditional workflow branching based on JSONPath expressions:

```python
{
    "Type": "Choice",
    "Choices": [
        {
            "Variable": "$.value",
            "NumericGreaterThan": 100,
            "Next": "HighValueState"
        },
        {
            "Variable": "$.type",
            "StringEquals": "test",
            "Next": "TestState"
        }
    ],
    "Default": "DefaultState"
}
```

### Wait State

Wait states pause workflow execution:

```python
{
    "Type": "Wait",
    "Seconds": 10,
    "Next": "NextState"
}
```

Or wait until a specific timestamp:

```python
{
    "Type": "Wait",
    "Timestamp": "2023-12-31T00:00:00Z",
    "Next": "NextState"
}
```

### Input/Output Processing

Use JSONPath expressions to process state input/output:

```python
{
    "Type": "Task",
    "Resource": "./handler.py",
    "InputPath": "$.data",
    "ResultPath": "$.processed",
    "OutputPath": "$.processed.result",
    "Next": "NextState"
}
```

## Advanced Usage

### Execution History

Track workflow execution history:

```python
workflow = Workflow(
    definition=workflow_def,
    history_path="execution_history.json"
)
```

### Schema Validation

Validate input/output data:

```python
input_schema = {
    "type": "object",
    "required": ["data"],
    "properties": {
        "data": {"type": "string"}
    }
}

workflow = Workflow(
    definition=workflow_def,
    input_schema=input_schema
)
```

## Development

Setup development environment:

```bash
pip install -e ".[dev]"
```

Run tests:

```bash
pytest
```

## License

MIT License - see LICENSE file for details.