# Custom base62 encoding/decoding
BASE62_ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"

def encode_id(num: int) -> str:
    """Encode an integer to a base62 string."""
    if num == 0:
        return BASE62_ALPHABET[0]
    result = []
    base = len(BASE62_ALPHABET)
    while num > 0:
        num, rem = divmod(num, base)
        result.append(BASE62_ALPHABET[rem])
    return ''.join(reversed(result))

def decode_code(code: str) -> int:
    """Decode a base62 string to an integer."""
    base = len(BASE62_ALPHABET)
    result = 0
    for char in code:
        result = result * base + BASE62_ALPHABET.index(char)
    return result