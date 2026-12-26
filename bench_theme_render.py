"""Measure the first mock render step after a theme change. Pass luau and optional baseline revision."""
import subprocess
import sys

from build import ROOT, build
from test import fixture, run

setup = """
local active, calls = {}, 0
local runService = setmetatable({RenderStepped={}}, {__index=dummy})
function runService.RenderStepped:Connect(fn)
    active[fn] = true
    return {Disconnect=function() active[fn] = nil end}
end
local getService = game.GetService
function game:GetService(key)
    if key=="RunService" then return runService end
    return getService(self,key)
end
local function step(dt)
    for fn in active do
        calls += 1
        fn(dt)
    end
end
"""
prefix = fixture.split("-- dropdown tests")[0].replace("local Fluent, Save", setup + "local Fluent, Save")
cases = """
local function measure(first, last, iterations)
    for i=first,last do section:AddToggle("test"..i,{Title="test"}) end
    local n = #Creator.TransparencyMotors
    -- Keep a real tab hover animation running alongside every theme change.
    calls = 0
    local render, start = 0, os.clock()
    for i=1,iterations do
        tab.SetTransparency(i%2==1 and 0.89 or 1)
        Fluent:SetTheme(i%2==1 and "Light" or "Dark")
        local t = os.clock()
        step(1/15)
        render += os.clock()-t
        assert(next(active))
    end
    print(n, "motors, callbacks/change", calls/iterations,
        "mock render us", render*1e6/iterations, "theme + render us", (os.clock()-start)*1e6/iterations)
    if check then assert(calls == iterations) end
    for _=1,30 do step(1/15) end
    assert(not next(active))
end
measure(1,56,500)
measure(57,1000,100)

local frame
for obj, tags in Creator.Registry do
    if tags.BackgroundTransparency == "ElementTransparency" and obj.MouseEnter.fn then
        frame = obj
        break
    end
end
assert(frame)
frame.MouseEnter:fire()
step(1/60)
assert(frame.BackgroundTransparency ~= Creator.GetThemeProperty("ElementTransparency"))
Fluent:SetTheme("Light")
local base = Creator.GetThemeProperty("ElementTransparency")
assert(frame.BackgroundTransparency == base)
if check then
    assert(not next(active))
    for _, motor in Creator.TransparencyMotors do assert(motor:getValue() == base) end
end
step(1/15)
assert(frame.BackgroundTransparency == base and not next(active))
frame.MouseEnter:fire()
for _=1,30 do step(1/15) end
assert(frame.BackgroundTransparency == base - Creator.GetThemeProperty("HoverChange"))
frame.MouseLeave:fire()
Fluent:SetTheme("Rose")
Fluent:SetTheme("Dark")
step(1/15)
assert(frame.BackgroundTransparency == Creator.GetThemeProperty("ElementTransparency"))
if check then
    -- No intervening frame between the theme change and the new hover.
    for _, theme in {"Aqua", "Rose", "Darker", "Light", "Dark"} do
        Fluent:SetTheme(theme)
        local start = Creator.GetThemeProperty("ElementTransparency")
        local goal = start - Creator.GetThemeProperty("HoverChange")
        assert(frame.BackgroundTransparency == start and not next(active))
        frame.MouseEnter:fire()
        step(1/60)
        assert(frame.BackgroundTransparency < start and frame.BackgroundTransparency > goal)
    end
end
frame.MouseEnter:fire()
Fluent:Destroy()
assert(not next(active))
"""

if __name__ == "__main__":
    if len(sys.argv) > 2:
        baseline = subprocess.check_output(["git", "show", sys.argv[2]+":bundle.lua"], cwd=ROOT).decode()
        print("Baseline", flush=True)
        run(baseline, prefix + "local check=false\n" + cases)
    print("Current", flush=True)
    run(build(), prefix + "local check=true\n" + cases)
