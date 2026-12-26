"""Usage: python bench_multi.py <luau> <baseline-bundle.lua>"""
from pathlib import Path
import subprocess
import sys
import tempfile

from build import ROOT, build

fixture = (ROOT / "test.luau").read_text(encoding="utf8")
setup = fixture.split("-- dropdown tests")[0]
benchmark = setup.split("-- theme tests")[0] + setup.split("-- window setup")[1] + """
local multi=section:AddDropdown("multi",{Title="multi",Multi=true,Values={}})
local function measure(size, count, repeats)
    local values, selection = {}, {}
    for i=1,size do values[i]="pet"..i end
    for i=1,count do selection[values[math.floor(i*size/count)]]=true end
    multi:SetValues(values)
    multi:SetValue(selection)
    assert(#multi:GetActiveValues()==count)
    local samples={}
    for i=1,7 do
        local start=os.clock()
        for j=1,repeats do multi:SetValue(selection) end
        samples[i]=(os.clock()-start)*1000/repeats
    end
    table.sort(samples)
    print(string.format("%d/%d selected: %.6f ms",count,size,samples[4]))
end
measure(20, 2, 5000)
measure(20, 20, 2000)
measure(10000, 1, 50)
measure(10000, 8, 50)
measure(10000, 10000, 3)
"""

if __name__ == "__main__":
    luau, baseline = sys.argv[1:]
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "bench.luau"
        for label, bundle in (("Before", Path(baseline).read_text(encoding="utf8")),
                              ("After", build())):
            print(label, "median per closed SetValue", flush=True)
            script.write_bytes(benchmark.replace("-- BUNDLE", bundle).encode())
            subprocess.run([luau, str(script)], check=True)
