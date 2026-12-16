"""Package the frozen bookmark example and verify the running JAR over loopback."""

import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import platform
import re
import signal
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "examples/workflow-bookmark-tags"
BOOT_VERSION = "3.5.16"
START_CLASS = "example.workflow.DemoApplication"
SETTINGS = """<settings xmlns="http://maven.apache.org/SETTINGS/1.2.0">
  <mirrors>
    <mirror><id>public-central-only</id><mirrorOf>*</mirrorOf>
      <url>https://repo.maven.apache.org/maven2</url></mirror>
  </mirrors>
</settings>
"""


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def require(predicate, message):
    if not predicate:
        raise RuntimeError(message)


def stage_application(destination):
    manifest = json.loads((SOURCE / "artifact-manifest.json").read_text(encoding="utf-8"))
    rows = [row for row in manifest["files"] if row["path"].startswith("app/")]
    declared = {row["path"]: row["sha256"] for row in rows}
    files = sorted(path for path in (SOURCE / "app").rglob("*") if path.is_file())
    actual = {path.relative_to(SOURCE).as_posix() for path in files}
    require(actual == set(declared) and len(declared) == len(rows), "frozen app file set differs")
    for path in files:
        name = path.relative_to(SOURCE).as_posix()
        require(not path.is_symlink() and path.resolve().is_relative_to(SOURCE),
                f"invalid source path: {name}")
        source_bytes = path.read_bytes()
        require(hashlib.sha256(source_bytes).hexdigest() == declared[name],
                f"frozen app identity differs: {name}")
        target = destination / path.relative_to(SOURCE / "app")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source_bytes)
    return declared


def checked_command(command, cwd, env, timeout):
    with subprocess.Popen(command, cwd=cwd, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, start_new_session=True) as process:
        try:
            output, _ = process.communicate(timeout=timeout)
        except subprocess.TimeoutExpired as error:
            os.killpg(process.pid, signal.SIGKILL)
            process.communicate()
            raise RuntimeError("command timed out and its process group was stopped") from error
    if process.returncode:
        diagnostics = "\n".join(line for line in output.splitlines() if line.startswith("[ERROR]"))
        raise RuntimeError(f"command exited {process.returncode}\n{diagnostics}")
    return output


def package(app, maven, env, local_home, cache, timeout, offline):
    settings = app.parent / "settings.xml"
    settings.write_text(SETTINGS, encoding="utf-8")
    command = [
        str(maven), "--batch-mode", "--no-transfer-progress",
        "--settings", str(settings), "--global-settings", str(settings),
        f"-Dmaven.repo.local={cache}", f"-Duser.home={local_home}", "-Dstyle.color=never",
        "-Dproject.build.outputTimestamp=2026-12-07T00:00:00Z",
        "package", f"org.springframework.boot:spring-boot-maven-plugin:{BOOT_VERSION}:repackage",
    ]
    if offline:
        command.insert(1, "--offline")
    checked_command(command, app, env, timeout)

    reports = sorted((app / "target/surefire-reports").glob("TEST-*.xml"))
    tests = [test for file in reports for test in ET.parse(file).getroot().findall("testcase")]
    require(len(tests) == 13 and len({test.attrib["name"] for test in tests}) == 13
            and not any(test.find(tag) is not None for test in tests
                        for tag in ("failure", "error", "skipped")),
            "expected all 13 distinct existing tests to pass")

    jars = sorted((app / "target").glob("*.jar"))
    require(len(jars) == 1, "build did not produce exactly one JAR")
    jar = jars[0]
    with ZipFile(jar) as archive:
        manifest = archive.read("META-INF/MANIFEST.MF").decode("utf-8").splitlines()
        require("Main-Class: org.springframework.boot.loader.launch.JarLauncher" in manifest
                and f"Start-Class: {START_CLASS}" in manifest
                and f"Spring-Boot-Version: {BOOT_VERSION}" in manifest
                and f"BOOT-INF/classes/{START_CLASS.replace('.', '/')}.class" in archive.namelist(),
                "packaged artifact is not the expected executable Spring Boot JAR")
    return jar, len(tests)


def server_port(process, log_path):
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline and process.poll() is None:
        output = log_path.read_text(encoding="utf-8", errors="replace")
        match = re.search(r"Tomcat started on port (\d+) \(http\)", output)
        if match and "Started DemoApplication" in output:
            return int(match.group(1))
        time.sleep(0.05)
    raise RuntimeError("Spring did not report its assigned HTTP port and startup before the deadline")


def replace_tags(port, fields):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        connection.request(
            "PUT", "/bookmarks/demo/tags", body=json.dumps(fields),
            headers={"Content-Type": "application/json", "X-Demo-Actor": "reader-demo"},
        )
        response = connection.getresponse()
        return response.status, json.loads(response.read())
    finally:
        connection.close()


