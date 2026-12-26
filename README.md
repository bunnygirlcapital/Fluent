# BunnyGirlHub Fluent

This is a vendored fork of [dawid-scripts/Fluent](https://github.com/dawid-scripts/Fluent/tree/78ba067d6f927fe45557c79da05853331b89480e) at 78ba067. The upstream MIT license is included. The runtime and both managers are built together. The chunk returns Fluent, SaveManager and InterfaceManager in that order.

Edit src and Addons, then run these commands from the directory containing build.py with Python 3 and the Luau CLI.

    python build.py
    python -B test.py luau
    luau-compile --null bundle.lua

For a comparison, append the path of an original Fluent checkout to the test command. The fixture mocks Roblox services and counts instance creation and theme lookups. It cannot measure rendering, input routing, networking or real filesystem behavior.

Publish the contents of this UI directory alone to [bunnygirlcapital/Fluent](https://github.com/bunnygirlcapital/Fluent). Verify the public file against the tested bundle before updating consumers. Pin the full public commit in the URL below.

    https://raw.githubusercontent.com/bunnygirlcapital/Fluent/<commit>/bundle.lua

## Behavior

- Theme registration and overrides apply only to the affected object. A theme change refreshes the entire registry.
- Closed dropdowns defer row creation. Open menus reuse at most 14 fixed-height rows. Searchable = true enables a literal case-insensitive filter without modifying the saved selection.
- The app supplies its own draggable minimize button. Window dragging and resizing follow the initiating touch.
- Before releasing, verify the dark background, touch scrolling, long pet labels, preset loading, minimize and restore, unloading during a notification, and a second launch in Roblox.
