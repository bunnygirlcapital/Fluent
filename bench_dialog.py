"""Run python bench_dialog.py [luau] [optional baseline checkout, e.g. 6c3fe5f]."""
from pathlib import Path
import sys

from build import build
from test import fixture, run

prefix = fixture.split("-- dropdown tests")[0]
cases = """
-- The mock does not simulate descendant destruction or engine connection counts.
local function countSignals()
    local count = 0
    for _ in Creator.Signals do count += 1 end
    return count
end
local baseline = countSignals()
local new = Instance.new
local buttons, tint
Instance.new = function(kind)
    local object = new(kind)
    if kind == "Frame" then
        function object:GetChildren() return {} end
    elseif kind == "TextButton" then
        if not tint then
            tint = object
        else
            object.MouseButton1Click = signal()
            object.MouseButton1Down = signal()
            object.MouseButton1Up = signal()
            table.insert(buttons, object)
        end
    end
    return object
end
local cancels, confirms = 0, 0
local function open()
    buttons, tint = {}, nil
    win:Dialog({Title="Test", Content="Continue?", Buttons={
        {Title="Confirm", Callback=function() confirms += 1 Fluent:Destroy() end},
        {Title="Cancel", Callback=function() cancels += 1 end},
    }})
    assert(Fluent.DialogOpen and #buttons == 2)
    for _, button in buttons do
        assert(button.MouseEnter.fn and button.MouseLeave.fn)
        assert(button.MouseButton1Down.fn and button.MouseButton1Up.fn)
        button.MouseEnter:fire()
        button.MouseButton1Down:fire()
        button.MouseButton1Up:fire()
        button.MouseLeave:fire()
    end
end
local function disconnected()
    for _, button in buttons do
        assert(not button.MouseEnter.fn and not button.MouseLeave.fn)
        assert(not button.MouseButton1Down.fn and not button.MouseButton1Up.fn)
        assert(not button.MouseButton1Click.fn)
        button.MouseButton1Click:fire()
    end
end
for i = 1, 1000 do
    open()
    buttons[2].MouseButton1Click:fire()
    assert(tint.dead and not Fluent.DialogOpen and cancels == i and confirms == 0)
    if i == 1 or i == 100 or i == 1000 then
        print("cancel cycles", i, "additional Creator.Signals entries", countSignals() - baseline)
    end
    if check then
        assert(countSignals() == baseline)
        disconnected()
    end
end
if check then
    open()
    tint:Destroy()
    assert(countSignals() == baseline)
    disconnected()
end
open()
if unloadOnClick then
    buttons[1].MouseButton1Click:fire()
    assert(confirms == 1 and not Fluent.DialogOpen)
else
    Fluent:Destroy()
    assert(confirms == 0)
end
assert(Fluent.Unloaded and not next(Creator.Signals))
disconnected()
assert(cancels == 1000)
"""

if __name__ == "__main__":
    if len(sys.argv) > 2:
        print("Baseline", flush=True)
        run(build(Path(sys.argv[2])), prefix + "local check, unloadOnClick = false, true\n" + cases)
    for click in ("true", "false"):
        print("Current, unload in callback:", click, flush=True)
        run(build(), prefix + f"local check, unloadOnClick = true, {click}\n" + cases)
