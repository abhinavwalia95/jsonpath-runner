import json
from importlib import resources
from typing import Any, Dict

from jsonschema import validate, ValidationError as JsonSchemaValidationError
from .exceptions import ValidationError

class SchemaValidator:
    def __init__(self):
        self._schema_cache = {}
    
    def _load_schema(self, schema_name: str) -> Dict[str, Any]:
        if schema_name not in self._schema_cache:
            try:
                # Use importlib.resources to load schema file
                schema_text = resources.read_text('jsonpath_runner.schemas', f'{schema_name}.json')
                self._schema_cache[schema_name] = json.loads(schema_text)
            except Exception as e:
                raise ValidationError(f"Failed to load schema {schema_name}: {str(e)}")
                
        return self._schema_cache[schema_name]
    
    def validate_workflow(self, definition: Dict[str, Any]):
        try:
            schema = self._load_schema("workflow")
            validate(instance=definition, schema=schema)
        except JsonSchemaValidationError as e:
            path = " -> ".join(str(p) for p in e.path)
            message = f"Validation failed at {path}: {e.message}"
            raise ValidationError(message) from e
    
    def validate_input_schema(self, schema: Dict[str, Any], data: Dict[str, Any]):
        try:
            validate(instance=data, schema=schema)
        except JsonSchemaValidationError as e:
            path = " -> ".join(str(p) for p in e.path)
            message = f"Data validation failed at {path}: {e.message}"
            raise ValidationError(message) from e