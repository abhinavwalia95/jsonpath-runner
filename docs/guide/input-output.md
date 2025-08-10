# Input/Output Processing

JSONPath Runner uses JSONPath expressions to process data flowing through your workflow states.

## Path Fields

Each state can have three path fields:
- InputPath: Selects which part of input to use
- ResultPath: Where to store state's result
- OutputPath: Selects which part of result to pass on

```json
{
    "Type": "Task",
    "InputPath": "$.user.data",
    "ResultPath": "$.processed",
    "OutputPath": "$.processed.result"
}
```

## Processing Flow

1. **Input Processing**
   ```mermaid
   graph LR
       A[State Input] --> B[Apply InputPath]
       B --> C[State Processing]
   ```

2. **Result Processing**
   ```mermaid
   graph LR
       A[State Result] --> B[Apply ResultPath]
       B --> C[Apply OutputPath]
       C --> D[Final Output]
   ```

## InputPath

Selects which part of the input to pass to the state:

```json
// Input
{
    "user": {
        "data": {
            "id": "123",
            "name": "test"
        }
    },
    "metadata": {
        "timestamp": "2025-08-10"
    }
}

// State
{
    "Type": "Task",
    "InputPath": "$.user.data",
    "Resource": "./process.py"
}

// Handler receives
{
    "id": "123",
    "name": "test"
}
```

## ResultPath

Controls where state's output is stored:

```json
// State input
{
    "data": {
        "id": "123"
    },
    "metadata": {
        "timestamp": "2025-08-10"
    }
}

// Handler returns
{
    "processed": true,
    "value": 42
}

// State
{
    "Type": "Task",
    "Resource": "./process.py",
    "ResultPath": "$.result"
}

// Combined output
{
    "data": {
        "id": "123"
    },
    "metadata": {
        "timestamp": "2025-08-10"
    },
    "result": {
        "processed": true,
        "value": 42
    }
}
```

## OutputPath

Selects final output to pass to next state:

```json
// Combined data
{
    "data": {
        "id": "123"
    },
    "result": {
        "processed": true,
        "value": 42
    }
}

// State
{
    "Type": "Task",
    "OutputPath": "$.result.value"
}

// Output to next state
42
```

## Special Values

- `null` or omitted path: Use entire input
- `$`: Root of the JSON structure
- `$.`: Current node in structure
- `*`: Any array index or object key
- `[0]`: Array indexing
- `['key']`: Object key access

## Common Patterns

1. **Pass Through Original**
```json
{
    "ResultPath": null,
    "OutputPath": "$"
}
```

2. **Replace with Result**
```json
{
    "ResultPath": "$"
}
```

3. **Add to Original**
```json
{
    "ResultPath": "$.result"
}
```

4. **Extract Specific Data**
```json
{
    "OutputPath": "$.result.value"
}
```

## Error Handling

Path processing can fail if:
- Invalid JSONPath syntax
- Path doesn't exist in data
- Type mismatch in comparison
- Multiple matches for single value

Example error:
```python
try:
    matches = jsonpath.find(data)
    if not matches:
        raise StateError(f"Path not found: {path}")
except Exception as e:
    raise StateError(f"Path processing failed: {str(e)}")
```

## Activity Logging

Path processing is included in logs:
```json
{
    "type": "StateEntered",
    "state": "ProcessData",
    "input": {
        "data": {"id": "123"},
        "result": {"value": 42}
    }
}
```

## See Also

- [JSONPath Syntax](paths.md)
- [Task State](../states/task.md)
- [Choice State](../states/choice.md)