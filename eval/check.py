"""Run two original Go regression tests through temporary, read-only Go overlays."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
GO = "870fd45d86fdc105a61a8b5e862d97ea866bacac"
CASES = [
    ("callbacks", "ibc_middleware.go", "callback", "TestReviewTimeoutDecoder",
     "packetData, err := im.app.UnmarshalPacketData(payload)",
     "return nil", "return err", "optional decoder failed"),
    ("transfer", "ibc_module.go", "ack", "TestReviewAckRoundTrip",
     "bz := types.ModuleCdc.MustMarshalJSON(&ack)",
     "if !bytes.Equal(bz, acknowledgement) {", "if false && !bytes.Equal(bz, acknowledgement) {",
     "expected byte mismatch"),
]


def check(go):
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=go, text=True).strip() != GO:
        raise SystemExit("Expected the pinned ibc-go v11.3.0 commit")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=go):
        raise SystemExit("Use a clean checkout")
    for app, filename, probe, test, marker, old, new, diagnostic in CASES:
        package = Path("modules/apps") / app / "v2"
        source = go / package / filename
        code = source.read_text()
        start = code.index(marker, code.index("func (im *IBCMiddleware) OnTimeoutPacket(")
                           if app == "callbacks" else code.index("func (im IBCModule) OnAcknowledgementPacket("))
        index = code.index(old, start)
        with tempfile.TemporaryDirectory() as tmp:
            overlay = Path(tmp) / "overlay.json"
            replace = {str(go / package / "review_test.go"): str(ROOT / "witnesses" / (probe + "_test.go"))}
            for mutated in (False, True):
                if mutated:
                    mutant = Path(tmp) / filename
                    mutant.write_text(code[:index] + new + code[index + len(old):])
                    replace[str(source)] = str(mutant)
                overlay.write_text(json.dumps({"Replace": replace}))
                result = subprocess.run(["go", "test", "-mod=readonly", "-count=1", "-overlay", str(overlay),
                                         "-run", "^" + test + "$", "-v", "./" + str(package)],
                                        cwd=go, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                expected = ("--- FAIL: " if mutated else "--- PASS: ") + test
                if (expected not in result.stdout or bool(result.returncode) != mutated
                        or (mutated and diagnostic not in result.stdout)):
                    raise SystemExit(result.stdout)
                print(test, "mutation detected" if mutated else "release passed", flush=True)


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
