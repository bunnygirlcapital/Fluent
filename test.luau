-- Luau CLI fixture. Track real module behavior, not engine layout or frame time.
local dummy = {}
setmetatable(dummy, {__index = function() return dummy end, __call = function() return dummy end,
	__add = function() return dummy end, __sub = function() return dummy end})
local function signal()
	local s = {}
	function s:Connect(fn)
		self.fn = fn
		return {Disconnect = function() self.fn = nil end}
	end
	function s:fire(...) if self.fn then self.fn(...) end end
	return s
end
local Enum, Color3, Font, Rect, UDim, CFrame, ColorSequence, ColorSequenceKeypoint, NumberSequence, NumberSequenceKeypoint, TweenInfo = dummy,dummy,dummy,dummy,dummy,dummy,dummy,dummy,dummy,dummy,dummy
local Vector2 = {new = function(x,y) return {X=x or 0,Y=y or 0} end}
local UDim2 = setmetatable({fromOffset=function(x,y) return {X={Offset=x},Y={Offset=y}} end},{__index=dummy})
local game = {GetService=function(_,key)
	if key=="Workspace" then return {CurrentCamera={ViewportSize=Vector2.new(1200,900)}} end
	if key=="HttpService" then return {JSONEncode=function(_,v) return v end, JSONDecode=function(_,v) return v end} end
	return dummy
end}
local files = {}
local function isfolder() return true end
local function writefile(k,v) files[k]=v end
local function readfile(k) return files[k] end
local function isfile(k) return files[k]~=nil end
local task = {spawn=function(fn) fn() end, wait=function() end}
local created, lastSearch = 0, nil
local Instance = {}
function Instance.new(kind)
	created += 1
	local props = {}
	local obj = {ClassName=kind, ButtonLabel={TextBounds=Vector2.new(70,14)}, TextBounds=Vector2.new(70,14), AbsoluteSize=Vector2.new(), AbsolutePosition=Vector2.new(),
		CanvasPosition=Vector2.new(), Destroying=signal(), Activated=signal(), MouseEnter=signal(), MouseLeave=signal()}
	function obj:GetPropertyChangedSignal(key)
		props[key] = props[key] or signal()
		return props[key]
	end
	function obj:Clone()
		local copy=Instance.new(kind)
		copy.ButtonLabel=Instance.new("TextLabel")
		copy.Selector=Instance.new("Frame")
		Instance.new("UICorner")
		Instance.new("UICorner")
		return copy
	end
	function obj:Destroy() self.Destroying:fire() self.dead=true end
	if kind=="TextBox" then lastSearch=obj end
	return setmetatable(obj,{__index=dummy})
