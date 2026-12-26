"""python bench_retained.py [luau executable] [baseline checkout]

Compare collected closed-dropdown heap to idle with the same labels and
warmed row pool. Pass a checkout of 6c3fe5f to reproduce the original leak.
"""
from pathlib import Path
import subprocess
import sys
import tempfile

from bench_search import setup
from build import ROOT, build

bench = r"""
local function search(q)
    lastSearch.Text=q
    lastSearch:GetPropertyChangedSignal("Text"):fire()
end

local function heap()
    collectgarbage("collect")
    return gcinfo()
end

for _,n in ipairs({32,100000}) do
    local items=table.create(n)
    for i=1,n do items[i]="label["..i.."]" end
    dd:SetValues(items)
    for _,q in ipairs({"label", "label[1]", "label[0]"}) do
        search("")
        dd:Open()
        local row=dd.Buttons[1]
        local scroll=row.Button.Parent
        local function check(count)
            assert(scroll.CanvasSize.Y.Offset==math.max(0,count*35-3))
            assert(row.Button.Visible==(count>0))
            if count>0 then assert(row.Value==items[1]) end
        end
        check(n)
        dd:Close()
        local idle=heap()
        dd:Open()
        search("label")
        check(n)
        if q~="label" then search(q) end
        check(if q=="label" then n elseif q=="label[1]" then 1 else 0)
        dd:Close()
        local retained=heap()-idle
        print(string.format("%6d %-10s retained %d KiB",n,q,retained))
        if current then assert(retained<64,"closed search retained a large buffer") end

        -- Reopen with the same search text after an in-place edit.
        local original=items[1]
        items[1]="changed "..q
        dd:Open()
        assert(lastSearch.Text==q and dd.Values==items)
        check(if q=="label" then n else 1)
        search(q.."!")
        check(0)
        search("")
        check(n)
        dd:Close()
        items[1]=original
    end
end
print("PASS")
"""


def run(root, current):
    print("Current" if current else "Baseline", flush=True)
    script = setup.replace("-- BUNDLE", build(root)) + f"local current={str(current).lower()}\n" + bench
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "retained.luau"
        path.write_bytes(script.encode())
        subprocess.run([sys.argv[1] if len(sys.argv) > 1 else "luau", str(path)], check=True)


if __name__ == "__main__":
    if len(sys.argv) > 2:
        run(Path(sys.argv[2]), False)
    run(ROOT, True)
