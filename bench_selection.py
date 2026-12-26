"""Usage: python bench_selection.py <luau> <baseline checkout> (e.g. 40f71ee)."""
from pathlib import Path
import sys

from build import build
from test import fixture, run

benchmark = fixture.split("-- dropdown tests")[0] + """
local function measure(name, count, fn)
    for i=1,20 do fn(i) end
    local samples={}
    for round=1,5 do
        local start=os.clock()
        for i=1,count do fn(i) end
        samples[round]=(os.clock()-start)*1e6/count
    end
    table.sort(samples)
    print(string.format("  %-16s %9.3f us/op", name, samples[3]))
end

for _,size in ipairs({8,10000}) do
    local values={}
    for i=1,size do values[i]="pet["..i.."]" end
    dd:SetValues(values)
    dd:Open()
    lastSearch.Text="PET["
    lastSearch:GetPropertyChangedSignal("Text"):fire()
    assert(dd.Buttons[2].Value==values[2])
    print(size, "values, active search, median of 5 batches")
    local count=size==8 and 10000 or 200
    measure("SetValue first", count, function(i) dd:SetValue(values[1+i%2]) end)
    assert(dd.Value==values[1] and dd.Buttons[1].Button.Selector.Visible)
    measure("SetValue last", count, function(i) dd:SetValue(values[size-i%2]) end)
    assert(dd.Value==values[size])
    measure("SetValue nil", count, function() dd:SetValue(nil) end)
    assert(dd.Value==nil)
    measure("click", 10000, function(i) dd.Buttons[1+i%2].Button.Activated:fire() end)
    assert(dd.Value==values[1])
    dd:Close()
end
"""

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    print("Before", flush=True)
    run(build(Path(sys.argv[2])), benchmark)
    print("After", flush=True)
    run(build(), benchmark)
