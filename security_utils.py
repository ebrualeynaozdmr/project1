import re

def sanitize_sensitive_data(text: str) -> str:
    """
    Sanitizes candidate personal data (T.C., phone, address) from the given text string.
    This prevents PII leakages in console outputs or logs.
    """
    if not text or not isinstance(text, str):
        return text

    # Helper function to sanitize a single line
    def sanitize_line(line: str) -> str:
        # 1. Mask T.C. Identity Numbers (11 consecutive digits, starting with 1-9)
        line = re.sub(r'\b[1-9]\d{10}\b', '[MASKED_TC]', line)

        # 2. Mask Phone Numbers (various formats, e.g., +90 555 123 4567, 05551234567, etc.)
        # Match +90 or 90 followed by phone pattern, or standalone 10/11 digits
        phone_regex = re.compile(
            r'(?:\+?90\s*|0\s*)?5\d{2}[-.\s]?\d{3}[-.\s]?\d{2}[-.\s]?\d{2}'  # +90 5xx xxx xx xx / 05xx xxx xx xx
            r'|\b\d{10}\b'                                                    # 10 digits (e.g. 5551234567)
        )
        line = phone_regex.sub('[MASKED_PHONE]', line)

        # 3. Mask Address Patterns (Turkish address terms)
        # We search for address-related terms and mask the matched segments
        address_keywords = [
            r'mah(?:alle(?:si)?)?', r'sok(?:ak(?:ı)?)?', r'cad(?:de(?:si)?)?',
            r'bulv(?:ar(?:ı)?)?', r'apartman(?:ı)?|apt\.', r'blok', r'no\s*:\s*\d+',
            r'ilçe(?:si)?', r'mah\.', r'sok\.', r'cad\.', r'adres(?:i)?'
        ]
        
        # Match case-insensitive address indicators
        for kw in address_keywords:
            # Match the keyword and the rest of the text up to 100 characters, a newline, or punctuation boundary
            pattern = re.compile(rf'(?i)({kw}\s+[^.\n,]+(?:[.\n,]+[^.\n,]+){{0,3}})')
            line = pattern.sub('[MASKED_ADDRESS]', line)
            
        return line

    lines = text.splitlines(keepends=True)
    sanitized_lines = [sanitize_line(line) for line in lines]
    return "".join(sanitized_lines)
