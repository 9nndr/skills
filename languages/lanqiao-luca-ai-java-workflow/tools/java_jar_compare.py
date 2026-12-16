"""Compare class and member declarations in two JARs without loading Java."""

import argparse
import hashlib
import json
import os
import stat
import sys
import zipfile
import zlib


BOOT_CLASSES = 'BOOT-INF/classes/'
VERSIONED_CLASSES = 'META-INF/versions/'
MAX_CLASS_BYTES = 16 * 1024 * 1024
MAX_TOTAL_CLASS_BYTES = 256 * 1024 * 1024
CONSTANT_SIZE = {3: 4, 4: 4, 8: 2, 9: 4, 10: 4, 11: 4, 12: 4,
                 15: 3, 16: 2, 17: 4, 18: 4, 19: 2, 20: 2}


class ClassReader:
    def __init__(self, data):
        self.data = data
        self.position = 0
        self.constants = {}

    def take(self, size):
        start = self.position
        self.position += size
        if self.position > len(self.data):
            raise ValueError('truncated class file')
        return self.data[start:self.position]

    def integer(self, size=2):
        return int.from_bytes(self.take(size), 'big')

    def read_constants(self):
        count = self.integer()
        index = 1
        while index < count:
            tag = self.integer(1)
            if tag == 1:
                self.constants[index] = self.take(self.integer())
            elif tag == 7:
                self.constants[index] = self.integer()
            elif tag in (5, 6) and index + 1 < count:
                self.take(8)
                index += 1
            elif tag in CONSTANT_SIZE:
                self.take(CONSTANT_SIZE[tag])
            else:
                raise ValueError('invalid class file constant')
            index += 1

    def text(self, index):
        value = self.constants.get(index)
        if not isinstance(value, bytes):
            raise ValueError('invalid class file string reference')
        # The JVM encodes NUL specially and supplementary characters as surrogate pairs.
        text = value.replace(b'\xc0\x80', b'\0').decode('utf-8', 'surrogatepass')
        return text.encode('utf-16-le', 'surrogatepass').decode('utf-16-le', 'surrogatepass')

    def class_name(self, index):
        index = self.constants.get(index)
        if not isinstance(index, int):
            raise ValueError('invalid class reference')
        return self.text(index)

    def attributes(self):
        signature = None
        for _ in range(self.integer()):
            name = self.text(self.integer())
            size = self.integer(4)
            if name == 'Signature':
                if size != 2 or signature is not None:
                    raise ValueError('invalid Signature attribute')
                signature = self.text(self.integer())
            else:
                self.take(size)
        return signature

    def members(self):
        items = {}
        for _ in range(self.integer()):
            flags = self.integer()
            name = self.text(self.integer())
            descriptor = self.text(self.integer())
            key = (name, descriptor)
            if key in items:
                raise ValueError('duplicate class member')
            items[key] = {
                'name': name, 'descriptor': descriptor, 'signature': self.attributes(), 'flags': flags,
            }
        return items

    def read(self):
        if self.take(4) != b'\xca\xfe\xba\xbe':
            raise ValueError('invalid class file header')
        self.take(4)  # Minor and major versions do not affect the declaration comparison.
        self.read_constants()
        flags = self.integer()
        name = self.class_name(self.integer())
        superclass_index = self.integer()
        superclass = self.class_name(superclass_index).replace('/', '.') if superclass_index else None
        interfaces = [self.class_name(self.integer()).replace('/', '.') for _ in range(self.integer())]
        fields = self.members()
        methods = self.members()
        declaration = {
            'flags': flags, 'superclass': superclass, 'interfaces': interfaces,
            'signature': self.attributes(),
        }
        if self.position != len(self.data):
            raise ValueError('unexpected trailing class file bytes')
        return name, {'declaration': declaration, 'fields': fields, 'methods': methods}


