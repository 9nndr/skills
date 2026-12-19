import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

METADATA_URL = (
    "https://repo.maven.apache.org/maven2/dev/rn2kmp/"
    "dev.rn2kmp.gradle.plugin/maven-metadata.xml"
)


def main():
    try:
        with urllib.request.urlopen(METADATA_URL, timeout=10) as response:
            version = (ET.parse(response).findtext("versioning/release") or "").strip()
    except (OSError, ET.ParseError) as error:
        sys.exit(f"Could not read the RN2KMP Maven Central metadata: {error}")

    if not re.fullmatch(r"[0-9][A-Za-z0-9._-]*", version) or version.upper().endswith("-SNAPSHOT"):
        sys.exit("Maven Central did not return a usable RN2KMP release")

    print(f'id("dev.rn2kmp") version "{version}"')


if __name__ == "__main__":
    main()
