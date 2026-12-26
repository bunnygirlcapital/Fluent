"""Measure same-theme dropdown restores with the Luau CLI fixture."""
import subprocess
import sys
import tempfile
from pathlib import Path

from build import ROOT, build

fixture = (ROOT / "test.luau").read_text().split("-- theme tests")[0]
bundle = build().replace(
    "return require(root), SaveManager(), InterfaceManager()",
    "return require(root), SaveManager(), InterfaceManager(), require(root.Creator)",
)
benchmark = """
local win = Fluent:CreateWindow({Title="test", Size=UDim2.fromOffset(580,460), TabWidth=160, Theme="Dark", Acrylic=false})
local tab = win:AddTab({Title="tab", Icon="home"})
local section = tab:AddSection("demo")
Save:SetLibrary(Fluent)
Interface:SetLibrary(Fluent)
Interface.LoadSettings = function() end
local saves = 0
Interface.SaveSettings = function() saves += 1 end

local lookups, updates = 0, 0
local getProperty, update = Creator.GetThemeProperty, Creator.UpdateTheme
Creator.GetThemeProperty = function(key)
    lookups += 1
    return getProperty(key)
end
Creator.UpdateTheme = function()
    updates += 1
    return update()
end

local function measure(first, size, iterations)
    for i = first, size do
        section:AddToggle("test"..i, {Title="toggle", Default=false})
    end
    if first == 1 then
        Interface:BuildInterfaceSection(tab)
        assert(Fluent.Theme == "Dark" and Fluent.Options.InterfaceTheme.Value == "Dark")
    end
    lookups, updates, saves = 0, 0, 0
    local start = os.clock()
    for i = 1, iterations do
        Save.Parser.Dropdown.Load("InterfaceTheme", {value="Dark"})
    end
    local us = (os.clock() - start) * 1e6 / iterations
    assert(saves == iterations)
    print(size, "toggles, per restore: lookups", lookups/iterations, "updates", updates/iterations, "us", us)
end
measure(1, 56, 500)
measure(57, 1000, 50)
"""
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "bench_theme.luau"
    path.write_bytes((fixture.replace("-- BUNDLE", bundle) + benchmark).encode())
    subprocess.run([sys.argv[1] if len(sys.argv) > 1 else "luau", str(path)], check=True)
