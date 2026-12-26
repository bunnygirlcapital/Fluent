"""Usage: python bench_scroll.py <luau> [baseline git revision, default 6c3fe5f]."""
import subprocess
import sys

from build import ROOT, build
from test import fixture, run

benchmark = fixture.split("-- dropdown tests")[0] + """
local values = {}
for i = 1, 100000 do values[i] = "pet["..i.."]" end
dd:SetValues(values)
dd:Open()
local scroll = dd.Buttons[1].Button.Parent
local changed = scroll:GetPropertyChangedSignal("CanvasPosition")
local refreshes = 0
for _, row in ipairs(dd.Buttons) do
    local refresh = row.Refresh
    row.Refresh = function(self, hover)
        refreshes += 1
        refresh(self, hover)
    end
end

for _, stride in ipairs({1, 3, 15}) do
    local samples = {}
    local count
    for round = 1, 6 do
        scroll.CanvasPosition = Vector2.new()
        changed:fire()
        refreshes = 0
        local start = os.clock()
        for step = 1, 6000 do
            scroll.CanvasPosition = Vector2.new(0, (1 + stride * step) * 35)
            changed:fire()
        end
        samples[round] = (os.clock() - start) * 1000
        assert(not count or refreshes == count)
        count = refreshes
        for slot = 1, 14 do
            assert(dd.Buttons[slot].Value == values[6000 * stride + slot])
        end
    end
    table.remove(samples, 1) -- warmup
    table.sort(samples)
    print(string.format("stride %2d: %5d refreshes, %7.3f ms", stride, count, samples[3]))
end
"""

if __name__ == "__main__":
    revision = sys.argv[2] if len(sys.argv) > 2 else "6c3fe5f"
    baseline = subprocess.check_output(["git", "show", revision + ":bundle.lua"], cwd=ROOT)
    print("Before", revision, "(100k labels, 6000 steps, median of 5)", flush=True)
    run(baseline.decode(), benchmark)
    print("After", flush=True)
    run(build(), benchmark)
