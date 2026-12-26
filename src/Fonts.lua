local Gotham = "rbxasset://fonts/families/GothamSSm.json"

-- Assign these values directly to FontFace. Never mutate a shared font.
return table.freeze({
	Default = Font.new(Gotham),
	Regular = Font.new(Gotham, Enum.FontWeight.Regular, Enum.FontStyle.Normal),
	Medium = Font.new(Gotham, Enum.FontWeight.Medium, Enum.FontStyle.Normal),
	Heading = Font.new("rbxassetid://12187365364", Enum.FontWeight.SemiBold, Enum.FontStyle.Normal),
})
