# 0x43965c WorldTerrainColorPaletteLoad
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43965c |
| Name | WorldTerrainColorPaletteLoad |
| Range | 0x43965c-0x439737 219 sha256:2b5326d746619093ea60847ca12e56e7c4e5f73d42c0823725300a66d181697e |
| System | 1 |
| File | 01_setup_world/0x43965c_WorldTerrainColorPaletteLoad.md |
| Status | written |
| Build order | 4 |
| Tracker | 1226 |
| Rules | F18.2; UI U10.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fb6c:i8 Terrain Color of the world (0 to 4); 0x4afff0 planet colors 0 Earth like (64 entries of 4 bytes); 0x4b00f0 planet colors 1 Tropical; 0x4b01f0 planet colors 2 Martian; 0x4b02f0 planet colors 3 Icy; 0x4b03f0 planet colors 4 Dry; 0x4b04f0 game colors low (6 entries); 0x4b0508 game colors high (112 entries) |
| Writes | 0x4afc30 live palette entries 16 to 79 (0x4afbf0 + 4 x 16, 256 bytes); 0x4afc18 live palette entries 10 to 15 (24 bytes); 0x4afe30 live palette entries 144 to 255 (448 bytes) |
| Random | none |
| Calls | 0x45f2dc; 0x439bc0 PaletteRebuildAndMainWindowInvalidate |
| Called by | 0x438579 SavedGameFileRead; 0x439737 WorldBuild |
| Data | palette.csv |
| Tests |  |

## What it does

Loads the colors of a world: copies the planet color set of the Terrain Color (0x47fb6c, 0 to 4; any other value copies none) into live palette entries 16 to 79, then the game colors into entries 10 to 15 and 144 to 255, and refreshes the palette (0x439bc0).

## How it is used

Last step of the world build 0x439737 (F18.2) and of loading a saved game 0x438579 (when the load did not fail).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43965c-0x43965d
i32 color = sx8(i8[0x47fb6c])     # Terrain Color of the world, 0 to 4 ; 0x43965f
if color > 4 (unsigned), go to common     # a negative value is also above 4 unsigned: no planet colors are copied ; 0x439666-0x439669
switch color through jump table 0x439676 (20 bytes)     # cases from d.sh func ; 0x43966f
    case 0: call 0x45f2dc(0x4afc30, 0x4afff0, 0x100); go to common     # C runtime copy: planet colors 0 Earth like to live palette entries 16 to 79 ; 0x43968a-0x4396a1
    case 1: call 0x45f2dc(0x4afc30, 0x4b00f0, 0x100); go to common     # planet colors 1 Tropical ; 0x4396a3-0x4396ba
    case 2: call 0x45f2dc(0x4afc30, 0x4b01f0, 0x100); go to common     # planet colors 2 Martian ; 0x4396bc-0x4396d3
    case 3: call 0x45f2dc(0x4afc30, 0x4b02f0, 0x100); go to common     # planet colors 3 Icy ; 0x4396d5-0x4396ec
    case 4: call 0x45f2dc(0x4afc30, 0x4b03f0, 0x100)     # planet colors 4 Dry; goes on to common ; 0x4396ee-0x439702
end
common: call 0x45f2dc(0x4afc18, 0x4b04f0, 0x18)     # game colors to live palette entries 10 to 15 ; 0x439705-0x439716
call 0x45f2dc(0x4afe30, 0x4b0508, 0x1c0)     # game colors to live palette entries 144 to 255 ; 0x439719-0x43972d
PaletteRebuildAndMainWindowInvalidate 0x439bc0()     # palette refresh and repaint ; 0x439730
frame pop ebp; ret                                               ; 0x439735-0x439736
```
