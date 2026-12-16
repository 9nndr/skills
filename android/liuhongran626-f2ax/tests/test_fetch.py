"""Test only the HTTP boundary with synthetic design data, including failure paths."""
import io
import json
import os
from contextlib import redirect_stdout
from pathlib import Path
import sys
import tempfile
from unittest import TestCase
from unittest.mock import patch

import run

READER = Path(__file__).resolve().parents[1] / "examples/reader"
URL = "https://www.figma.com/design/key88/Frame?node-id=1-1&t=private_query"
SECRET = "token_for_local_tests"


class Response:
    def __init__(self, code, body, headers):
        self.status = code
        self.body = io.BytesIO(body)
        self.headers = headers

    def read(self, size):
        return self.body.read(size)

    def getheader(self, name, default=None):
        return self.headers.get(name, default)


class Api(TestCase):
    def setUp(self):
        patcher = patch("http.client.HTTPSConnection", autospec=True)
        self.addCleanup(patcher.stop)
        self.factory = patcher.start()
        self.conn = self.factory.return_value

    def fetch(self, code, body=b"", headers=None, token=SECRET):
        self.conn.getresponse.return_value = Response(code,body,headers or {})
        output = io.StringIO()
        with patch.dict(os.environ, {"FIGMA_TOKEN":token},clear=True), \
             patch.object(sys, "argv", ["run.py","--repo",str(READER),"--figma",URL]), \
             redirect_stdout(output), patch("sys.stderr",new_callable=io.StringIO) as err:
            try:
                run.main()
            except SystemExit as stop:
                self.assertNotEqual(stop.code, 0)
                return err.getvalue()
        return json.loads(output.getvalue())

    def test_rest_data_reaches_the_android_mapper(self):
        result = self.fetch(200,(READER.parent / "save.json").read_bytes())
        self.assertIsInstance(result,dict)
        self.assertEqual(result["mapping"][0]["class"],"dev.example.reader.ShelfButton")
        self.assertEqual(self.factory.call_args.args[0],"api.figma.com")
        self.assertEqual(self.conn.request.call_args.args,("GET","/v1/files/key88/nodes?ids=1%3A1"))
        self.assertEqual(self.conn.request.call_args.kwargs["headers"]["X-Figma-Token"],SECRET)
        self.assertNotIn("private_query", str(self.conn.request.call_args))
        self.assertNotIn(SECRET, json.dumps(result))
        self.conn.close.assert_called_once()

    def test_no_redirects_or_raw_provider_errors(self):
        for code in [301,302,401,403,404,429,500]:
            with self.subTest(status=code):
                self.conn.reset_mock()
                error = self.fetch(code,(SECRET+"private_query").encode(),{"Retry-After":"87",
                                   "Location":"https://trap.invalid/x"})
                self.assertIn(str(code),error)
                if code == 429:
                    self.assertIn("87",error)
                self.assertNotIn(SECRET,error)
                self.assertNotIn("private_query",error)
                self.conn.request.assert_called_once()

    def test_missing_wrong_or_oversized_design_is_rejected(self):
        for body, headers in [(b'{"nodes":{"1:1":null}}',{}),
                              (b'{"nodes":{"1:1":{"document":{"id":"1:2","type":"TEXT"}}}}',{}),
                              (b'<html>no</html>',{}),
                              (b'{}',{"Content-Length":"850000000"})]:
            with self.subTest(body=body):
                message = self.fetch(200,body,headers)
                self.assertIsInstance(message,str)
                self.assertIn("Figma",message)

    def test_invalid_token_and_timeout_are_redacted(self):
        error = self.fetch(200,token=SECRET+"\r\nX-Extra: content")
        self.assertNotIn(SECRET,error)
        self.factory.assert_not_called()
        self.conn.request.side_effect = TimeoutError(SECRET)
        self.assertNotIn(SECRET,self.fetch(200))

    def test_token_file_requires_explicit_path_and_private_permissions(self):
        from f2ax.figma_input import configured_token
        with tempfile.TemporaryDirectory() as td, patch.dict(os.environ, {}, clear=True):
            f = Path(td) / "private"
            f.write_text(SECRET + "\n")
            self.assertFalse(configured_token())
            os.environ["FIGMA_TOKEN_FILE"] = str(f)
            if os.name == "posix":
                f.chmod(0o644)
                with self.assertRaisesRegex(ValueError,"600"):
                    configured_token()
                f.chmod(0o600)
            self.assertEqual(configured_token(), SECRET)
            os.environ["FIGMA_TOKEN"] = "user_override"
            self.assertEqual(configured_token(),"user_override")