end
local Fluent, Save, Interface, Creator = (function()
-- BUNDLE
end)()
-- theme tests
local target, untouched = Instance.new("Frame"), Instance.new("Frame")
Creator.AddThemeObject(target,{Color="Text"})
Creator.AddThemeObject(untouched,{Color="Text"})
untouched.Color="sentinel"
Creator.OverrideTag(target,{Color="Accent"})
assert(untouched.Color=="sentinel")
Creator.UpdateTheme()
assert(untouched.Color~="sentinel")
target:Destroy()
assert(not Creator.Registry[target])
-- window setup
local win=Fluent:CreateWindow({Title="test", Size=UDim2.fromOffset(580,460), TabWidth=160, Theme="Dark", Acrylic=false})
local tab=win:AddTab({Title="tab",Icon="home"})
local section=tab:AddSection("demo")
section:AddParagraph({Title="Hello",Content="text"}):SetDesc("updated")
local dd=section:AddDropdown("pets",{Title="pets",Values={},Searchable=true})
-- dropdown tests
local values={}
for i=1,10000 do values[i]="pet["..i.."]" end
local before=created
dd:SetValues(values)
assert(created==before)
dd:Open()
assert(#dd.Buttons==14 and dd.Buttons[1].Value=="pet[1]")
local initial=created
local scroll=dd.Buttons[1].Button.Parent
local function checkScroll(first)
	scroll.CanvasPosition=Vector2.new(0,35*first)
	scroll:GetPropertyChangedSignal("CanvasPosition"):fire()
	for slot,row in ipairs(dd.Buttons) do
		local index=first+slot-1
		assert(row.Button.Visible==(index<=#values))
		if row.Button.Visible then
			assert(row.Value==values[index] and row.Button.ButtonLabel.Text==values[index])
			assert(row.Button.Position.Y.Offset==(index-1)*35)
			assert(row.Button.Selector.Visible==(row.Value==dd.Value))
		end
	end
end
local buttons, leaving, kept=dd.Buttons, dd.Buttons[1], dd.Buttons[5]
local positionBefore=kept.Button.Position
kept.Button.MouseEnter:fire()
leaving.Button.MouseEnter:fire()
checkScroll(2)
assert(dd.Buttons==buttons and buttons[4]==kept and buttons[14]==leaving)
assert(kept.Button.Position==positionBefore and kept.Button.BackgroundTransparency==0.89)
assert(leaving.Button.BackgroundTransparency==1)
kept.Button.MouseLeave:fire()
leaving.Button.Activated:fire()
assert(dd.Value==values[15])
checkScroll(5)
values[6]="renamed"
dd:BuildDropdownList()
checkScroll(5)
values[6]="pet[6]"
dd:BuildDropdownList()
assert(buttons[11]==leaving)
checkScroll(1)
checkScroll(15)
checkScroll(28)
checkScroll(15)
checkScroll(9987)
checkScroll(9989)
checkScroll(9986)
checkScroll(9989)
assert(dd.Buttons[12].Value=="pet[10000]")
dd.Buttons[12].Button.Activated:fire()
assert(dd.Value=="pet[10000]")
lastSearch.Text="PET[55]"
lastSearch:GetPropertyChangedSignal("Text"):fire()
assert(dd.Buttons[1].Value=="pet[55]" and not dd.Buttons[2].Button.Visible)
local canvas, position = scroll.CanvasSize, scroll.CanvasPosition
local selected = dd.Buttons[1].Button.Selector
local events = {}
dd.Callback=function(value) table.insert(events,"callback "..tostring(value)) end
dd:OnChanged(function(value) table.insert(events,"changed "..tostring(value)) end)
table.clear(events)
dd:SetValue(values[55])
assert(selected.Visible and dd.Value==values[55])
dd:SetValue("missing")
assert(selected.Visible and dd.Value==values[55])
dd:SetValue(values[56])
assert(not selected.Visible and dd.Value==values[56])
dd:SetValue(values[55])
dd:SetValue(nil)
assert(not selected.Visible and dd.Value==nil)
assert(#events==10 and events[9]=="callback nil" and events[10]=="changed nil")
assert(scroll.CanvasSize==canvas and scroll.CanvasPosition==position)
assert(dd.Buttons[1].Value==values[55] and not dd.Buttons[2].Button.Visible)
lastSearch.Text=""
lastSearch:GetPropertyChangedSignal("Text"):fire()
for i=1,100 do dd:SetValues(values) dd:SetValue(values[i]) end
assert(created==initial)
print("10k dropdown instances: closed",0,"first open",initial-before,"100 refreshes",created-initial)
dd:Close()
local multi=section:AddDropdown("multi",{Title="multi",Multi=true,Values={"a","b"},Default={"a"}})
assert(multi.Value.a and not multi.Value.b)
multi:Open()
local multiScroll=multi.Buttons[1].Button.Parent
multiScroll.CanvasPosition=Vector2.new(0,70)
multiScroll:GetPropertyChangedSignal("CanvasPosition"):fire()
assert(#multi.Buttons==2 and multi.Buttons[1].Value=="b" and not multi.Buttons[2].Button.Visible)
multi:SetValues({"a","b"})
assert(multi.Buttons[1].Value=="a" and multi.Buttons[2].Button.Visible)
local multiCanvas=multiScroll.CanvasSize
multi:SetValue({b=true, missing=true})
assert(not multi.Value.a and multi.Value.b and not multi.Value.missing)
assert(not multi.Buttons[1].Button.Selector.Visible and multi.Buttons[2].Button.Selector.Visible)
assert(multi.Buttons[1].Button.Parent.CanvasSize==multiCanvas)
multi:SetValue({a=true})
multi.Buttons[2].Button.Activated:fire()
assert(multi.Value.a and multi.Value.b)
Save:SetLibrary(Fluent)
Interface:SetLibrary(Fluent)
assert(Save:Save("demo"))
dd:SetValue(nil)
multi:SetValue({})
assert(Save:Load("demo"))
assert(dd.Value=="pet[100]" and multi.Value.a and multi.Value.b)
multi:SetValues(values)
multi:SetValue({[values[10000]]=false, unknown=true})
assert(multi.Value[values[10000]]==true and #multi:GetActiveValues()==1)
local restore=setmetatable({unknown=true}, {__index=function() error("unexpected lookup") end})
for i=1000,10000,1000 do restore[values[i]]=false end
multi:SetValue(restore)
assert(#multi:GetActiveValues()==10 and multi.Value.unknown==nil)
for i=1000,10000,1000 do
	assert(multi.Value[values[i]]==true and restore[values[i]]==false)
end
restore[false]=false
multi:SetValues({false, values[1000], values[1000]})
multi:SetValue(restore)
assert(multi.Value[false]==true and multi.Value[values[1000]] and #multi:GetActiveValues()==2)
multi:SetValue({})
assert(next(multi.Value)==nil)
multi:Destroy()
assert(#Fluent.OpenFrames==1 and not Fluent.Options.multi)
-- A different saved theme must repaint controls created before interface setup.
local probe = Instance.new("Frame")
Creator.AddThemeObject(probe, {BackgroundTransparency="ElementTransparency"})
assert(probe.BackgroundTransparency == 0.87)
writefile(Interface.Folder .. "/options.json", {Theme="Light"})
Interface:BuildInterfaceSection(tab)
assert(Fluent.Theme == "Light" and probe.BackgroundTransparency == 0.65)
local saves, updates = 0, 0
local saveSettings, updateTheme = Interface.SaveSettings, Creator.UpdateTheme
Interface.SaveSettings = function(self)
	saves += 1
	saveSettings(self)
end
Creator.UpdateTheme = function()
	updates += 1
	updateTheme()
end
Interface.Settings.Theme = "Dark"
Save.Parser.Dropdown.Load("InterfaceTheme", {value="Light"})
assert(updates == 0 and saves == 1 and Interface.Settings.Theme == "Light")
probe.BackgroundTransparency = 0
Fluent:SetTheme("Light")
assert(updates == 1 and probe.BackgroundTransparency == 0.65)
Save.Parser.Dropdown.Load("InterfaceTheme", {value="Dark"})
assert(updates == 2 and saves == 2 and Interface.Settings.Theme == "Dark")
assert(Fluent.Theme == "Dark" and probe.BackgroundTransparency == 0.87)
Interface:SetLibrary(nil)
Fluent:Destroy()
assert(Fluent.Unloaded and not next(Creator.Signals) and not next(Creator.Registry))
print("PASS")
