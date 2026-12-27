"""Validate the exact VSIX. Supplying a digest also checks the live registry."""
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.error import HTTPError
from urllib.request import urlopen
from xml.etree import ElementTree
from zipfile import ZipFile

SOURCE = Path(__file__).resolve().parents[2] / "plugins/evidence-review-vscode"
API = "https://open-vsx.org/api/hermes-labs-ai/evidence-review"
FILES = {"LICENSE.txt": "LICENSE", "readme.md": "README.md", "package.json": "package.json",
         "extension.js": "extension.js", "evidence-review.png": "evidence-review.png"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(path, version):
    require(re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version), "Expected a stable version")
    expected = ("hermes-labs-ai", "evidence-review", version)
    with ZipFile(path) as archive:
        names = ["extension/" + n for n in FILES] + ["extension.vsixmanifest", "[Content_Types].xml"]
        require(sorted(archive.namelist()) == sorted(names), "Unexpected or duplicate VSIX entry")
        for name, local in FILES.items():
            require(archive.read("extension/" + name) == (SOURCE / local).read_bytes(), name + " differs from source")
        package = json.loads(archive.read("extension/package.json"))
        require((package["publisher"], package["name"], package["version"]) == expected, "Unexpected package")
        identities = ElementTree.fromstring(archive.read("extension.vsixmanifest")).findall(".//{*}Identity")
        require(len(identities) == 1, "Expected one VSIX identity")
        identity = identities[0].attrib
        require((identity["Publisher"], identity["Id"], identity["Version"]) == expected, "Unexpected VSIX")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def preflight(version, digest, approved):
    require(approved == digest and re.fullmatch("[0-9a-f]{64}", approved), "Review digest mismatch")
    with urlopen(API, timeout=20) as response:
        latest = json.load(response)
    require(latest["namespace"] == "hermes-labs-ai" and latest["name"] == "evidence-review"
            and latest["verified"] is True, "Unexpected publisher")
    require(version not in latest["allVersions"], "Already published")
    require(tuple(map(int, version.split("."))) > tuple(map(int, latest["version"].split("."))),
            "Version must advance")
    try:
        with urlopen(API + "/" + version, timeout=20):
            raise ValueError("Version already exists")
    except HTTPError as exc:
        exc.close()
        if exc.code != 404:
            raise


if __name__ == "__main__":
    vsix, requested, *approval = sys.argv[1:]
    digest = check(Path(vsix), requested)
    if approval:
        reviewed, = approval
        preflight(requested, digest, reviewed)
    print(f"Evidence Review {requested} SHA-256 `{digest}`")
