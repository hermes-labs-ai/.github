import importlib.util
from io import BytesIO
import json
from pathlib import Path
from unittest import TestCase, mock
from urllib.error import HTTPError
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vsix_check", ROOT / "scripts/open-vsx/check.py")
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)
DIGEST = "f" * 64
VERSION = json.loads((release.SOURCE / "package.json").read_text())["version"]


def metadata():
    return BytesIO(json.dumps(dict(namespace="hermes-labs-ai", name="evidence-review",
                                 verified=True, version="1.2.0", allVersions={"1.2.0": ""})).encode())


class ReleaseTests(TestCase):
    def package(self, **changes):
        files = {"extension/" + k: (release.SOURCE / v).read_bytes() for k, v in release.FILES.items()}
        files["extension.vsixmanifest"] = (
            f'<PackageManifest><Identity Publisher="hermes-labs-ai" Id="evidence-review" '
            f'Version="{VERSION}"/></PackageManifest>')
        files["[Content_Types].xml"] = "<Types/>"
        files.update(changes)
        buf = BytesIO()
        with ZipFile(buf, "w") as archive:
            for name, content in files.items():
                archive.writestr(name, content)
        buf.read_bytes = buf.getvalue
        return buf

    def test_package(self):
        self.assertEqual(len(release.check(self.package(), VERSION)), 64)
        for bad in ({"extra": "unexpected"}, {"extension/extension.js": "changed"},
                    {"extension.vsixmanifest": "<PackageManifest/>"}):
            with self.assertRaises(ValueError):
                release.check(self.package(**bad), VERSION)
        for version in ("1.2.3-beta", "../other", "999.999.999"):
            with self.assertRaises(ValueError):
                release.check(self.package(), version)

    @mock.patch.object(release, "urlopen")
    def test_requires_approved_hash(self, get):
        for approved in ("", "e" * 64):
            with self.assertRaises(ValueError):
                release.preflight("1.2.1", DIGEST, approved)
        get.assert_not_called()

    @mock.patch.object(release, "urlopen")
    def test_only_new_version_and_confirmed_404(self, get):
        for version in ("1.2.0", "1.1.0"):
            get.return_value = metadata()
            with self.assertRaises(ValueError):
                release.preflight(version, DIGEST, DIGEST)
        get.side_effect = [metadata(), BytesIO(b"{}")]
        with self.assertRaises(ValueError):
            release.preflight("1.2.1", DIGEST, DIGEST)
        for code in (403, 429, 503):
            get.side_effect = [metadata(), HTTPError(release.API, code, "", {}, None)]
            with self.assertRaises(HTTPError):
                release.preflight("1.2.1", DIGEST, DIGEST)
        get.side_effect = [metadata(), HTTPError(release.API, 404, "", {}, None)]
        release.preflight("1.2.1", DIGEST, DIGEST)

    def test_manual_main_only(self):
        workflow = (ROOT / ".github/workflows/publish-evidence-review-open-vsx.yml").read_text()
        events = workflow.split("\non:\n")[1].split("\npermissions:")[0]
        self.assertEqual([line for line in events.splitlines() if line.startswith("  ")
                          and not line.startswith("   ")], ["  workflow_dispatch:"])
        build, publish = workflow.split("\n  publish:\n")
        self.assertNotIn("id-token: write", build)
        for condition in ("github.ref == 'refs/heads/main'", "github.run_attempt == 1",
                          "inputs.approved_sha256 != ''", "environment: open-vsx-evidence-review",
                          "id-token: write", "--trusted-publishing"):
            self.assertIn(condition, publish)
        self.assertNotIn("secrets.", workflow)
        self.assertLess(publish.index("check.py"), publish.index("ovsx publish"))
