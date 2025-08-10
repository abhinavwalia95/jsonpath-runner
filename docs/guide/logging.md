# Activity Logging

JSONPath Runner provides detailed execution history through activity logging.

## Overview

Each workflow execution:
- Gets a unique execution ID
- Creates a dedicated JSON history file
- Records all state transitions
- Logs input/output data
- Shows readable progress in stdout

## History File Structure

Each execution creates a file named `{execution_id}.json` in the history directory:

```json
{
    "executionId": "abc-123",
    "startTime": "2025-08-10T18:16:26.274Z",
    "endTime": "2025-08-10T18:16:27.123Z",
    "status": "SUCCEEDED",
    "activities": [
        {
            "type": "ExecutionStarted",
            "timestamp": "2025-08-10T18:16:26.274Z"
        },
        {
            "type": "StateEntered",
            "timestamp": "2025-08-10T18:16:26.275Z",
            "state": "ValidateInput",
            "stateType": "Task",
            "input": {
                "data": {
                    "id": "123",
                    "value": "test"
                }
            }
        },
        {
            "type": "StateExited",
            "timestamp": "2025-08-10T18:16:26.276Z",
            "state": "ValidateInput",
            "output": {
                "valid": true
            }
        }
    ]
}
```

## Activity Types

1. **ExecutionStarted**
   - Marks start of workflow execution
   - Records execution ID and start time

2. **StateEntered**
   - Records entry into each state
   - Includes state name and type
   - Contains input data

3. **StateExited**
   - Records successful state completion
   - Contains output data
   - Shows state transitions

4. **ExecutionSucceeded**
   - Marks successful workflow completion
   - Contains final output
   - Records end time

5. **ExecutionFailed**
   - Records workflow failure
   - Contains error details
   - Shows failure point

## Console Output

Activities are also logged to stdout in a readable format:

```
Started workflow execution abc-123
→ Entering ValidateInput (Task)
← Completed ValidateInput
→ Entering ProcessData (Task)
← Completed ProcessData
✓ Workflow execution completed successfully
```

## Configuration

Enable history logging in workflow creation:

```python
workflow = Workflow(
    definition=workflow_def,
    history_dir="./history"  # Directory for history files
)
```

## Directory Structure

```
your_project/
├── history/
│   ├── abc-123.json
│   ├── def-456.json
│   └── ghi-789.json
└── run_workflow.py
```

## Activity Details

### Execution Start
```json
{
    "type": "ExecutionStarted",
    "timestamp": "2025-08-10T18:16:26.274Z"
}
```

### State Entry
```json
{
    "type": "StateEntered",
    "timestamp": "2025-08-10T18:16:26.275Z",
    "state": "ValidateInput",
    "stateType": "Task",
    "input": {
        "data": {"id": "123"}
    }
}
```

### State Exit
```json
{
    "type": "StateExited",
    "timestamp": "2025-08-10T18:16:26.276Z",
    "state": "ValidateInput",
    "output": {
        "valid": true
    }
}
```

### Execution Success
```json
{
    "type": "ExecutionSucceeded",
    "timestamp": "2025-08-10T18:16:27.123Z",
    "output": {
        "result": "success"
    }
}
```

### Execution Failure
```json
{
    "type": "ExecutionFailed",
    "timestamp": "2025-08-10T18:16:27.123Z",
    "error": "ValidationError",
    "cause": "Invalid input data"
}
```

## Best Practices

1. **Directory Management**
   - Use separate history directories per environment
   - Implement retention policies for old files
   - Add history directory to .gitignore

2. **Error Analysis**
   - Review state transitions in failures
   - Check input/output at failure point
   - Trace execution path through states

3. **Monitoring**
   - Watch for long-running executions
   - Track error patterns
   - Monitor history directory size

## See Also

- [Error Handling](error-handling.md)
- [Task State](../states/task.md)
- [Choice State](../states/choice.md)