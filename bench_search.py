"""Usage: python bench_search.py [luau executable] [baseline checkout].

Median of seven warmed typing sequences including clear. Report the worst
individual event against an 8 ms slice of a frame. CLI timings exclude Roblox
layout and rendering, so regression assertions use results and candidate counts.
"""
from pathlib import Path
import subprocess
import sys
import tempfile

from build import ROOT, build

fixture = (ROOT / "test.luau").read_text()
setup = fixture.split("-- theme tests")[0] + fixture.split("-- window setup")[1].split("-- dropdown tests")[0]
bench = r"""
local function search(q)
    lastSearch.Text=q
    lastSearch:GetPropertyChangedSignal("Text"):fire()
end

local values={"cat","DOG","dog[1]","dog[1]","dog[2]"}
dd:SetValues(values)
dd:Open()
local scroll=dd.Buttons[1].Button.Parent
local function check(...)
    local expected={...}
    assert(scroll.CanvasSize.Y.Offset==math.max(0,#expected*35-3), lastSearch.Text)
    for i,row in ipairs(dd.Buttons) do
        assert(row.Button.Visible==(i<=#expected), lastSearch.Text)
        if row.Button.Visible then assert(row.Value==expected[i], lastSearch.Text) end
    end
end
search("DoG") check("DOG","dog[1]","dog[1]","dog[2]")
search("dog[") check("dog[1]","dog[1]","dog[2]")
search("dog[1") check("dog[1]","dog[1]")
search("dog[1x") check()
search("dog[1xy") check()
search("dog") check("DOG","dog[1]","dog[1]","dog[2]")
search("cat") check("cat")
values[2]="cats"
dd:SetValues(values) check("cat","cats")
search("cats") check("cats")
values[1]="catsup"
dd:BuildDropdownList() check("catsup","cats")
search("catsu") check("catsup")
dd:Close()
values[3]="catsuit"
dd:Open() check("catsup","catsuit")
search("catsui") check("catsuit")
dd:Close()
dd:SetValues({"catsuit2","dog"})
search("catsuit")
dd:Open() check("catsuit2")
search("catsuit2") check("catsuit2")
search("") check("catsuit2","dog")

-- A rejected option must never be stringified on extension.
if optimized then
    local visits=0
    local probe=setmetatable({}, {__tostring=function() visits+=1 return "cat" end})
    dd:SetValues({probe,"dog"})
    search("d")
    visits=0
    search("do") search("dog") search("dogx") search("dogxy")
    assert(visits==0)
    search("dog")
    assert(visits==1)
    search("")
end

local function measure(n,word)
    local queries={}
    for i=1,#word do queries[i]=string.sub(word,1,i) end
    table.insert(queries,"")
    local totals,peak,over={},0,0
    local initial=created
    for run=0,7 do
        local total=0
        for _,q in ipairs(queries) do
            local t=os.clock()
            search(q)
            local ms=(os.clock()-t)*1000
            total+=ms
            if run>0 then
                peak=math.max(peak,ms)
                if ms>8 then over+=1 end
            end
            if run==0 then
                local count=0
                for _,v in ipairs(dd.Values) do
                    if string.find(string.lower(v),q,1,true) then
                        count+=1
                        if count<=14 then assert(dd.Buttons[count].Value==v) end
                    end
                end
                assert(scroll.CanvasSize.Y.Offset==math.max(0,count*35-3))
            end
        end
        if run>0 then totals[run]=total end
    end
    assert(created==initial)
    table.sort(totals)
    print(string.format("%6d %-17s median %.3f ms  peak %.3f ms  over 8 ms %d/%d",
        n,word,totals[4],peak,over,7*#queries))
end
for _,n in ipairs({32,50000,100000}) do
    local list=table.create(n)
    for i=1,n do
        list[i]=(i%100==1 and "Dragonfly Neon " or "Common Pet ")..i
    end
    dd:SetValues(list)
    for _,word in ipairs({"dragonfly neon 1","dragon","common pet"}) do measure(n,word) end
end
print("PASS")
"""


def run(root, optimized):
    print("Current" if optimized else "Baseline", flush=True)
    script = setup.replace("-- BUNDLE", build(root)) + f"local optimized={str(optimized).lower()}\n" + bench
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "search.luau"
        path.write_bytes(script.encode())
        subprocess.run([sys.argv[1] if len(sys.argv) > 1 else "luau", str(path)], check=True)


if __name__ == "__main__":
    if len(sys.argv) > 2:
        run(Path(sys.argv[2]), False)
    run(ROOT, True)
