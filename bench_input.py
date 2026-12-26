"""Run with python bench_input.py [luau] [optional baseline checkout]."""
from pathlib import Path
import subprocess
import sys
import tempfile

from build import ROOT, build

fixture = (ROOT / "test.luau").read_text().split("-- dropdown tests")[0]
mock = """
local types = {MouseButton1="button", MouseMovement="move", Touch="touch", Keyboard="key"}
Enum = setmetatable({UserInputType=types}, {__index=dummy})

local function event()
    local listeners = {}
    local s = {active=0, calls=0}
    function s:Connect(fn)
        local c = {fn=fn}
        table.insert(listeners,c)
        s.active += 1
        function c:Disconnect()
            if self.fn then s.active -= 1 end
            self.fn = nil
        end
        return c
    end
    function s:fire(input)
        -- Listeners added during dispatch start with the next event.
        for i=1,#listeners do
            local fn = listeners[i].fn
            if fn then self.calls += 1 fn(input) end
        end
    end
    return s
end
local began, changed, ended = event(), event(), event()
local uis = setmetatable({InputBegan=began, InputChanged=changed, InputEnded=ended}, {__index=dummy})
local getService = game.GetService
function game:GetService(key)
    if key=="UserInputService" then return uis end
    return getService(self,key)
end
local make, objects = Instance.new, {}
function Instance.new(kind)
    local obj = make(kind)
    obj.InputBegan, obj.InputEnded, obj.MouseButton1Click = event(), event(), signal()
    table.insert(objects,obj)
    return obj
end
"""
fixture = fixture.replace("local Fluent, Save", mock + "local Fluent, Save")
benchmark = """
local function count(t)
    local n=0
    for _ in t do n+=1 end
    return n
end
local trigger
for _,obj in objects do
    if obj.MouseButton1Click.fn then trigger=obj end
end
section:AddKeybind("menu",{Title="Menu",Default="LeftControl"})
local sliders, dots = {}, {}
for i=1,12 do
    local first=#objects+1
    sliders[i]=section:AddSlider("s"..i,{Title="slider",Default=5,Min=0,Max=10,Rounding=0})
    for j=first,#objects do
        local obj=objects[j]
        if obj.ClassName=="ImageLabel" and obj.InputBegan.active>0 then dots[i]=obj end
    end
end
for i=2,18 do section:AddDropdown("d"..i,{Title="dropdown",Values={}}) end
for i=1,37 do section:AddToggle("t"..i,{Title="toggle"}) end
for i=1,36 do section:AddButton({Title="button",Callback=function() end}) end
print("Idle InputBegan / InputChanged",began.active,changed.active)
for _,ev in {began,changed} do
    local input={}
    local start=os.clock()
    for i=1,100000 do ev:fire(input) end
    print("callbacks / seconds",ev.calls,os.clock()-start)
end
"""
checks = """
local idle=count(Creator.Signals)
local function check(b,c,e)
    assert(began.active==2+b and changed.active==1+c and ended.active==1+e)
    -- Each open dropdown tracks both outside clicks and trigger movement.
    assert(count(Creator.Signals)==idle+2*b+c+e)
end
local function pointer(kind,x)
    return {UserInputType=kind,Position=Vector2.new(x,0)}
end
local mouse=pointer(types.MouseButton1,100)
local touch=pointer(types.Touch,75)
local other=pointer(types.Touch,20)
check(0,0,0)
-- Opening from an earlier listener must not consume the same press.
local opener=began:Connect(function() dd:Open() end)
began:fire(mouse)
opener:Disconnect()
assert(dd.Opened)
check(1,0,0)
began:fire(mouse)
assert(not dd.Opened)
check(0,0,0)
for i=1,10 do
    began:fire(mouse)
    trigger.MouseButton1Click:fire()
    dd:Open()
    check(1,0,0)
    began:fire(pointer(types.Touch,0))
    began:fire(pointer(types.Keyboard,100))
    assert(dd.Opened)
    began:fire(if i%2==0 then touch else mouse)
    assert(not dd.Opened)
    dd:Close()
    check(0,0,0)
end
local second=Fluent.Options.d2
dd:Open()
second:Open()
check(2,0,0)
began:fire(mouse)
assert(not dd.Opened and not second.Opened)
check(0,0,0)
dd:Open()
dd:Destroy()
dd:Open()
check(0,0,0)

local dot, slider=dots[1], sliders[1]
dot.Parent.AbsoluteSize=Vector2.new(100,10)
dot.InputBegan:fire(mouse)
dot.InputBegan:fire(touch)
check(0,1,1)
changed:fire(touch)
assert(slider.Value==5)
changed:fire(pointer(types.MouseMovement,40))
assert(slider.Value==4)
ended:fire(pointer(types.MouseButton1,90))
check(0,0,0)
changed:fire(pointer(types.MouseMovement,90))
assert(slider.Value==4)
dot.InputBegan:fire(touch)
changed:fire(other)
changed:fire(pointer(types.MouseMovement,90))
ended:fire(other)
assert(slider.Value==4)
check(0,1,1)
changed:fire(touch)
assert(slider.Value==7)
dot.InputEnded:fire(touch)
ended:fire(touch)
check(0,0,0)
dot.InputBegan:fire(mouse)
slider:Destroy()
idle-=2 -- The dot's local begin/end listeners were removed too.
check(0,0,0)
second:Open()
dots[2].InputBegan:fire(touch)
check(1,1,1)
Fluent:Destroy()
assert(began.active==0 and changed.active==0 and ended.active==0 and not next(Creator.Signals))
print("PASS input lifecycle")
"""


def run(root, tests):
    bundle = build(root).replace(
        "return require(root), SaveManager(), InterfaceManager()",
        "return require(root), SaveManager(), InterfaceManager(), require(root.Creator)",
    )
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "input.luau"
        path.write_text(fixture.replace("-- BUNDLE", bundle) + benchmark + tests, encoding="utf8")
        subprocess.run([sys.argv[1] if len(sys.argv)>1 else "luau", str(path)], check=True)


if len(sys.argv)>2:
    print("Baseline", flush=True)
    run(Path(sys.argv[2]), "")
print("Current", flush=True)
run(ROOT, checks)
