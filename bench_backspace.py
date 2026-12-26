"""python bench_backspace.py [luau executable] [baseline checkout]

Single-select CLI fixture. Times are medians of seven warmed five-event
sequences, excluding the initial query. Memory is the collected heap delta
on close (including the outside-click connection), not peak allocation.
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
dd:SetValues({"seed"})
dd:Open()
local scroll=dd.Buttons[1].Button.Parent
local function check(q)
    search(q)
    local count=0
    for _,v in ipairs(dd.Values) do
        if string.find(string.lower(tostring(v)),string.lower(q),1,true) then
            count+=1
            if count<=14 then assert(dd.Buttons[count].Value==v,q) end
        end
    end
    assert(scroll.CanvasSize.Y.Offset==math.max(0,count*35-3),q)
    for i,row in ipairs(dd.Buttons) do assert(row.Button.Visible==(i<=count),q) end
end

local list=table.create(32,"other")
list[1],list[2],list[3]="Dog[1]","dog[2]","Dog[1]"
dd:SetValues(list)
for _,q in ipairs({"Dog[","dog[1","dog[1x","DOG[","dog[2","dog[1","other","dog",""}) do check(q) end
for _,action in ipairs({"rebuild","set","reopen"}) do
    check("dog") check("dog[1")
    if action=="reopen" then dd:Close() end
    list[4]=action=="set" and "other" or "dog[2]"
    if action=="rebuild" then dd:BuildDropdownList()
    elseif action=="set" then dd:SetValues(list)
    else dd:Open() end
    check("dog") check("")
end

-- Count rejected candidates independently of elapsed time.
local visits=0
local probe=setmetatable({}, {__tostring=function() visits+=1 return "other" end})
for _,size in ipairs({2048,2049,9900}) do
    local items=table.create(10000,probe)
    for i=1,size do items[i]="dragonfly" end
    dd:SetValues(items)
    search("d") search("dx")
    visits=0
    search("d")
    -- Older baselines may predate prefix caching.
    assert(visits==(size<=2048 and 0 or 10000-size) or (not optimized and visits==10000-size))
    search("")
end

local function measure(n,base,suffix)
    local queries={}
    for i=0,5 do queries[i]=base..string.sub(suffix,1,i) end
    local typed,deleted={},{}
    local initial=created
    for run=0,7 do
        search("")
        if run==0 then
            for i=0,5 do check(queries[i]) end
            for i=4,0,-1 do check(queries[i]) end
        else
            search(base)
            local start=os.clock()
            for i=1,5 do search(queries[i]) end
            local mid=os.clock()
            for i=4,0,-1 do search(queries[i]) end
            typed[run]=(mid-start)*1000
            deleted[run]=(os.clock()-mid)*1000
        end
    end
    assert(created==initial)
    table.sort(typed) table.sort(deleted)
    collectgarbage("collect")
    local before=gcinfo()
    dd:Close()
    collectgarbage("collect")
    local released=before-gcinfo()
    search("") dd:Open()
    print(string.format("%6d %-10s type %.3f ms  delete %.3f ms  released %.2f KiB",
        n,base,typed[4],deleted[4],released))
end
for _,n in ipairs({32,100000}) do
    local items=table.create(n)
    for i=1,n do
        items[i]=(i%100==1 and "Dragonfly Neon " or "Common Pet ")..i
    end
    dd:SetValues(items)
    measure(n,"dragonfly"," neon")
    measure(n,"commo","n pet")
    -- Narrow a formerly broad array to one entry. Cloning its capacity
    -- would retain megabytes even though the live result is tiny.
    search("common")
    collectgarbage("collect")
    local broad=gcinfo()
    search("common pet "..n)
    collectgarbage("collect")
    local before=gcinfo()
    dd:Close()
    collectgarbage("collect")
    local released=before-gcinfo()
    print("broad to one, released KiB",released)
    -- Narrowing must not allocate another broad buffer for the prefix.
    assert(before-broad<64)
    if optimized and n==100000 then assert(broad-before>1024 and released<64) end
    search("") dd:Open()
end
print("PASS")
"""


def run(root, optimized):
    print("Current" if optimized else "Baseline", flush=True)
    script = setup.replace("-- BUNDLE", build(root)) + f"local optimized={str(optimized).lower()}\n" + bench
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "backspace.luau"
        path.write_bytes(script.encode())
        subprocess.run([sys.argv[1] if len(sys.argv) > 1 else "luau", str(path)], check=True)


if __name__ == "__main__":
    if len(sys.argv) > 2:
        run(Path(sys.argv[2]), False)
    run(ROOT, True)