def verify_business(port):
    initial = {"owner": "reader-demo", "title": "Read later", "tags": ["old"],
               "savedSequence": 11, "version": 0}
    expected = dict(initial, tags=["ai", "java"], version=1)
    cases = (
        ("blank_tag_rejected", {"expectedVersion": 0, "tags": ["candidate", " "]},
         400, {"code": "INVALID_TAG"}),
        ("state_unchanged_after_blank_tag", {"expectedVersion": 0, "tags": ["old"]},
         200, initial),
        ("replace_normalizes_deduplicates_and_preserves_fields",
         {"expectedVersion": 0, "tags": [" ai ", "ai", "java"]}, 200, expected),
        ("stale_version_rejected", {"expectedVersion": 0, "tags": ["other"]},
         409, {"code": "STALE_VERSION"}),
        ("state_unchanged_after_stale_version", {"expectedVersion": 1, "tags": ["ai", "java"]},
         200, expected),
    )
    observations = []
    for name, payload, expected_status, expected_body in cases:
        status, body = replace_tags(port, payload)
        require((status, body) == (expected_status, expected_body),
                f"unexpected HTTP status or response body: {name}")
        observations.append({"case": name, "http_status": status, "response": body})
    return observations


def verify_instance(java, jar, env, local_home, temporary, expected_sha):
    log_path = temporary / "spring.log"
    command = [
        str(java), f"-Duser.home={local_home}", "-jar", str(jar),
        "--server.address=127.0.0.1", "--server.port=0", "--spring.main.banner-mode=off",
    ]
    require(sha256(jar) == expected_sha, "JAR changed before startup")
    with log_path.open("w", encoding="utf-8") as log:
        process = subprocess.Popen(command, cwd=temporary, env=env,
                                   stdout=log, stderr=subprocess.STDOUT)
        try:
            port = server_port(process, log_path)
            status, body = replace_tags(port, {"tags": []})
            require((status, body) == (400, {"code": "MISSING_VERSION"}),
                    "application-specific HTTP readiness response did not match")
            observations = verify_business(port)
            require(process.poll() is None and sha256(jar) == expected_sha,
                    "instance stopped or its JAR changed during verification")
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)
    return {
        "status": "PASSED", "address": "loopback", "port": "assigned by OS",
        "readiness_http_status": status, "readiness_response": body,
        "artifact_sha256": expected_sha, "process_stopped": process.poll() is not None,
    }, observations


def execute(args):
    java_home, maven_home, cache = (path.resolve() for path in
                                    (args.java_home, args.maven_home, args.repository))
    require(os.name == "posix" and 0 < args.timeout <= 600, "POSIX and a bounded timeout required")
    require(not cache.is_relative_to(ROOT), "Maven cache must be outside the public source tree")
    java, maven = java_home / "bin/java", maven_home / "bin/mvn"
    require(java.is_file() and maven.is_file(), "usable explicit JDK and Maven homes are required")
    cache.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="bookmark-jar-smoke-") as directory:
        temporary = Path(directory)
        local_home = temporary / "java-home"
        local_home.mkdir()
        env = {"PATH": os.defpath, "JAVA_HOME": str(java_home),
               "MAVEN_SKIP_RC": "true", "LC_ALL": "C"}
        java_output = checked_command([str(java), "-version"], temporary, env, 10)
        maven_output = checked_command([str(maven), "--version"], temporary, env, 10)
        java_version = re.search(r'version "([^"]+)"', java_output)
        maven_version = re.search(r"Apache Maven ([0-9][^\s]*)", maven_output)
        require(java_version is not None and maven_version is not None,
                "cannot identify the tested JDK and Maven versions")

        app = temporary / "app"
        sources = stage_application(app)
        jar, tests = package(app, maven, env, local_home, cache, args.timeout, args.offline)
        artifact = {"name": jar.name, "sha256": sha256(jar),
                    "spring_boot": BOOT_VERSION, "start_class": START_CLASS}
        startup, observations = verify_instance(java, jar, env, local_home, temporary, artifact["sha256"])
        return {
            "status": "PASSED",
            "runner_sha256": sha256(Path(__file__)),
            "source_sha256": sources,
            "environment": {"os": platform.system(), "arch": platform.machine(),
                            "java": java_version.group(1), "maven": maven_version.group(1)},
            "build": {"status": "PASSED", "tests": tests, "failures": 0, "skipped": 0},
            "artifact": artifact,
            "startup": startup,
            "business": {"status": "PASSED", "observations": observations},
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--java-home", required=True, type=Path)
    parser.add_argument("--maven-home", required=True, type=Path)
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--timeout", type=int, default=240, help="Maven deadline in seconds")
    args = parser.parse_args()
    print(json.dumps(execute(args), indent=2))


if __name__ == "__main__":
    main()
