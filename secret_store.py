# -*- coding: utf-8 -*-
"""Protects the API key at rest. Windows: DPAPI (bound to the Windows user account, via ctypes, no extra packages); if encryption fails nothing is stored.
Other systems: stored as-is (plain) - the caller is told via is_protected(). Values look like 'dpapi1:<base64>'."""
import base64, sys

PREFIX = 'dpapi1:'

class SecretStoreError(Exception):
    """Encryption was possible on this system but failed - the secret must NOT be stored."""

def available(): return sys.platform == 'win32'

def _dpapi(data, encrypt):
    import ctypes
    from ctypes import wintypes
    class BLOB(ctypes.Structure): _fields_ = [('cbData', wintypes.DWORD), ('pbData', ctypes.POINTER(ctypes.c_char))]
    crypt32, kernel32 = ctypes.windll.crypt32, ctypes.windll.kernel32
    fn = crypt32.CryptProtectData if encrypt else crypt32.CryptUnprotectData
    fn.argtypes = [ctypes.POINTER(BLOB), ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(BLOB)]
    fn.restype = wintypes.BOOL
    kernel32.LocalFree.argtypes = [ctypes.c_void_p]
    buf = ctypes.create_string_buffer(data, len(data))
    src = BLOB(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char))); out = BLOB()
    if not fn(ctypes.byref(src), None, None, None, None, 0, ctypes.byref(out)): raise OSError('DPAPI call failed')
    try: return ctypes.string_at(out.pbData, out.cbData)
    finally: kernel32.LocalFree(ctypes.cast(out.pbData, ctypes.c_void_p))

def protect(text, _impl=None):
    """Return the string to store. Fail closed: where DPAPI exists but fails, raise instead of storing plain text.
    (On systems without DPAPI the key can only be stored as-is; the caller/README say so.)"""
    if not text: return ''
    impl = _impl or (_dpapi if available() else None)
    if impl is None: return text
    try: return PREFIX + base64.b64encode(impl(text.encode('utf-8'), True)).decode('ascii')
    except Exception as e: raise SecretStoreError(f'encryption failed: {e}') from e

def unprotect(stored, _impl=None):
    """Return the real secret; '' if it cannot be decrypted (e.g. file copied to another PC/user)."""
    if not stored: return ''
    if not stored.startswith(PREFIX): return stored
    impl = _impl or (_dpapi if available() else None)
    if impl is None: return ''
    try: return impl(base64.b64decode(stored[len(PREFIX):]), False).decode('utf-8')
    except Exception: return ''

def is_protected(stored): return bool(stored) and stored.startswith(PREFIX)
