import os
import hmac
import hashlib
import ipaddress
from typing import Tuple

#議可依機器性能再調高（例如 210_000 ~ 400_000）
DEFAULT_PBKDF2_ITERS = 210_000
_SALT_LEN = 32   # 對應 VARBINARY(32)
_HASH_LEN = 32   # SHA-256 digest = 32 bytes

def new_password_hash(plain: str, iters: int = DEFAULT_PBKDF2_ITERS) -> Tuple[bytes, bytes, int]:
    """產生 (hash, salt, iters)。"""
    if not isinstance(plain, str) or not plain:
        raise ValueError("password required")
    salt = os.urandom(_SALT_LEN)
    digest = hashlib.pbkdf2_hmac("sha256", plain.encode("utf-8"), salt, iters, dklen=_HASH_LEN)
    return digest, salt, iters

def verify_password(plain: str, hash_bytes: bytes, salt: bytes, iters: int) -> bool:
    """驗證密碼（constant-time compare）。"""
    if not (hash_bytes and salt and iters and isinstance(plain, str)):
        return False
    calc = hashlib.pbkdf2_hmac("sha256", plain.encode("utf-8"), salt, iters, dklen=len(hash_bytes))
    return hmac.compare_digest(calc, hash_bytes)

def pack_ip(ip_str: str | None) -> bytes | None:
    """IPv4/IPv6 字串 -> packed bytes (VARBINARY(16))"""
    if not ip_str:
        return None
    return ipaddress.ip_address(ip_str).packed

def unpack_ip(ip_bytes: bytes | None) -> str | None:
    """packed bytes -> IPv4/IPv6 字串"""
    if not ip_bytes:
        return None
    return str(ipaddress.ip_address(ip_bytes))
