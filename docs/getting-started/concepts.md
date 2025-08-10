# Basic Concepts

## State Machine

A state machine in JSONPath Runner is a JSON document that defines:
- A set of states that perform specific tasks
- Transitions between states
- Input/output processing using JSONPath expressions
- Error handling and retry logic

Example state machine:
```json
{
    "StartAt": "FirstState",
    "States": {
        "FirstState": {
            "Type": "Task",
            "Resource": "./handler.py",
            "Next": "SecondState"
        },
        "SecondState": {
            "Type": "Pass",
            "End": true
        }
    }
}
```

## States

States are the building blocks of your workflow. Each state has:
- A unique name
- A type that defines its behavior
- Optional input/output processing
- Transition rules to the next state

### State Types

1. **Task State**
   - Executes Python functions
   - Processes input and output data
   - Handles errors and retries

2. **Choice State**
   - Makes decisions based on input data
   - Uses JSONPath expressions for conditions
   - Branches to different states

3. **Wait State**
   - Pauses execution for a specified time
   - Supports fixed delays or timestamps
   - Can use dynamic wait times from input

4. **Pass State**
   - Passes input to output
   - Can inject static values
   - Useful for transforming data

5. **Succeed State**
   - Ends execution successfully
   - Returns final output

6. **Fail State**
   - Ends execution with error
   - Provides error details

## Path Processing

JSONPath expressions are used to:
- Extract data from input (`InputPath`)
- Insert results into output (`ResultPath`)
- Select final output data (`OutputPath`)

Example path usage:
```json
{
    "Type": "Task",
    "InputPath": "$.user.data",
    "ResultPath": "$.processed",
    "OutputPath": "$.processed.result"
}
```

## Activity History

Each workflow execution:
- Gets a unique execution ID
- Records state transitions
- Logs input/output data
- Stores execution history in JSON format

Example history entry:
```json
{
    "executionId": "abc-123",
    "startTime": "2025-08-10T18:14:54.071Z",
    "status": "SUCCEEDED",
    "activities": [
        {
            "type": "StateEntered",
            "timestamp": "2025-08-10T18:14:54.072Z",
            "state": "ProcessData",
            "stateType": "Task"
        }
    ]
}
```

## Next Steps

- Learn about [Task State](../states/task.md) implementation
- Understand [Path Processing](../guide/paths.md) in detail
- See [Examples](../examples/data-processing.md) of complete workflows