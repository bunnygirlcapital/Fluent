"""Usage: python bench_empty.py <luau> <baseline-bundle.lua> (e.g. from 4993264)."""
from pathlib import Path
import sys

from build import build
from test import fixture, run

benchmark = fixture.split("-- dropdown tests")[0] + """
local function measure(size)
    local values = {}
    for i=1,size do values[i]="pet["..i.."]" end

    -- Capture the display label from the fixture without changing the bundle.
    local new, labels = Instance.new, {}
    Instance.new = function(kind)
        local obj = new(kind)
        if kind=="TextLabel" then table.insert(labels, obj) end
        return obj
    end
    local calls, changes, callbackValue, changedValue = 0, 0
    local multi = section:AddDropdown("multi", {
        Title="multi", Multi=true, Searchable=true, Values=values,
        Callback=function(v) calls+=1 callbackValue=v end,
    })
    Instance.new = new
    local display
    for _,label in ipairs(labels) do
        if label.Text=="--" then display=label end
    end
    assert(display)
    multi:OnChanged(function(v) changes+=1 changedValue=v end)
    local function check(expected, count)
        assert(display.Text==expected)
        assert(calls==count and changes==count+1)
        assert(changedValue==multi.Value and (count==0 or callbackValue==multi.Value))
    end
    check("--", 0)
    multi:SetValue({[values[size]]=true, [values[1]]=true})
    check(values[1]..", "..values[size], 1)
    multi:SetValues(values)
    check(values[1]..", "..values[size], 1)
    multi:SetValue({})
    check("--", 2)
    assert(next(multi.Value)==nil and not multi.Opened)

    local samples = {}
    -- Calibrate each bundle so even the fast path gets long enough batches.
    local repeats = 16
    while true do
        local start=os.clock()
        for i=1,repeats do multi:SetValues(values) end
        if os.clock()-start >= 0.03 then break end
        repeats *= 2
    end
    for round=1,7 do
        local start=os.clock()
        for i=1,repeats do multi:SetValues(values) end
        samples[round]=(os.clock()-start)*1e6/repeats
    end
    table.sort(samples)
    check("--", 2)
    print(string.format("%d values: %.3f us/op", size, samples[4]))

    multi:Open()
    lastSearch.Text=string.upper(values[size])
    lastSearch:GetPropertyChangedSignal("Text"):fire()
    local row=multi.Buttons[1]
    assert(row.Value==values[size] and row.Button.Visible)
    row.Button.Activated:fire()
    check(values[size], 3)
    assert(row.Button.Selector.Visible)
    row.Button.Activated:fire()
    check("--", 4)
    assert(next(multi.Value)==nil and not row.Button.Selector.Visible)
    multi:SetValues(values)
    assert(row.Value==values[size] and row.Button.Visible)
    check("--", 4)
    multi:Destroy()
end
measure(20)
measure(100000)
"""

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    for label, bundle in (("Before", Path(sys.argv[2]).read_text(encoding="utf8")),
                          ("After", build())):
        print(label, "closed SetValues, empty selection, median of 7 batches", flush=True)
        run(bundle, benchmark)
