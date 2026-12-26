"""python bench_toggle.py [luau] [baseline git revision, e.g. 6c3fe5f]"""
import subprocess
import sys

from build import ROOT, build
from test import fixture, run

setup = """
local creates, plays, tags = 0, 0, 0
local circle, slider, border
local service = {}
function service:Create(object, info, goals)
    creates += 1
    if goals.Position then circle = object else slider = object end
    return {Play=function()
        plays += 1
        for key, value in goals do object[key] = value end
    end}
end
local getService = game.GetService
function game:GetService(name)
    if name == "TweenService" then return service end
    return getService(self, name)
end
function UDim2.new(xs, xo, ys, yo)
    return {X={Scale=xs, Offset=xo}, Y={Scale=ys, Offset=yo}}
end
"""
prefix = fixture.split("-- dropdown tests")[0].replace("local Fluent, Save", setup + "local Fluent, Save")
cases = """
local override = Creator.OverrideTag
function Creator.OverrideTag(object, properties)
    tags += 1
    if properties.Color then border = object end
    return override(object, properties)
end
local function reset()
    creates, plays, tags = 0, 0, 0
end
local function verify(transitions, calls)
    local expected = 2 * (optimized and transitions or calls)
    assert(creates == expected and plays == expected and tags == expected)
end
reset()
local toggle = section:AddToggle("toggle", {Title="test", Default=true})
verify(1, 1)
local function checkVisual(on)
    assert(circle.Position.X.Offset == (on and 19 or 2))
    assert(circle.ImageTransparency == (on and 0 or 0.5))
    assert(slider.BackgroundTransparency == (on and 0 or 1))
    assert(Creator.Registry[circle].ImageColor3 == (on and "ToggleToggled" or "ToggleSlider"))
    assert(Creator.Registry[border].Color == (on and "Accent" or "ToggleSlider"))
end
checkVisual(true)
local events = {}
toggle:OnChanged(function(value) table.insert(events, "changed "..tostring(value)) end)
toggle.Callback = function(value)
    table.insert(events, "callback "..tostring(value))
    if value then toggle:SetValue(nil) end
end
reset()
toggle:SetValue(0)
toggle:SetValue(false)
verify(1, 3)
assert(table.concat(events, ",") ==
    "changed true,callback true,callback false,changed false,changed false,callback false,changed false")
checkVisual(false)
toggle.Callback, toggle.Changed = nil, nil
for _, on in {false, true} do
    toggle:SetValue(on)
    circle.ImageColor3, border.Color = "stale", "stale"
    Fluent:SetTheme(on and "Dark" or "Light")
    assert(circle.ImageColor3 ~= "stale" and border.Color ~= "stale")
    reset()
    toggle:SetValue(on)
    verify(0, 1)
    checkVisual(on)
end
reset()
local off = section:AddToggle("off", {Title="off"})
verify(0, 1)
assert(off.Value == false)
local callbacks, changes = 0, 0
toggle.Callback = function() callbacks += 1 end
toggle:OnChanged(function() changes += 1 end)
local function bench(name, count, interval)
    toggle:SetValue(false)
    callbacks, changes = 0, 0
    reset()
    local value = false
    local start = os.clock()
    for i = 1, count do
        if i % interval == 0 then value = not value end
        toggle:SetValue(value)
    end
    local elapsed = (os.clock() - start) * 1000
    print(string.format("%s %d calls: %d creates, %d plays, %d tags, %.3f ms",
        name, count, creates, plays, tags, elapsed))
    verify(math.floor(count / interval), count)
    assert(callbacks == count and changes == count)
end
bench("changed", 1000, 1)
bench("same", 1000, 1001)
bench("mixed", 1000, 10)
bench("stress", 100000, 100001)
"""

if __name__ == "__main__":
    if len(sys.argv) > 2:
        print("Baseline", sys.argv[2], flush=True)
        baseline = subprocess.check_output(["git", "show", sys.argv[2] + ":bundle.lua"], cwd=ROOT)
        run(baseline.decode(), prefix + "local optimized = false\n" + cases)
    print("Working tree", flush=True)
    run(build(), prefix + "local optimized = true\n" + cases)
