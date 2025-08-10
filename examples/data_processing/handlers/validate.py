def handler(event):
    # Check if data field exists
    if 'data' not in event:
        return {
            'valid': False,
            'error': 'Missing data field'
        }
    
    data = event['data']
    
    # Check if data is a dictionary
    if not isinstance(data, dict):
        return {
            'valid': False,
            'error': 'Data must be an object'
        }
    
    # Check required fields
    required_fields = ['id', 'value']
    missing_fields = [f for f in required_fields if f not in data]
    
    if missing_fields:
        return {
            'valid': False,
            'error': f'Missing required fields: {", ".join(missing_fields)}'
        }
    
    # All checks passed
    return {
        'valid': True
    }