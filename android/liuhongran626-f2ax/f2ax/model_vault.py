"""Small OS credential store. Never put an API key in argv, a settings file or a browser response."""

import ctypes as C
import sys

# Keep the existing credential namespace so a rename never requires a new API key.
SERVICE = "Figma Android Mapper"


class VaultError(ValueError):
    """A credential store error without secret values."""


def _mac(action, account, value):
    """SecItem operations with a unique, endpoint-bound account per credential."""
    sec = C.CDLL("/System/Library/Frameworks/Security.framework/Security")
    cf = C.CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
    ptr, size = C.c_void_p, C.c_long

    def bind(lib, name, result, *args):
        fn = getattr(lib, name)
        fn.argtypes, fn.restype = list(args), result
        return fn

    def const(lib, name):
        return ptr.in_dll(lib, name).value

    release = bind(cf, "CFRelease", None, ptr)
    # A fresh or headless user may have no default keychain. Avoid a blocking creation dialog.
    if action == "write":
        default = ptr()
        if bind(sec, "SecKeychainCopyDefault", C.c_int32, C.POINTER(ptr))(C.byref(default)):
            raise VaultError("当前用户没有默认钥匙串，请登录 macOS 用户账户或改用环境变量。")
        if default.value:
            release(default)
    string = bind(cf, "CFStringCreateWithCString", ptr, ptr, C.c_char_p, C.c_uint32)
    data = bind(cf, "CFDataCreate", ptr, ptr, C.c_char_p, size)
    dictionary = bind(cf, "CFDictionaryCreateMutable", ptr, ptr, size, ptr, ptr)
    put = bind(cf, "CFDictionarySetValue", None, ptr, ptr, ptr)
    query = dictionary(None, 0, C.byref(C.c_char.in_dll(cf, "kCFTypeDictionaryKeyCallBacks")),
                       C.byref(C.c_char.in_dll(cf, "kCFTypeDictionaryValueCallBacks")))
    result = ptr()
    try:
        put(query, const(sec, "kSecClass"), const(sec, "kSecClassGenericPassword"))
        for name, field in (("kSecAttrService", SERVICE), ("kSecAttrAccount", account)):
            text = string(None, field.encode("utf-8"), 0x08000100)
            put(query, const(sec, name), text)
            release(text)
        if action == "write":
            raw = value.encode("ascii")
            blob = data(None, raw, len(raw))
            put(query, const(sec, "kSecValueData"), blob)
            release(blob)
            code = bind(sec, "SecItemAdd", C.c_int32, ptr, ptr)(query, None)
        elif action == "delete":
            code = bind(sec, "SecItemDelete", C.c_int32, ptr)(query)
            if code == -25300:  # errSecItemNotFound
                return
        else:
            put(query, const(sec, "kSecReturnData"), const(cf, "kCFBooleanTrue"))
            code = bind(sec, "SecItemCopyMatching", C.c_int32, ptr, C.POINTER(ptr))(query, C.byref(result))
        if code:
            raise VaultError(f"无法访问系统钥匙串（{code}），请检查权限或重新填写密钥。")
        if action == "read":
            length = bind(cf, "CFDataGetLength", size, ptr)(result)
            address = bind(cf, "CFDataGetBytePtr", ptr, ptr)(result)
            return C.string_at(address, length).decode("ascii")
    finally:
        if result.value:
            release(result)
        release(query)


def secret(action, account, value=None):
    if action not in ("write", "read", "delete"):
        raise ValueError("Unknown credential action")
    if sys.platform == "darwin":
        return _mac(action, account, value)
    try:
        # Only native backends. Never fall back to keyrings that store passwords in a text file.
        if sys.platform == "win32":
            from keyring.backends.Windows import WinVaultKeyring as Backend
        elif sys.platform.startswith("linux"):
            from keyring.backends.SecretService import Keyring as Backend
        else:
            raise ImportError
        store = Backend()
        if action == "write":
            store.set_password(SERVICE, account, value)
        elif action == "delete":
            if store.get_password(SERVICE, account) is not None:
                store.delete_password(SERVICE, account)
        else:
            return store.get_password(SERVICE, account)
    except Exception:
        raise VaultError("系统凭据库不可用。请安装 keyring 并启用系统凭据库，或选择环境变量。") from None