def class_inventory(archive, package_prefix):
    entries = archive.infolist()
    prefix = BOOT_CLASSES if any(entry.filename.startswith(BOOT_CLASSES) for entry in entries) else ''
    classes = {}
    total_bytes = 0
    for entry in entries:
        path = entry.filename
        if not path.endswith('.class') or not path.startswith(prefix):
            continue
        relative = path[len(prefix):]
        if relative.startswith(VERSIONED_CLASSES):
            raise ValueError('versioned class entries are unsupported')
        if not relative.startswith(package_prefix):
            continue
        if entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
            raise ValueError('unsupported application class compression')
        if entry.file_size > MAX_CLASS_BYTES:
            raise ValueError('an application class exceeds the 16 MiB limit')
        total_bytes += entry.file_size
        if total_bytes > MAX_TOTAL_CLASS_BYTES:
            raise ValueError('application classes exceed the 256 MiB limit')
        name, details = ClassReader(archive.read(entry)).read()
        if relative != f'{name}.class':
            raise ValueError('class name does not match its archive entry')
        name = name.replace('/', '.')
        if name in classes:
            raise ValueError('duplicate application class in archive')
        classes[name] = details
    return classes


def file_version(info):
    return info.st_size, info.st_mtime_ns, info.st_ctime_ns


def inspect(path, package_prefix):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NONBLOCK), 'rb') as source:
        before = os.fstat(source.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError('expected a regular JAR file')
        digest = hashlib.sha256()
        for block in iter(lambda: source.read(1024 * 1024), b''):
            digest.update(block)
        with zipfile.ZipFile(source) as archive:
            classes = class_inventory(archive, package_prefix)
        if file_version(before) != file_version(os.fstat(source.fileno())):
            raise ValueError('JAR changed during the read')
    return digest.hexdigest(), classes


def inspect_input(path, package_prefix, label):
    try:
        return inspect(path, package_prefix)
    except UnicodeDecodeError:
        raise ValueError(f'{label} JAR: invalid encoded class or archive name') from None
    except OSError as exc:
        raise ValueError(f'{label} JAR: {exc.strerror or "read failed"}') from None
    except ValueError as exc:
        raise ValueError(f'{label} JAR: {exc}') from None
    except (zipfile.BadZipFile, zlib.error, RuntimeError):
        raise ValueError(f'{label} JAR: corrupt or unreadable ZIP archive') from None


def member_changes(before, after):
    return {
        'added': [after[key] for key in sorted(after.keys() - before.keys())],
        'removed': [before[key] for key in sorted(before.keys() - after.keys())],
        'changed': [
            {'before': before[key], 'after': after[key]}
            for key in sorted(before.keys() & after.keys()) if before[key] != after[key]
        ],
    }


def compare(before_path, after_path, package=None):
    if package is not None and not all(part.replace('$', '_').isidentifier() for part in package.split('.')):
        raise ValueError('package must be a dotted Java package name')
    prefix = package.replace('.', '/') + '/' if package else ''
    before_sha, before = inspect_input(before_path, prefix, 'before')
    after_sha, after = inspect_input(after_path, prefix, 'after')
    if package and not (before or after):
        raise ValueError('no classes matched the package in either JAR')

    changed = {}
    for name in sorted(before.keys() & after.keys()):
        old = before[name]
        new = after[name]
        if old == new:
            continue
        changes = {
            'fields': member_changes(old['fields'], new['fields']),
            'methods': member_changes(old['methods'], new['methods']),
        }
        if old['declaration'] != new['declaration']:
            changes['declaration'] = {'before': old['declaration'], 'after': new['declaration']}
        changed[name] = changes
    return {
        'before_sha256': before_sha,
        'after_sha256': after_sha,
        'before_class_count': len(before),
        'after_class_count': len(after),
        'package': package,
        'added_classes': sorted(after.keys() - before.keys()),
        'removed_classes': sorted(before.keys() - after.keys()),
        'changed_classes': changed,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before-jar', required=True, metavar='JAR')
    parser.add_argument('--after-jar', required=True, metavar='JAR')
    parser.add_argument('--package', metavar='DOTTED_PACKAGE')
    args = parser.parse_args(argv)
    try:
        result = compare(args.before_jar, args.after_jar, args.package)
    except ValueError as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
