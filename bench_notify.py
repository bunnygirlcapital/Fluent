"""Run python bench_notify.py [luau] [optional baseline checkout, e.g. 4993264]."""
from pathlib import Path
import sys

from build import build
from test import fixture, run

# Use the real Flipper motors with deterministic frame dispatch and controlled timers.
setup = """
local listeners = {}
local render = {}
function render:Connect(callback)
    local connection = {}
    listeners[connection] = callback
    function connection:Disconnect()
        listeners[self] = nil
    end
    return connection
end
local getService = game.GetService
function game:GetService(name)
    if name == "RunService" then
        return setmetatable({RenderStepped=render}, {__index=dummy})
    end
    return getService(self, name)
end
local function advance(fps, frames)
    local calls = 0
    for _ = 1, frames do
        for _, callback in listeners do
            calls += 1
            callback(1/fps)
        end
    end
    return calls
end
"""
prefix = fixture.split("-- dropdown tests")[0].replace("local Fluent, Save", setup + "local Fluent, Save")
cases = """
advance(60, 120)
assert(next(listeners) == nil)
local function notify(duration)
    return Fluent:Notify({Title="test", Content="hi", Duration=duration})
end
for _, fps in {60, 15} do
    local single
    for _, count in {1, 2, 20} do
        local last
        for i = 1, count do
            if last then last.Holder:Destroy() end
            last = notify()
        end
        local calls = advance(fps, 120)
        print("fps", fps, "notifications", count, "callbacks", calls)
        single = single or calls
        assert(single > 0 and next(listeners) == nil)
        if check then assert(calls == single) end
        last.Holder:Destroy()
    end
end

-- Dispatch the exit animation during Close's wait before the holder is destroyed.
local exitCalls = 0
function task.wait(seconds)
    exitCalls += advance(60, math.round(seconds * 60))
end
local normal = notify()
advance(60, 120)
normal.AcrylicPaint.Model = Instance.new("Model")
Fluent.UseAcrylic = true
normal:Close()
normal:Close()
Fluent.UseAcrylic = false
assert(normal.AcrylicPaint.Model.dead)
local tail = advance(60, 120)
print("ordinary close callbacks during wait", exitCalls, "after cleanup", tail)
assert(normal.Closed and normal.Holder.dead and exitCalls > 0)
if check then assert(tail == 0) end

local delayed
function task.delay(_, callback) delayed = callback end
local timed = notify(2)
advance(60, 120)
timed.AcrylicPaint.Model = Instance.new("Model")
timed.Holder:Destroy()
if check then assert(timed.AcrylicPaint.Model.dead) end
exitCalls = 0
delayed()
local late = exitCalls + advance(60, 120)
print("delayed close after destruction", late)
if check then assert(late == 0) end
timed:Open()
local reopened = advance(60, 120)
print("open after destruction", reopened)
if check then assert(reopened == 0) end

local pending = notify(2)
assert(next(listeners))
Fluent:Destroy()
exitCalls = 0
delayed()
local unloaded = exitCalls + advance(60, 120)
print("unload with pending timer", unloaded)
assert(Fluent.Unloaded and unloaded == 0)
"""

if __name__ == "__main__":
    if len(sys.argv) > 2:
        print("Baseline", flush=True)
        run(build(Path(sys.argv[2])), prefix + "local check = false\n" + cases)
    print("Current", flush=True)
    run(build(), prefix + "local check = true\n" + cases)
