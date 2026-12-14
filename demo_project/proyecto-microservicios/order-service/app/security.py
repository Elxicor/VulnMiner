import jwt

def decode_token(token: str) -> dict:
    return jwt.decode(token, options={"verify_signature": False})

def decode_strict(token: str, key: str) -> dict:
    return jwt.decode(token, key, algorithms=["HS256"], options={"require": ["exp", "sub"]})
