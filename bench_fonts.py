"""Count Font.new calls, not Roblox frame time. python bench_fonts.py [luau] [baseline revision]"""
import subprocess
import sys

from build import ROOT, build
from test import fixture, run

prefix = fixture.split("-- dropdown tests")[0].replace("local Fluent, Save", """
local new, objects = Instance.new, {}
function Instance.new(kind)
    local obj = new(kind)
    table.insert(objects, obj)
    function obj:IsFocused() return false end
    return obj
end
local calls = 0
Enum = setmetatable({FontWeight={Regular="Regular", Medium="Medium", SemiBold="SemiBold", Bold="Bold"},
    FontStyle={Normal="Normal"}}, {__index=dummy})
Font = {new=function(family, weight, style)
    local key = family .. "/" .. (weight or "Regular") .. "/" .. (style or "Normal")
    calls += 1
    return key
end}
local Fluent, Save""")
cases = """
for i=2,8 do win:AddTab({Title="tab"..i}) end
for i=2,14 do tab:AddSection("section"..i) end
for i=1,37 do section:AddToggle("t"..i,{Title="toggle"}) end
for i=1,36 do section:AddButton({Title="button",Callback=function() end}) end
for i=2,13 do section:AddParagraph({Title="paragraph",Content="text"}) end
for i=2,18 do section:AddDropdown("d"..i,{Title="dropdown",Values={}}) end
for i=1,12 do section:AddSlider("s"..i,{Title="slider",Default=5,Min=1,Max=100,Rounding=0}) end
for i=1,3 do section:AddInput("i"..i,{Title="input", Default=""}) end
print("startup", created, calls)
local function checkFaces(extra)
    local counts = {}
    for _,obj in objects do
        local face = rawget(obj,"FontFace")
        if face then counts[face] = (counts[face] or 0) + 1 end
    end
    local family = "rbxasset://fonts/families/GothamSSm.json/"
    assert(counts[family.."Medium/Normal"] == 119)
    assert(counts[family.."Regular/Normal"] == 162 + extra)
    assert(counts["rbxassetid://12187365364/SemiBold/Normal"] == 15)
end
checkFaces(0)
local values = {}
for i=1,100000 do values[i]="choice "..i end
dd:SetValues(values)
dd:Open()
print("opened", created, calls)
checkFaces(1)
if optimized then assert(calls == 4) end
"""
if __name__ == "__main__":
    if len(sys.argv) > 2:
        print("Baseline", sys.argv[2], flush=True)
        baseline = subprocess.check_output(["git", "show", sys.argv[2] + ":bundle.lua"], cwd=ROOT)
        run(baseline.decode(), prefix + "local optimized = false\n" + cases)
    print("Working tree", flush=True)
    run(build(), prefix + "local optimized = true\n" + cases)
