# Installation

## Requirements
- Python 3.7 or later
- pip package manager

## Install from PyPI
```bash
pip install jsonpath-runner
```

## Install from Source
```bash
git clone https://github.com/yourusername/jsonpath-runner.git
cd jsonpath-runner
pip install -e .
```

## Verify Installation
```python
from jsonpath_runner import Workflow

# Create a simple workflow
workflow = Workflow({
    "StartAt": "Pass",
    "States": {
        "Pass": {
            "Type": "Pass",
            "End": True
        }
    }
})

# Execute workflow
result = workflow.execute({"test": "data"})
print("Installation successful!")