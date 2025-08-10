def handler(event):
    # Extract fields
    data_id = event['id']
    value = event['value']
    
    # Perform some example processing
    if isinstance(value, (int, float)):
        # Double numeric values
        processed_value = value * 2
    elif isinstance(value, str):
        # Uppercase string values
        processed_value = value.upper()
    else:
        processed_value = value
    
    return {
        'id': data_id,
        'original_value': value,
        'processed_value': processed_value,
        'processing_complete': True
    }