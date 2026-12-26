"""Usage: python bench_search_display.py [luau executable] [baseline checkout]

Luau CLI medians of seven warmed sequences. Full includes typing and clearing.
Extensions exclude the first selective character and clear. No engine rendering.
"""
from pathlib import Path
import subprocess
import sys
import tempfile

from build import ROOT, build

fixture = (ROOT / "test.luau").read_text(encoding="utf8")
setup = fixture.split("-- theme tests")[0] + fixture.split("-- window setup")[1].split("local dd=")[0]
bench = r"""
local word = "zebra striped ox"
assert(#word == 16)
local function measure(n, multi)
    local values = table.create(n)
    for i = 1, n do
        values[i] = (i % 1000 == 1 and word or "common pet") .. i
    end
    local selected = values[1]
    local dd = section:AddDropdown("pets", {
        Title="pets", Values=values, Searchable=true, Multi=multi, Default=selected,
    })
    local signal = lastSearch:GetPropertyChangedSignal("Text")
    local function search(q)
        lastSearch.Text = q
        signal:fire()
    end

    local displays, display = 0, dd.Display
    function dd:Display()
        displays += 1
        display(self)
    end
    dd:SetValues(values)
    assert(displays == 1)
    dd:Open()
    local scroll = dd.Buttons[1].Button.Parent
    local function check(q, count, stride)
        local before = displays
        search(q)
        if optimized then assert(displays == before, "search refreshed selection summary") end
        assert(scroll.CanvasSize.Y.Offset == math.max(0, count * 35 - 3))
        if multi then
            assert(dd.Value[selected] and #dd:GetActiveValues() == 1)
        else
            assert(dd.Value == selected)
        end
        for i, row in ipairs(dd.Buttons) do
            assert(row.Button.Visible == (i <= count))
            if i <= count then
                assert(row.Value == values[1 + (i - 1) * stride])
                assert(row.Button.Selector.Visible == (i == 1))
            end
        end
    end
    local queries = {}
    for i = 1, #word do
        queries[i] = string.sub(word, 1, i)
        check(queries[i], math.ceil(n / 1000), 1000)
    end
    check(word .. "!", 0, 1)
    check("", n, 1)
    dd.Display = display

    for _, first in ipairs({1, 2}) do
        local samples = {}
        local repeats = n == 32 and 100 or 1
        for run = 0, 7 do
            local elapsed = 0
            for rep = 1, repeats do
                if first == 2 then search(queries[1]) end
                local start = os.clock()
                for i = first, #queries do search(queries[i]) end
                if first == 1 then search("") end
                elapsed += os.clock() - start
                if first == 2 then search("") end
            end
            if run > 0 then samples[run] = elapsed * 1000 / repeats end
        end
        table.sort(samples)
        print(string.format("%6d %-6s %-10s %.3f ms", n, multi and "multi" or "single",
            first == 1 and "full" or "extensions", samples[4]))
    end
    dd:Destroy()
end
for _, n in ipairs({32, 100000}) do
    measure(n, false)
    measure(n, true)
end
print("PASS")
"""


def run(root, optimized):
    print("Current" if optimized else "Baseline", flush=True)
    script = setup.replace("-- BUNDLE", build(root)) + f"local optimized={str(optimized).lower()}\n" + bench
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "search_display.luau"
        path.write_bytes(script.encode())
        subprocess.run([sys.argv[1] if len(sys.argv) > 1 else "luau", str(path)], check=True)


if __name__ == "__main__":
    if len(sys.argv) > 2:
        run(Path(sys.argv[2]), False)
    run(ROOT, True)
