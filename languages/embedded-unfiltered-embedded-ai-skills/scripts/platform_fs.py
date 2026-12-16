"""Native no-replace moves and nonblocking installer locks."""
from contextlib import ExitStack, contextmanager
import ctypes
import errno
import os
import stat
import sys

from library import kind, require


@contextmanager
def posix_directory(path):
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(path.anchor, flags)
    try:
        for part in path.parts[1:]:
            child = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


def posix_move(source_parent, source_name, destination_parent, destination_name):
    libc = ctypes.CDLL(None, use_errno=True)
    if sys.platform == "darwin":
        rename = getattr(libc, "renameatx_np", None)
        flags = 4  # RENAME_EXCL
    else:
        rename = getattr(libc, "renameat2", None)
        flags = 1  # RENAME_NOREPLACE
    require(rename is not None, "Filesystem requires native directory-relative, no-replace rename support")
    rename.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
    result = rename(source_parent, os.fsencode(source_name),
                    destination_parent, os.fsencode(destination_name), flags)
    if result:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error), destination_name)


def windows_open_relative(parent, name, access):
    from ctypes import wintypes as w

    class UnicodeString(ctypes.Structure):
        _fields_ = [("length", w.USHORT), ("maximum", w.USHORT), ("buffer", w.LPWSTR)]

    class ObjectAttributes(ctypes.Structure):
        _fields_ = [("length", w.ULONG), ("root", w.HANDLE), ("name", ctypes.POINTER(UnicodeString)),
                    ("attributes", w.ULONG), ("security", w.LPVOID), ("quality", w.LPVOID)]

    name_buffer = ctypes.create_unicode_buffer(name)
    byte_count = len(name.encode("utf-16-le"))
    text = UnicodeString(byte_count, byte_count + 2, ctypes.cast(name_buffer, w.LPWSTR))
    # OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE
    obj = ObjectAttributes(ctypes.sizeof(ObjectAttributes), parent, ctypes.pointer(text), 0x1040)
    ntdll = ctypes.WinDLL("ntdll")
    ntdll.NtCreateFile.argtypes = (ctypes.POINTER(w.HANDLE), w.DWORD, ctypes.POINTER(ObjectAttributes),
                                  w.LPVOID, w.LPVOID, w.ULONG, w.ULONG, w.ULONG, w.ULONG, w.LPVOID, w.ULONG)
    handle = w.HANDLE()
    status_block = (ctypes.c_size_t * 2)()
    # FILE_OPEN, FILE_OPEN_REPARSE_POINT | FILE_SYNCHRONOUS_IO_NONALERT.
    status = ntdll.NtCreateFile(ctypes.byref(handle), access | 0x100000, ctypes.byref(obj),
                                status_block, None, 0, 3, 1, 0x200020, None, 0)
    if status != 0:
        raise ctypes.WinError(windows_error(ntdll, status))
    return handle.value


def windows_error(ntdll, status):
    ntdll.RtlNtStatusToDosError.argtypes = (ctypes.c_long,)
    return ntdll.RtlNtStatusToDosError(status)


@contextmanager
def windows_move_handle(path, *, parent=None, directory=False, delete=False):
    from ctypes import wintypes as w

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateFileW.argtypes = (w.LPCWSTR, w.DWORD, w.DWORD, w.LPVOID,
                                  w.DWORD, w.DWORD, w.HANDLE)
    kernel.CreateFileW.restype = w.HANDLE
    kernel.CloseHandle.argtypes = (w.HANDLE,)
    kernel.GetFileInformationByHandleEx.argtypes = (w.HANDLE, ctypes.c_int, w.LPVOID, w.DWORD)
    # LIST_DIRECTORY makes the directory open participate in sharing checks.
    access = 0x80 | (1 if directory else 0) | (0x10000 if delete else 0)
    # Deny delete sharing so each opened component remains in place. Open the
    # final component itself, including if it has become a reparse point.
    if parent is None:
        handle = kernel.CreateFileW(str(path), access, 3, None, 3, 0x02200000, None)
        if handle == ctypes.c_void_p(-1).value:
            raise ctypes.WinError(ctypes.get_last_error())
    else:
        handle = windows_open_relative(parent, path.name, access)
    try:
        attributes = (w.DWORD * 2)()
        if not kernel.GetFileInformationByHandleEx(handle, 9, attributes, ctypes.sizeof(attributes)):
            raise ctypes.WinError(ctypes.get_last_error())
        require(not attributes[0] & 0x400 and (not directory or attributes[0] & 0x10),
                f"Unsafe move path: {path}")
        yield handle
    finally:
        kernel.CloseHandle(handle)


