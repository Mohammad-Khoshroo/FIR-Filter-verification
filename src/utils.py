def to_signed_16(val: int) -> int:
    val &= 0xFFFF
    return val - 0x10000 if (val & 0x8000) else val

def to_unsigned_16(val: int) -> int:
    return val & 0xFFFF

