# Choice State

The Choice State adds conditional branching to your workflow based on JSONPath expressions.

## Structure

```json
{
    "Type": "Choice",
    "Choices": [
        {
            "Variable": "$.value",
            "NumericEquals": 42,
            "Next": "ProcessValue"
        },
        {
            "Variable": "$.type",
            "StringEquals": "test",
            "Next": "RunTest"
        }
    ],
    "Default": "HandleError"
}
```

## Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| Type | String | Yes | Must be "Choice" |
| Choices | Array | Yes | List of choice rules |
| Default | String | No | State to transition to if no choice matches |

## Choice Rules

Each choice rule contains:
- A Variable field with JSONPath expression
- A comparison operator and value
- Next state to transition to if rule matches

### Comparison Operators

#### String Comparisons
- StringEquals
- StringLessThan
- StringGreaterThan
- StringLessThanEquals
- StringGreaterThanEquals

```json
{
    "Variable": "$.user.status",
    "StringEquals": "active",
    "Next": "ProcessUser"
}
```

#### Numeric Comparisons
- NumericEquals
- NumericLessThan
- NumericGreaterThan
- NumericLessThanEquals
- NumericGreaterThanEquals

```json
{
    "Variable": "$.item.quantity",
    "NumericGreaterThan": 100,
    "Next": "BulkProcess"
}
```

#### Boolean Comparisons
- BooleanEquals

```json
{
    "Variable": "$.data.valid",
    "BooleanEquals": true,
    "Next": "ProcessData"
}
```

#### Timestamp Comparisons
- TimestampEquals
- TimestampLessThan
- TimestampGreaterThan
- TimestampLessThanEquals
- TimestampGreaterThanEquals

```json
{
    "Variable": "$.event.timestamp",
    "TimestampGreaterThan": "2025-01-01T00:00:00Z",
    "Next": "ProcessNewFormat"
}
```

## Variable Resolution

The Variable field uses JSONPath to extract values:
- Must be a valid JSONPath expression
- Must resolve to a single value
- Type conversion is handled automatically
- Missing paths evaluate to null

Example:
```json
{
    "input": {
        "user": {
            "data": {
                "type": "premium",
                "active": true
            }
        }
    }
}

{
    "Variable": "$.user.data.type",
    "StringEquals": "premium",
    "Next": "PremiumFlow"
}
```

## Multiple Choices

Rules are evaluated in order:
- First matching rule wins
- Default state used if no match
- Error if no match and no default

Example:
```json
{
    "Type": "Choice",
    "Choices": [
        {
            "Variable": "$.value",
            "NumericLessThan": 0,
            "Next": "HandleNegative"
        },
        {
            "Variable": "$.value",
            "NumericEquals": 0,
            "Next": "HandleZero"
        },
        {
            "Variable": "$.value",
            "NumericGreaterThan": 0,
            "Next": "HandlePositive"
        }
    ],
    "Default": "HandleInvalid"
}
```

## Activity Logging

Choice state execution is logged:
```json
{
    "type": "StateEntered",
    "state": "ValidateType",
    "stateType": "Choice",
    "input": {"value": 42}
}
```

## Examples

1. Simple Boolean Choice:
```json
{
    "CheckValid": {
        "Type": "Choice",
        "Choices": [
            {
                "Variable": "$.validation.valid",
                "BooleanEquals": true,
                "Next": "ProcessData"
            }
        ],
        "Default": "HandleError"
    }
}
```

2. Multiple Conditions:
```json
{
    "CheckStatus": {
        "Type": "Choice",
        "Choices": [
            {
                "Variable": "$.user.status",
                "StringEquals": "active",
                "Next": "ProcessActive"
            },
            {
                "Variable": "$.user.status",
                "StringEquals": "pending",
                "Next": "HandlePending"
            },
            {
                "Variable": "$.user.status",
                "StringEquals": "disabled",
                "Next": "HandleDisabled"
            }
        ],
        "Default": "HandleUnknown"
    }
}
```

3. Numeric Ranges:
```json
{
    "CheckValue": {
        "Type": "Choice",
        "Choices": [
            {
                "Variable": "$.data.value",
                "NumericLessThan": 0,
                "Next": "HandleNegative"
            },
            {
                "Variable": "$.data.value",
                "NumericGreaterThan": 100,
                "Next": "HandleLarge"
            }
        ],
        "Default": "HandleNormal"
    }
}
```

## See Also

- [Path Expressions](../guide/paths.md)
- [Task State](task.md)
- [Error Handling](../guide/error-handling.md)