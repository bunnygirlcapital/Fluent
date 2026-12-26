local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Root = script.Parent.Parent
local Creator = require(Root.Creator)

local New = Creator.New
local Components = Root.Components

local Element = {}
Element.__index = Element
Element.__type = "Dropdown"

function Element:New(Idx, Config)
	local Library = self.Library

	local Dropdown = {
		Values = Config.Values,
		Value = Config.Multi and {} or nil,
		Multi = Config.Multi,
		Buttons = {},
		Opened = false,
		Type = "Dropdown",
		Callback = Config.Callback or function() end,
	}

	local DropdownFrame = require(Components.Element)(Config.Title, Config.Description, self.Container, false)
	DropdownFrame.DescLabel.Size = UDim2.new(1, -170, 0, 14)

	Dropdown.SetTitle = DropdownFrame.SetTitle
	Dropdown.SetDesc = DropdownFrame.SetDesc

	local DropdownDisplay = New("TextLabel", {
		FontFace = Font.new("rbxasset://fonts/families/GothamSSm.json", Enum.FontWeight.Regular, Enum.FontStyle.Normal),
		Text = "Value",
		TextColor3 = Color3.fromRGB(240, 240, 240),
		TextSize = 13,
		TextXAlignment = Enum.TextXAlignment.Left,
		Size = UDim2.new(1, -30, 0, 14),
		Position = UDim2.new(0, 8, 0.5, 0),
		AnchorPoint = Vector2.new(0, 0.5),
		BackgroundColor3 = Color3.fromRGB(255, 255, 255),
		BackgroundTransparency = 1,
		TextTruncate = Enum.TextTruncate.AtEnd,
		ThemeTag = {
			TextColor3 = "Text",
		},
	})

	local DropdownIco = New("ImageLabel", {
		Image = "rbxassetid://10709790948",
		Size = UDim2.fromOffset(16, 16),
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.new(1, -8, 0.5, 0),
		BackgroundTransparency = 1,
		ThemeTag = {
			ImageColor3 = "SubText",
		},
	})

	local DropdownInner = New("TextButton", {
		Size = UDim2.fromOffset(160, 30),
		Position = UDim2.new(1, -10, 0.5, 0),
		AnchorPoint = Vector2.new(1, 0.5),
		BackgroundTransparency = 0.9,
		Parent = DropdownFrame.Frame,
		ThemeTag = {
			BackgroundColor3 = "DropdownFrame",
		},
	}, {
		New("UICorner", {
			CornerRadius = UDim.new(0, 5),
		}),
		New("UIStroke", {
			Transparency = 0.5,
			ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
			ThemeTag = {
				Color = "InElementBorder",
			},
		}),
		DropdownIco,
		DropdownDisplay,
	})

	local SearchHeight = Config.Searchable and 32 or 0
	local DropdownScrollFrame = New("ScrollingFrame", {
		Size = UDim2.new(1, -5, 1, -10 - SearchHeight),
		Position = UDim2.fromOffset(5, 5 + SearchHeight),
		BackgroundTransparency = 1,
		BottomImage = "rbxassetid://6889812791",
		MidImage = "rbxassetid://6889812721",
		TopImage = "rbxassetid://6276641225",
		ScrollBarImageColor3 = Color3.fromRGB(255, 255, 255),
		ScrollBarImageTransparency = 0.95,
		ScrollBarThickness = 4,
		BorderSizePixel = 0,
		CanvasSize = UDim2.fromScale(0, 0),
	})

	local DropdownHolderFrame = New("Frame", {
		Size = UDim2.fromScale(1, 0.6),
		ThemeTag = {
			BackgroundColor3 = "DropdownHolder",
		},
	}, {
		DropdownScrollFrame,
		New("UICorner", {
			CornerRadius = UDim.new(0, 7),
		}),
		New("UIStroke", {
			ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
			ThemeTag = {
				Color = "DropdownBorder",
			},
		}),
		New("ImageLabel", {
			BackgroundTransparency = 1,
			Image = "http://www.roblox.com/asset/?id=5554236805",
			ScaleType = Enum.ScaleType.Slice,
			SliceCenter = Rect.new(23, 23, 277, 277),
			Size = UDim2.fromScale(1, 1) + UDim2.fromOffset(30, 30),
			Position = UDim2.fromOffset(-15, -15),
			ImageColor3 = Color3.fromRGB(0, 0, 0),
			ImageTransparency = 0.1,
		}),
	})

	local DropdownHolderCanvas = New("Frame", {
		BackgroundTransparency = 1,
		Size = UDim2.fromOffset(170, 300),
		Parent = self.Library.GUI,
		Visible = false,
	}, {
		DropdownHolderFrame,
		New("UISizeConstraint", {
			MinSize = Vector2.new(170, 0),
		}),
	})
	table.insert(Library.OpenFrames, DropdownHolderCanvas)

	local function RecalculateListPosition()
		local Camera = Workspace.CurrentCamera
		if not Camera then return end
		local Screen = Camera.ViewportSize
		local Size = DropdownHolderCanvas.Size
		local Position = DropdownInner.AbsolutePosition
		DropdownHolderCanvas.Position = UDim2.fromOffset(
			math.clamp(Position.X - 1, 0, math.max(0, Screen.X - Size.X.Offset)),
			math.clamp(Position.Y - 5, 0, math.max(0, Screen.Y - Size.Y.Offset - 40))
		)
	end

	local Search
	if Config.Searchable then
		Search = New("TextBox", {
			Parent = DropdownHolderFrame,
			PlaceholderText = "Search...",
			Size = UDim2.new(1, -12, 0, 28),
			Position = UDim2.fromOffset(6, 3),
			TextSize = 14,
			BackgroundTransparency = 1,
			ThemeTag = { TextColor3 = "Text", PlaceholderColor3 = "SubText" },
		})
	end

	DropdownInner.MouseButton1Click:Connect(function()
		Dropdown:Open()
	end)

	local OutsideClick, PositionChanged, Destroyed
	local function OnInputBegan(Input)
		if not Dropdown.Opened then return end
		if
			Input.UserInputType == Enum.UserInputType.MouseButton1
			or Input.UserInputType == Enum.UserInputType.Touch
		then
			local AbsPos, AbsSize = DropdownHolderFrame.AbsolutePosition, DropdownHolderFrame.AbsoluteSize
			if
				Input.Position.X < AbsPos.X
				or Input.Position.X > AbsPos.X + AbsSize.X
				or Input.Position.Y < (AbsPos.Y - 20 - 1)
				or Input.Position.Y > AbsPos.Y + AbsSize.Y
			then
				Dropdown:Close()
			end
		end
	end

	local Filtered, PreviousQuery, PreviousValues
	local Prefix, PrefixMatches
	local ScrollFrame = self.ScrollFrame
	function Dropdown:Open()
		if Destroyed or Library.Unloaded or Dropdown.Opened then return end
		Dropdown.Opened = true
		OutsideClick = Creator.AddSignal(UserInputService.InputBegan, OnInputBegan)
		PositionChanged = Creator.AddSignal(DropdownInner:GetPropertyChangedSignal("AbsolutePosition"), RecalculateListPosition)
		ScrollFrame.ScrollingEnabled = false
		DropdownHolderCanvas.Visible = true
		Dropdown:BuildDropdownList()
		TweenService:Create(
			DropdownHolderFrame,
			TweenInfo.new(0.2, Enum.EasingStyle.Quart, Enum.EasingDirection.Out),
			{ Size = UDim2.fromScale(1, 1) }
		):Play()
	end

	function Dropdown:Close()
		if not Dropdown.Opened then return end
		Dropdown.Opened = false
		-- Compaction keeps the array capacity. Open rebuilds from Values and Search.Text.
		Filtered, PreviousQuery, PreviousValues = nil, nil, nil
		Prefix, PrefixMatches = nil, nil
		Creator.RemoveSignal(OutsideClick)
		OutsideClick = nil
		Creator.RemoveSignal(PositionChanged)
		PositionChanged = nil
		ScrollFrame.ScrollingEnabled = true
		DropdownHolderFrame.Size = UDim2.fromScale(1, 0.6)
		DropdownHolderCanvas.Visible = false
	end

	function Dropdown:Display()
		local Str = ""

		if not Config.Multi then
			Str = Dropdown.Value or ""
		elseif next(Dropdown.Value) ~= nil then
			-- Scan in native code for a lone string selection. A refreshed
			-- list can omit it or repeat it, so keep the ordered duplicate path.
			local Only, Active = next(Dropdown.Value)
			if type(Only) == "string" and Active and next(Dropdown.Value, Only) == nil then
				local Index = table.find(Dropdown.Values, Only)
				if not Index or not table.find(Dropdown.Values, Only, Index + 1) then
					DropdownDisplay.Text = Index and Only ~= "" and Only or "--"
					return
				end
			end

			local Selected = {}
			for _, Value in next, Dropdown.Values do
				if Dropdown.Value[Value] then
					table.insert(Selected, tostring(Value))
				end
			end
			Str = table.concat(Selected, ", ")
		end

		DropdownDisplay.Text = (Str == "" and "--" or Str)
	end

	function Dropdown:GetActiveValues()
		if Config.Multi then
			local T = {}

			for Value, Bool in next, Dropdown.Value do
				table.insert(T, Value)
			end

			return T
		else
			return Dropdown.Value and 1 or 0
		end
	end

	-- Only the viewport plus two overscan rows own instances and input handlers.
	local Pitch, PoolSize = 35, 14
	local Template, First
	local Rows = Dropdown.Buttons
	local function RefreshSelection()
		if Dropdown.Opened then
			for _, Row in ipairs(Rows) do Row:Refresh() end
		end
		Dropdown:Display()
		Library:SafeCallback(Dropdown.Callback, Dropdown.Value)
		Library:SafeCallback(Dropdown.Changed, Dropdown.Value)
	end

	local function CreateRow()
		if not Template then
			local ButtonSelector = New("Frame", {
				Name = "Selector",
				Size = UDim2.fromOffset(4, 14),
				BackgroundColor3 = Color3.fromRGB(76, 194, 255),
				Position = UDim2.fromOffset(-1, 16),
				AnchorPoint = Vector2.new(0, 0.5),
			}, {
				New("UICorner", {
					CornerRadius = UDim.new(0, 2),
				}),
			})

			local ButtonLabel = New("TextLabel", {
				FontFace = Font.new("rbxasset://fonts/families/GothamSSm.json"),
				Text = "",
				TextColor3 = Color3.fromRGB(200, 200, 200),
				TextSize = 13,
				TextXAlignment = Enum.TextXAlignment.Left,
				BackgroundColor3 = Color3.fromRGB(255, 255, 255),
				TextTruncate = Enum.TextTruncate.AtEnd,
				BackgroundTransparency = 1,
				Size = UDim2.new(1, -14, 1, 0),
				Position = UDim2.fromOffset(10, 0),
				Name = "ButtonLabel",
			})

			Template = New("TextButton", {
				Size = UDim2.new(1, -5, 0, 32),
				BackgroundTransparency = 1,
				ZIndex = 23,
				Text = "",
			}, {
				ButtonSelector,
				ButtonLabel,
				New("UICorner", {
					CornerRadius = UDim.new(0, 6),
				}),
			})
		end
		local Button = Template:Clone()
		local Label, Selector = Button.ButtonLabel, Button.Selector
		Creator.AddThemeObject(Button, { BackgroundColor3 = "DropdownOption" })
		Creator.AddThemeObject(Label, { TextColor3 = "Text" })
		Creator.AddThemeObject(Selector, { BackgroundColor3 = "Accent" })
		Button.Parent = DropdownScrollFrame
		local Row = { Button = Button }

		function Row:Refresh(Hover)
			local Selected = Dropdown.Value == self.Value or (Config.Multi and Dropdown.Value[self.Value])
			Button.BackgroundTransparency = Selected and (Hover and 0.85 or 0.89) or (Hover and 0.89 or 1)
			Selector.Visible = not not Selected
		end

		Button.MouseEnter:Connect(function() Row:Refresh(true) end)
		Button.MouseLeave:Connect(function() Row:Refresh(false) end)
		Button.Activated:Connect(function()
			if Library.Unloaded or not Dropdown.Opened or not Button.Visible then return end
			local Value = Row.Value
			if Config.Multi then
				local Selected = Dropdown.Value[Value]
				Dropdown.Value[Value] = not Selected or nil
			elseif Dropdown.Value == Value then
				if not Config.AllowNull then return end
				Dropdown.Value = nil
			else
				Dropdown.Value = Value
			end
			RefreshSelection()
		end)
		return Row
	end

	local Recycled = {}
	local function Render()
		if not Dropdown.Opened or not Filtered then return end
		local Start = math.max(1, math.floor(DropdownScrollFrame.CanvasPosition.Y / Pitch))
		if First == Start then return end
		local From, To = 1, PoolSize
		local Delta = First and Start - First
		-- Keep Buttons in display order. Overlapping rows already have absolute
		-- positions and live input handlers, so only bind the entering edge.
		if Delta and math.abs(Delta) < PoolSize and #Rows == PoolSize then
			if Delta > 0 then
				From = PoolSize - Delta + 1
				table.move(Rows, 1, Delta, 1, Recycled)
				table.move(Rows, Delta + 1, PoolSize, 1)
				table.move(Recycled, 1, Delta, From, Rows)
			else
				To = -Delta
				table.move(Rows, PoolSize - To + 1, PoolSize, 1, Recycled)
				table.move(Rows, 1, PoolSize - To, To + 1)
				table.move(Recycled, 1, To, 1, Rows)
			end
		end
		First = Start
		for Slot = From, To do
			local Index = Start + Slot - 1
			local Value = Filtered[Index]
			local Row = Rows[Slot]
			if Value ~= nil then
				if not Row then
					Row = CreateRow()
					Rows[Slot] = Row
				end
				Row.Value = Value
				Row.Button.Visible = true
				Row.Button.Position = UDim2.fromOffset(0, (Index - 1) * Pitch)
				Row.Button.ButtonLabel.Text = tostring(Value)
				Row:Refresh()
			elseif Row then
				Row.Button.Visible = false
			end
		end
	end

	local function Rebuild(self, TextChanged)
		-- Search changes the visible rows, not the selection summary.
		if not TextChanged then self:Display() end
		if not self.Opened then return end
		local Query = Search and string.lower(Search.Text) or ""
		local Reuse = TextChanged and PreviousValues == self.Values
		if Prefix and (not Reuse or string.sub(Query, 1, #Prefix) ~= Prefix) then
			Prefix, PrefixMatches = nil, nil
		end
		if Query == "" then
			Filtered = self.Values
		else
			local Candidates = self.Values
			-- A nonempty query owns a separate array, safe to compact on extension.
			if Reuse and PreviousQuery ~= ""
				and #Query > #PreviousQuery and string.sub(Query, 1, #PreviousQuery) == PreviousQuery then
				Candidates = Filtered
			elseif PrefixMatches then
				Candidates = PrefixMatches
			else
				Filtered = {}
			end
			local Count = 0
			for _, Value in ipairs(Candidates) do
				if string.find(string.lower(tostring(Value)), Query, 1, true) then
					Count += 1
					Filtered[Count] = Value
				end
			end
			for Index = Count + 1, #Filtered do
				Filtered[Index] = nil
			end
			-- Keep the earliest selective prefix for backspacing. Filtered may
			-- still have a broad query's capacity, so copy only live entries.
			if not Prefix and Count > 0 and Count <= 2048 and Count * 4 <= #self.Values then
				Prefix = Query
				PrefixMatches = table.move(Filtered, 1, Count, 1, table.create(Count))
			end
		end
		PreviousQuery, PreviousValues = Query, self.Values
		local Height = math.max(0, #Filtered * Pitch - 3)
		DropdownScrollFrame.CanvasSize = UDim2.fromOffset(0, Height)
		local Camera = Workspace.CurrentCamera
		local Screen = Camera and Camera.ViewportSize or Vector2.new(580, 460)
		local Width = math.min(Config.Searchable and 360 or 260, Screen.X)
		local MaxHeight = math.max(42, Screen.Y - 50 - SearchHeight)
		DropdownHolderCanvas.Size = UDim2.fromOffset(Width, math.min(382, Height, MaxHeight) + 10 + SearchHeight)
		First = nil
		Render()
		RecalculateListPosition()
	end

	function Dropdown:BuildDropdownList()
		Rebuild(self, false)
	end

	DropdownScrollFrame:GetPropertyChangedSignal("CanvasPosition"):Connect(Render)
	if Search then
		Search:GetPropertyChangedSignal("Text"):Connect(function()
			DropdownScrollFrame.CanvasPosition = Vector2.new()
			Rebuild(Dropdown, true)
		end)
	end

	function Dropdown:SetValues(NewValues)
		if NewValues then
			Dropdown.Values = NewValues
			Filtered = nil
			PreviousValues = nil
			DropdownScrollFrame.CanvasPosition = Vector2.new()
		end

		Dropdown:BuildDropdownList()
	end

	function Dropdown:OnChanged(Func)
		Dropdown.Changed = Func
		Func(Dropdown.Value)
	end

	function Dropdown:SetValue(Val)
		if Dropdown.Multi then
			local nTable = {}

			-- A few native searches are cheaper than walking a long list in Luau.
			local Count = 0
			for _ in next, Val do
				Count += 1
				if Count > 8 then break end
			end

			if Count <= 8 then
				for Value in next, Val do
					if table.find(Dropdown.Values, Value) then
						nTable[Value] = true
					end
				end
			else
				for _, Value in ipairs(Dropdown.Values) do
					-- Membership depends on key presence, even when its value is false.
					if rawget(Val, Value) ~= nil then
						nTable[Value] = true
					end
				end
			end

			Dropdown.Value = nTable
		else
			if not Val then
				Dropdown.Value = nil
			elseif table.find(Dropdown.Values, Val) then
				Dropdown.Value = Val
			end
		end

		RefreshSelection()
	end

	function Dropdown:Destroy()
		Destroyed = true
		self:Close()
		local Index = table.find(Library.OpenFrames, DropdownHolderCanvas)
		if Index then table.remove(Library.OpenFrames, Index) end
		if Template then Template:Destroy() end
		DropdownHolderCanvas:Destroy()
		table.clear(Rows)
		table.clear(Recycled)
		DropdownFrame:Destroy()
		Library.Options[Idx] = nil
	end

	local Defaults = {}

	if type(Config.Default) == "string" then
		local Idx = table.find(Dropdown.Values, Config.Default)
		if Idx then
			table.insert(Defaults, Idx)
		end
	elseif type(Config.Default) == "table" then
		for _, Value in next, Config.Default do
			local Idx = table.find(Dropdown.Values, Value)
			if Idx then
				table.insert(Defaults, Idx)
			end
		end
	elseif type(Config.Default) == "number" and Dropdown.Values[Config.Default] ~= nil then
		table.insert(Defaults, Config.Default)
	end

	if next(Defaults) then
		for i = 1, #Defaults do
			local Index = Defaults[i]
			if Config.Multi then
				Dropdown.Value[Dropdown.Values[Index]] = true
			else
				Dropdown.Value = Dropdown.Values[Index]
			end

			if not Config.Multi then
				break
			end
		end
	end
	Dropdown:Display()

	Library.Options[Idx] = Dropdown
	return Dropdown
end

return Element
