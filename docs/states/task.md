# Task State

The Task State executes Python functions locally, processes their input/output, and handles errors.

## Structure

```json
{
    "Type": "Task",
    "Resource": "./handlers/process.py",
    "InputPath": "$.data",
    "ResultPath": "$.processed",
    "OutputPath": "$.processed.result",
    "TimeoutSeconds": 30,
    "Next": "NextState"
}
```

## Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| Type | String | Yes | Must be "Task" |
| Resource | String | Yes | Path to Python file containing handler function |
| InputPath | String | No | JSONPath to select input data (default: "$") |
| ResultPath | String | No | JSONPath where to store result (default: "$") |
| OutputPath | String | No | JSONPath to select output data (default: "$") |
| TimeoutSeconds | Integer | No | Maximum execution time in seconds |
| Next | String | No | Name of next state (required unless End: true) |
| End | Boolean | No | If true, this is a terminal state |

## Handler Function

Your Python file must define a `handler` function:

```python
def handler(event):
    """
    Process input data and return result
    
    Args:
        event: Input data after InputPath processing
        
    Returns:
        Dict containing result data
    """
    result = process_data(event)
    return {
        "processed": True,
        "result": result
    }
```

Requirements:
- Function must be named `handler`
- Must accept a single parameter (input data)
- Must return a dictionary
- Must handle its own exceptions

## Input Processing

1. Input data is received
2. InputPath is applied to select data
3. Selected data is passed to handler
4. Handler processes data
5. Result is stored at ResultPath
6. OutputPath selects final output

Example:
```python
# Input data
{
    "data": {
        "id": "123",
        "value": 42
    },
    "metadata": {
        "timestamp": "2025-08-10"
    }
}

# Task state
{
    "Type": "Task",
    "Resource": "./process.py",
    "InputPath": "$.data",
    "ResultPath": "$.processed",
    "OutputPath": "$.processed.result"
}

# Handler receives
{
    "id": "123",
    "value": 42
}

# Handler returns
{
    "processed": True,
    "result": 84
}

# Final output after paths
{
    "processed": {
        "result": 84
    }
}
```

## Error Handling

Task states can fail if:
- Handler file not found
- Handler function missing
- Function raises exception
- Timeout exceeded
- Return value not a dictionary

Example error handling:
```python
def handler(event):
    try:
        result = process_data(event)
        return {"success": True, "data": result}
    except ValueError as e:
        raise StateError(f"Invalid input: {str(e)}")
    except Exception as e:
        raise StateError(f"Processing failed: {str(e)}")
```

## Activity Logging

Task state execution is logged:
```json
{
    "type": "StateEntered",
    "state": "ProcessData",
    "stateType": "Task",
    "input": {"id": "123", "value": 42}
}
```

## Examples

1. Simple Processing:
```json
{
    "ProcessData": {
        "Type": "Task",
        "Resource": "./process.py",
        "End": true
    }
}
```

2. With Path Processing:
```json
{
    "ValidateInput": {
        "Type": "Task",
        "Resource": "./validate.py",
        "InputPath": "$.data",
        "ResultPath": "$.validation",
        "Next": "CheckResult"
    }
}
```

3. With Timeout:
```json
{
    "LongRunningTask": {
        "Type": "Task",
        "Resource": "./process.py",
        "TimeoutSeconds": 60,
        "Next": "Cleanup"
    }
}
```

## See Also

- [Input/Output Processing](../guide/input-output.md)
- [Error Handling](../guide/error-handling.md)
- [Path Expressions](../guide/paths.md)