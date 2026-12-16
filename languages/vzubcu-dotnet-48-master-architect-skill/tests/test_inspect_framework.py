import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from inspect_framework import inspect, main

class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)

    def put(self,path,content):
        p=self.root/path
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(content,encoding="utf-8")
        return p

    def scan(self):
        return inspect(self.root)

    def codes(self):
        return {x["code"] for x in self.scan()["findings"]}

    def test_classic_namespace(self):
        self.put("old.csproj",'<Project xmlns="http://schemas.microsoft.com/developer/msbuild/2003"><PropertyGroup><TargetFrameworkVersion>v4.8</TargetFrameworkVersion></PropertyGroup></Project>')
        self.assertEqual(self.scan()["projects"][0]["declared_targets"][0]["id"],"net48")
        self.assertFalse(self.scan()["evaluated"])

    def test_sdk_multitarget(self):
        self.put("app.csproj",'<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFrameworks>net481;net8.0</TargetFrameworks></PropertyGroup></Project>')
        self.assertIn("MIXED_TARGETS",self.codes())

    def test_modern_only(self):
        self.put("app.csproj",'<Project><PropertyGroup><TargetFramework>net8.0</TargetFramework></PropertyGroup></Project>')
        self.assertIn("OUT_OF_SCOPE",self.codes())

    def test_conditional(self):
        self.put("app.csproj",'<Project><PropertyGroup Condition="x"><TargetFramework>net8.0</TargetFramework></PropertyGroup></Project>')
        self.assertIn("TARGET_UNEVALUATED",self.codes())
        self.assertNotIn("OUT_OF_SCOPE",self.codes())

    def test_imports(self):
        self.put("Directory.Build.props",'<Project/>')
        self.put("nested/app.csproj",'<Project><PropertyGroup><TargetFramework>net48</TargetFramework></PropertyGroup></Project>')
        self.assertEqual(self.scan()["projects"][0]["ancestor_files"],["Directory.Build.props"])
        self.assertIn("TARGET_UNEVALUATED",self.codes())

    def test_older_and_language(self):
        self.put("app.csproj",'<Project><PropertyGroup><TargetFramework>net462</TargetFramework><LangVersion>latest</LangVersion></PropertyGroup></Project>')
        self.assertTrue({"OLDER_TARGET","LANGUAGE_POLICY"}<=self.codes())

    def test_package_and_assets(self):
        self.put("app.csproj",'<Project><PropertyGroup><TargetFramework>net48</TargetFramework></PropertyGroup><ItemGroup><PackageReference Include="Microsoft.EntityFrameworkCore"/></ItemGroup></Project>')
        self.put("packages.config",'<packages><package id="EntityFramework" version="6.4.4" targetFramework="net48"/></packages>')
        self.put("obj/project.assets.json",json.dumps({"targets":{".NETFramework,Version=v4.8":{}}}))
        p=self.scan()["projects"][0]
        self.assertEqual(len(p["packages"]),2)
        self.assertEqual(p["restore_asset_targets"],[".NETFramework,Version=v4.8"])
        self.assertTrue({"PACKAGE_REVIEW","PACKAGE_VERSION_UNRESOLVED"}<=self.codes())

    def test_resolved_transitive_assets(self):
        self.put("app.csproj",'<Project><PropertyGroup><TargetFramework>net48</TargetFramework></PropertyGroup></Project>')
        self.put("web.config","<configuration><secret>not exported</secret></configuration>")
        self.put("obj/project.assets.json",json.dumps({"targets":{"net48":{
            "Example/1.0.0":{"type":"package","compile":{"lib/netstandard2.1/Example.dll":{}},"runtime":{}},
            "Good/2.0.0":{"type":"package","compile":{"lib/netstandard2.0/Good.dll":{}}}
        }}}))
        report=self.scan()
        p=report["projects"][0]
        self.assertEqual(len(p["resolved_package_assets"]),2)
        self.assertEqual(p["configuration_files"],["web.config"])
        self.assertIn("RESOLVED_ASSET_REVIEW",self.codes())
        self.assertNotIn("not exported",json.dumps(report))

    def test_heuristic_and_ignore(self):
        self.put("app.cs",'// DateOnly\nvar h = HashCode.Combine(a,b);')
        self.put("obj/generated.cs",'var h = HashCode.Combine(a,b);')
        hits=[x for x in self.scan()["findings"] if x["code"]=="API_REVIEW"]
        self.assertEqual([(x["path"],x["line"]) for x in hits],[("app.cs",2)])

    def test_invalid_xml_and_dtd(self):
        self.put("bad.csproj","<broken")
        self.put("dtd.csproj",'<!DOCTYPE x [<!ENTITY y "foo">]><Project>&y;</Project>')
        self.assertIn("XML_UNREADABLE",self.codes())

    def test_exit_policy(self):
        self.put("app.csproj",'<Project><PropertyGroup><TargetFramework>net8.0</TargetFramework></PropertyGroup></Project>')
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main([str(self.root)]),1)
            self.assertEqual(main([str(self.root),"--fail-on","never"]),0)

    def test_unresolved(self):
        self.put("app.csproj",'<Project><PropertyGroup><TargetFramework>$(Framework)</TargetFramework></PropertyGroup></Project>')
        self.assertIn("TARGET_UNEVALUATED",self.codes())

    def test_no_project(self):
        self.assertIn("NO_PROJECTS",self.codes())

if __name__=="__main__":
    unittest.main()