def windows_move(source_handle, destination_parent, destination_name):
    from ctypes import wintypes as w

    class RenameInfo(ctypes.Structure):
        _fields_ = [("flags", w.DWORD), ("root_directory", w.HANDLE),
                    ("name_length", w.DWORD), ("name", w.WCHAR)]

    name = destination_name.encode("utf-16-le")
    buf = ctypes.create_string_buffer(max(ctypes.sizeof(RenameInfo), RenameInfo.name.offset + len(name) + 2))
    info = RenameInfo.from_buffer(buf)
    info.root_directory = destination_parent
    info.name_length = len(name)
    ctypes.memmove(ctypes.addressof(buf) + RenameInfo.name.offset, name, len(name))
    # The Win32 wrapper rejects a relative target on some Windows builds.
    # Native FileRenameInformation accepts a target directory handle.
    ntdll = ctypes.WinDLL("ntdll")
    ntdll.NtSetInformationFile.argtypes = (w.HANDLE, w.LPVOID, w.LPVOID, w.DWORD, ctypes.c_int)
    status_block = (ctypes.c_size_t * 2)()
    status = ntdll.NtSetInformationFile(source_handle, status_block, buf, len(buf), 10)
    if status != 0:
        error = windows_error(ntdll, status)
        if error in (80, 183):
            raise FileExistsError(errno.EEXIST, os.strerror(errno.EEXIST), destination_name)
        raise ctypes.WinError(error)


def rename_exclusive(source, destination, *, check_source=None):
    """No-replace move through verified parents; optionally check the source under guard."""
    require(all(path.is_absolute() and ".." not in path.parts and path.name
                for path in (source, destination)), "Unsafe rename operands")
    with ExitStack() as stack:
        if os.name == "nt":
            parents = {part for path in (source.parent, destination.parent)
                       for part in (*path.parents, path)}
            handles = {}
            for part in sorted(parents, key=lambda item: (len(item.parts), str(item))):
                handles[part] = stack.enter_context(windows_move_handle(
                    part, parent=handles.get(part.parent), directory=True))
            handle = stack.enter_context(windows_move_handle(
                source, parent=handles[source.parent], delete=True))
            if check_source:
                check_source()
            windows_move(handle, handles[destination.parent], destination.name)
        else:
            source_fd = stack.enter_context(posix_directory(source.parent))
            destination_fd = stack.enter_context(posix_directory(destination.parent))
            original = os.stat(source.name, dir_fd=source_fd, follow_symlinks=False)
            require(stat.S_ISREG(original.st_mode) or stat.S_ISDIR(original.st_mode),
                    f"Unsafe move source: {source}")
            if check_source:
                check_source()
                current = os.stat(source.name, dir_fd=source_fd, follow_symlinks=False)
                require(os.path.samestat(original, current), f"Move source was replaced: {source}")
            posix_move(source_fd, source.name, destination_fd, destination.name)


@contextmanager
def deployment_lock(path, read_only):
    if os.name == "nt":
        with windows_lock(path, read_only):
            yield
        return
    import fcntl

    flags = os.O_RDONLY if read_only else os.O_RDWR | os.O_CREAT
    fd = os.open(path, flags | os.O_NOFOLLOW | os.O_NONBLOCK, mode=0o600)
    try:
        fcntl.flock(fd, (fcntl.LOCK_SH if read_only else fcntl.LOCK_EX) | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


@contextmanager
def windows_lock(path, read_only):
    from ctypes import wintypes as w

    class Overlapped(ctypes.Structure):
        _fields_ = [("internal", ctypes.c_size_t), ("internal_high", ctypes.c_size_t),
                    ("offset", w.DWORD), ("offset_high", w.DWORD), ("event", w.HANDLE)]

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateFileW.argtypes = (w.LPCWSTR, w.DWORD, w.DWORD, w.LPVOID,
                                  w.DWORD, w.DWORD, w.HANDLE)
    kernel.CreateFileW.restype = w.HANDLE
    kernel.LockFileEx.argtypes = (w.HANDLE, w.DWORD, w.DWORD, w.DWORD, w.DWORD,
                                 ctypes.POINTER(Overlapped))
    kernel.CloseHandle.argtypes = (w.HANDLE,)
    access = 0x80000000 if read_only else 0xC0000000  # GENERIC_READ / GENERIC_WRITE
    # Share reads and writes, deny deletion; open the reparse point itself.
    handle = kernel.CreateFileW(str(path), access, 3, None, 3 if read_only else 4, 0x00200000, None)
    if handle == ctypes.c_void_p(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        require(kind(path) == "file", f"Unsafe lock: {path}")
        flags = 1 if read_only else 3  # FAIL_IMMEDIATELY and, for writers, EXCLUSIVE_LOCK
        if not kernel.LockFileEx(handle, flags, 0, 1, 0, ctypes.byref(Overlapped())):
            raise ctypes.WinError(ctypes.get_last_error())
        yield
    finally:
        kernel.CloseHandle(handle)
