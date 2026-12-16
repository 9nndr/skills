import hashlib
import json
import struct
import subprocess
import sys
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path


TOOL = Path(__file__).resolve().parents[1] / 'tools' / 'java_jar_compare.py'


def u2(*values):
    return struct.pack('>' + 'H' * len(values), *values)


def class_file(name, fields=(), methods=(), parent='java/lang/Object'):
    constants = []

    def string(value):
        data = value.encode('utf-8')
        constants.append(b'\x01' + u2(len(data)) + data)
        return len(constants)

    def class_ref(value):
        name_index = string(value)
        constants.append(b'\x07' + u2(name_index))
        return len(constants)

    def members(items, flags):
        result = [u2(len(items))]
        for member_name, descriptor, signature in items:
            result.append(u2(flags, string(member_name), string(descriptor), int(signature is not None)))
            if signature is not None:
                result.append(u2(string('Signature')) + struct.pack('>I', 2) + u2(string(signature)))
        return b''.join(result)

    descriptor = u2(0x0021, class_ref(name), class_ref(parent), 0)
    descriptor += members(fields, 0x0001) + members(methods, 0x0101) + u2(0)
    return bytes.fromhex('cafebabe0000003d') + u2(len(constants) + 1) + b''.join(constants) + descriptor


class JavaJarCompareTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)

    def jar(self, name, entries):
        path = self.root / name
        with zipfile.ZipFile(path, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
            for member, data in entries:
                archive.writestr(member, data)
        return path

    def compare(self, before, after, *options):
        return subprocess.run(
            [sys.executable, '-B', str(TOOL), '--before-jar', str(before), '--after-jar', str(after), *options],
            capture_output=True, text=True,
        )

    def test_compares_classes_descriptors_signatures_and_layouts(self):
        shared = 'example/catalog/Item'
        before = self.jar('before.jar', [
            (f'{shared}.class', class_file(shared, fields=[
                ('count', 'I', None), ('items', 'Ljava/util/List;', 'Ljava/util/List<Ljava/lang/String;>;'),
            ], methods=[('read', '()I', None), ('read', '(I)I', None)])),
            ('example/catalog/Old.class', class_file('example/catalog/Old')),
            ('example/catalogue/Outside.class', class_file('example/catalogue/Outside')),
        ])
        after = self.jar('after.jar', [
            (f'BOOT-INF/classes/{shared}.class', class_file(shared, fields=[
                ('count', 'J', None), ('items', 'Ljava/util/List;', 'Ljava/util/List<Ljava/lang/Long;>;'),
            ], methods=[('read', '()J', None), ('read', '(I)I', None)], parent='example/catalog/Base')),
            ('BOOT-INF/classes/example/catalog/sub/New.class', class_file('example/catalog/sub/New')),
            ('example/catalog/Launcher.class', class_file('example/catalog/Launcher')),
            ('BOOT-INF/lib/dependency.jar', b'not part of the application classes'),
        ])
        result = self.compare(before, after, '--package', 'example.catalog')
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output['before_sha256'], hashlib.sha256(before.read_bytes()).hexdigest())
        self.assertEqual(output['after_sha256'], hashlib.sha256(after.read_bytes()).hexdigest())
        self.assertEqual(output['before_class_count'], 2)
        self.assertEqual(output['after_class_count'], 2)
        self.assertEqual(output['added_classes'], ['example.catalog.sub.New'])
        self.assertEqual(output['removed_classes'], ['example.catalog.Old'])
        changes = output['changed_classes']['example.catalog.Item']
        self.assertEqual(changes['declaration']['after']['superclass'], 'example.catalog.Base')
        fields = changes['fields']
        self.assertEqual([item['descriptor'] for item in fields['removed']], ['I'])
        self.assertEqual([item['descriptor'] for item in fields['added']], ['J'])
        self.assertEqual(fields['changed'][0]['before']['signature'], 'Ljava/util/List<Ljava/lang/String;>;')
        self.assertEqual(fields['changed'][0]['after']['signature'], 'Ljava/util/List<Ljava/lang/Long;>;')
        methods = changes['methods']
        self.assertEqual([item['descriptor'] for item in methods['removed']], ['()I'])
        self.assertEqual([item['descriptor'] for item in methods['added']], ['()J'])
        self.assertEqual(methods['changed'], [])

    def test_identical_archives_and_nonmatching_package(self):
        name = 'example/catalog/Item'
        archive = self.jar('example.jar', [(f'{name}.class', class_file(name))])
        result = self.compare(archive, archive)
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output['before_sha256'], output['after_sha256'])
        self.assertEqual(output['changed_classes'], {})
        self.assertEqual(output['added_classes'], [])
        self.assertEqual(output['removed_classes'], [])
        result = self.compare(archive, archive, '--package', 'example.missing')
        self.assertEqual(result.returncode, 2)
        self.assertIn('no classes matched', result.stderr)

    def test_invalid_archives_classes_and_versioned_entries_fail_closed(self):
        name = 'example/catalog/Item'
        entry = f'{name}.class'
        content = class_file(name)
        good = self.jar('good.jar', [(entry, content)])
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)
            duplicate = self.jar('duplicate.jar', [(entry, content), (entry, content)])
        bad_zip = self.root / 'bad.zip'
        bad_zip.write_bytes(b'not a zip')
        for archive, reason in (
            (bad_zip, 'ZIP archive'),
            (self.jar('bad.jar', [(entry, content[:-1])]), 'truncated class file'),
            (self.jar('mismatch.jar', [('Wrong.class', content)]), 'match its archive entry'),
            (self.jar('versioned.jar', [(f'META-INF/versions/17/{entry}', content)]), 'versioned class'),
            (duplicate, 'duplicate application class'),
        ):
            with self.subTest(archive=archive.name):
                result = self.compare(good, archive)
                self.assertEqual(result.returncode, 2)
                self.assertIn(reason, result.stderr)
                self.assertEqual(result.stdout, '')
