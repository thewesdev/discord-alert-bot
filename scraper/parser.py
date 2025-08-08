import re

def get_int_in_string(text : str | None):
    if text is None:
        return 0

    match = re.search(r'(\d+)', text)
    if match:
        return int(match.group(1))

def get_float_in_string(text : str | None):
    if text is None:
        return 0.0
    
    match = re.search(r'(\d{1,3}(?:\.\d{3})*,\d{2})', text)
    if match:
        value = match.group(1)
        return float(value.replace('.', '').replace(',', '.'))