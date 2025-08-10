"""
Test resource for Task state
"""

def handler(event):
    """Simple test handler that processes input"""
    return {
        "processed": True,
        "input": event,
        "added_value": 42
    }