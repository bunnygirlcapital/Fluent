"""Run the bundle smoke test and optionally compare an upstream checkout."""
from pathlib import Path
import subprocess
import sys
import tempfile
from build import ROOT, build

fixture = (ROOT / "test.luau").read_text()


def run(bundle, test):
    instrumented = bundle.replace(
        "return require(root), SaveManager(), InterfaceManager()",
        "return require(root), SaveManager(), InterfaceManager(), require(root.Creator)"
    )
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "test.luau"
        path.write_bytes(test.replace("-- BUNDLE", instrumented).encode())
        subprocess.run([sys.argv[1] if len(sys.argv) > 1 else "luau", str(path)], check=True)


if __name__ == "__main__":
    bundle = build()
    assert bundle == (ROOT / "bundle.lua").read_text(encoding="utf8"), "Run build.py first"
    run(bundle, fixture)
    if len(sys.argv) > 2:
        benchmark = fixture.split("-- theme tests")[0] + fixture.split("-- window setup")[1].split("-- dropdown tests")[0] + """
    local list={}
    for i=1,1000 do list[i]="pet"..i end
    local visits=0
    local old=Creator.GetThemeProperty
    Creator.GetThemeProperty=function(key) visits+=1 return old(key) end
    local n=created
    dd:SetValues(list)
    dd:Open()
    print("first open: instances, theme lookups",created-n,visits)
    visits=0
    n=created
    dd:SetValue(list[12])
    print("selection: instances, theme lookups",created-n,visits)
    """
        print("Upstream", flush=True)
        run(build(Path(sys.argv[2])), benchmark)
        print("Fork", flush=True)
        run(bundle, benchmark)
