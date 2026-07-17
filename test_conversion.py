def test_conversion(val):
    try:
        res = int(float(val))
        return f"SUCCESS: Added {res}"
    except Exception as e:
        return f"FAILED (Caught): {type(e).__name__} - skipped adding"

test_cases = [
    ("Normal Decimal String", '45.0'),
    ("Empty String", ''),
    ("Null / None", None),
    ("NaN String", 'NaN'),
    ("Non-numeric String", 'N/A')
]

for desc, val in test_cases:
    print(f"[{desc} -> {repr(val)}]: {test_conversion(val)}")
