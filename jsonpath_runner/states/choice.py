from typing import Any, Dict, Optional, Tuple, Type, Callable
import operator
from datetime import datetime, timezone

from jsonpath_ng import parse
from .base import BaseState
from ..exceptions import StateError

ComparisonFunc = Callable[[Any, Any], bool]

class ChoiceRule:
    
    OPERATORS: Dict[str, Tuple[ComparisonFunc, Type]] = {
        "StringEquals": (operator.eq, str),
        "StringLessThan": (operator.lt, str),
        "StringGreaterThan": (operator.gt, str),
        "StringLessThanEquals": (operator.le, str),
        "StringGreaterThanEquals": (operator.ge, str),
        "NumericEquals": (operator.eq, float),
        "NumericLessThan": (operator.lt, float),
        "NumericGreaterThan": (operator.gt, float),
        "NumericLessThanEquals": (operator.le, float),
        "NumericGreaterThanEquals": (operator.ge, float),
        "BooleanEquals": (operator.eq, bool),
        "TimestampEquals": (operator.eq, datetime),
        "TimestampLessThan": (operator.lt, datetime),
        "TimestampGreaterThan": (operator.gt, datetime),
        "TimestampLessThanEquals": (operator.le, datetime),
        "TimestampGreaterThanEquals": (operator.ge, datetime)
    }

    def __init__(self, rule_def: Dict[str, Any]):
        if "Variable" not in rule_def:
            raise StateError("Choice rule must include Variable")
        self.variable = parse(rule_def["Variable"])
        
        self.next_state = rule_def.get("Next")
        if not self.next_state:
            raise StateError("Choice rule must include Next state")
        
        # Find comparison operator
        for op_name, (op_func, type_func) in self.OPERATORS.items():
            if op_name in rule_def:
                self.operator = op_func
                self.value_type = type_func
                self.expected_value = rule_def[op_name]
                break
        else:
            raise StateError("Choice rule must include a valid comparison operator")

    def _convert_value(self, value: Any) -> Any:
        try:
            if self.value_type == datetime and isinstance(value, str):
                dt = datetime.fromisoformat(value.rstrip('Z'))
                return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt
            return self.value_type(value)
        except Exception as e:
            raise StateError(f"Failed to convert value {value} to {self.value_type}: {e}")

    def evaluate(self, data: Dict[str, Any]) -> bool:
        try:
            matches = self.variable.find(data)
            if not matches:
                return False
                
            actual_value = self._convert_value(matches[0].value)
            expected_value = self._convert_value(self.expected_value)
            return self.operator(actual_value, expected_value)
            
        except Exception as e:
            if isinstance(e, StateError):
                raise
            raise StateError(f"Error evaluating choice rule: {str(e)}") from e

class ChoiceState(BaseState):
    def __init__(self, state_def: Dict[str, Any]):
        super().__init__(state_def)
        self._validate_choice_def()
        
        self.choices = [ChoiceRule(rule) for rule in state_def["Choices"]]
        self.default_next = state_def.get("Default")
        self.next_state_name = None

    def _validate_choice_def(self):
        if not isinstance(self.state_def.get("Choices", []), list):
            raise StateError("Choices must be an array")
        if not self.state_def.get("Choices"):
            raise StateError("Choices array cannot be empty")

    def _execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        for choice in self.choices:
            if choice.evaluate(input_data):
                self.next_state_name = choice.next_state
                return input_data
                
        if self.default_next:
            self.next_state_name = self.default_next
            return input_data
            
        raise StateError("No matching choice rule found and no Default state specified")