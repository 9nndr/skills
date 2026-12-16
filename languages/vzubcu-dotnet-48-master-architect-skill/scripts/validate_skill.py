"""Static skill/distribution checks; not a compiler or agent evaluator."""
import re
from pathlib import Path
from sync_bundles import ROOT, CANONICAL, bundle_files, sync
from generate_fragments import render

def validate_frontmatter(skill, directory_name):
    """Check our deliberately simple scalar-only YAML frontmatter convention.
    The upstream skills-ref validator independently checks the full specification in CI.
    """
    parts=skill.split("---\n",2)
    if len(parts)!=3 or parts[0] or not parts[2].strip():
        raise ValueError("Invalid skill frontmatter/body")
    fields={}
    for line in parts[1].splitlines():
        key,sep,value=line.partition(": ")
        if not sep or key in fields or key not in {"name","description","license","compatibility"}:
            raise ValueError("Unsupported or duplicate frontmatter field: "+key)
        fields[key]=value.strip()
    name=fields.get("name","")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",name) or len(name)>64 or name!=directory_name:
        raise ValueError("Invalid skill name")
    if not 1<=len(fields.get("description",""))<=1024:
        raise ValueError("Invalid skill description")
    if "compatibility" in fields and not 1<=len(fields["compatibility"])<=500:
        raise ValueError("Invalid compatibility field")
    if fields.get("license")!="MIT":
        raise ValueError("Unexpected license")
    if len(parts[2].splitlines())>500:
        raise ValueError("Skill body exceeds project size budget")
    return fields

def validate():
    count=sync(check=True)
    skill=(CANONICAL/"SKILL.md").read_text(encoding="utf-8")
    validate_frontmatter(skill,CANONICAL.name)
    links=re.findall(r"\]\((references/[^)]+)\)",skill)
    expected={p.as_posix() for p in bundle_files(CANONICAL) if p.parent==Path("references")}
    if len(links)!=len(set(links)) or set(links)!=expected or len(links)!=15:
        raise ValueError("Missing/duplicate specialist links")
    if not all((CANONICAL/x).is_file() for x in links):
        raise ValueError("Broken skill reference")
    checks=[
        ("TLS 1.2 only" not in skill,"TLS policy"),
        ("Never silently retarget" in skill,"target preservation"),
        ("EF.CompileQuery((" not in (ROOT/"snippets"/"ef6-compiled-query.cs").read_text(encoding="utf-8"),"EF6 API"),
        ("HashCode.Combine(" not in (ROOT/"snippets"/"immutable-value-object.cs").read_text(encoding="utf-8"),"BCL API"),
        ("await _db.SaveChangesAsync();" in (ROOT/"snippets"/"test-integration-ef6.cs").read_text(encoding="utf-8"),"EF6 commit"),
        ("await _presenter.SaveAsync();" in (ROOT/"snippets"/"test-moq-mvp.cs").read_text(encoding="utf-8"),"async test"),
        (render()==(ROOT/"tests"/"FrameworkSmoke"/"CompiledFragments.cs").read_text(encoding="utf-8"),"compile wrapper drift"),
        (bool(re.fullmatch(r"\d+\.\d+\.\d+",(ROOT/"VERSION").read_text().strip())),"version")
    ]
    for ok,name in checks:
        if not ok: raise ValueError(name)
    return count,len(links)
if __name__=="__main__":
    files,refs=validate()
    print("PASS: six identical bundles,",files,"files,",refs,"references, generated wrappers and policy checks")
