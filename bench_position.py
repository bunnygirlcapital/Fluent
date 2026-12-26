"""python bench_position.py [luau] [optional baseline checkout]"""
from pathlib import Path
import sys

from build import ROOT, build
from test import fixture, run

mock = """
local make = Instance.new
local trigger, active, calls = nil, 0, 0
function Instance.new(kind)
    local obj = make(kind)
    obj.MouseButton1Click = signal()
    local connect = obj.MouseButton1Click.Connect
    function obj.MouseButton1Click:Connect(fn)
        trigger = obj
        return connect(self,fn)
    end
    local position = obj:GetPropertyChangedSignal("AbsolutePosition")
    local listeners = {}
    function position:Connect(fn)
        local connection = {}
        listeners[connection] = fn
        active += 1
        function connection:Disconnect()
            if listeners[self] then active -= 1 end
            listeners[self] = nil
        end
        return connection
    end
    function position:fire()
        for _,fn in listeners do
            calls += 1
            fn()
        end
    end
    return obj
end
"""
setup = fixture.split("local dd=section:AddDropdown")[0].replace(
    "local Fluent, Save", mock + "local Fluent, Save"
)
benchmark = """
local menus, buttons, signals = {}, {}, {}
for i=1,18 do
    trigger = nil
    menus[i] = section:AddDropdown("d"..i,{Title="menu",Values={"a","b"},Searchable=i==1})
    buttons[i] = assert(trigger)
    signals[i] = trigger:GetPropertyChangedSignal("AbsolutePosition")
end
local moves = 10000
local function measure(label, expected)
    calls = 0
    local start = os.clock()
    for i=1,moves do
        for j,button in buttons do
            button.AbsolutePosition.X = i%1200
            signals[j]:fire()
        end
    end
    local elapsed = os.clock()-start
    -- Illustrative slower CPU, one move/frame. Includes mock dispatch, excludes rendering.
    print(string.format("%s: %d callbacks, %.3f ms, 10x CPU cost proxy %.4f ms/frame",
        label,calls,elapsed*1000,elapsed*10000/moves))
    if expected then assert(calls==expected) end
end
local dd, canvas = menus[1], Fluent.OpenFrames[1]
measure("closed",if baseline then nil else 0)
dd:Open()
dd:Open()
measure("one open",if baseline then nil else moves)
dd:Close()
measure("closed again",if baseline then nil else 0)
"""
checks = """
local function move(x,y)
    buttons[1].AbsolutePosition = Vector2.new(x,y)
    signals[1]:fire()
end
local function at(x,y)
    assert(canvas.Position.X.Offset==x and canvas.Position.Y.Offset==y)
end
assert(active==0)
move(100,200)
dd:Open()
at(99,195)
move(-10,-20)
at(0,0)
move(1500,1200)
at(1200-canvas.Size.X.Offset,900-canvas.Size.Y.Offset-40)
move(300,400)
at(299,395)
dd:Close()
dd:Close()
move(600,500)
at(299,395)
dd:Open()
at(599,495)
assert(active==1)
dd:Destroy()
dd:Open()
assert(active==0)
menus[2]:Open()
assert(active==1)
Fluent:Destroy()
menus[3]:Open()
assert(Fluent.Unloaded and active==0 and not next(Creator.Signals))
calls = 0
for _,s in signals do s:fire() end
assert(calls==0)
print("PASS clamping, close, reopen, destroy and unload")
"""

if __name__ == "__main__":
    if len(sys.argv) > 2:
        print("Baseline", flush=True)
        run(build(Path(sys.argv[2])), setup + "local baseline = true\n" + benchmark)
    print("Current", flush=True)
    run(build(ROOT), setup + "local baseline = false\n" + benchmark + checks)
