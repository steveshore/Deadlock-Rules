# 0x43235c BordersSettingCycle
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43235c |
| Name | BordersSettingCycle |
| Range | 0x43235c-0x43238b 47 sha256:e5d552d482fc98ebd044d61583bfb958656f970b450a7750162b72cff1da9d81 |
| System | 13 |
| File | 13_interface/0x43235c_BordersSettingCycle.md |
| Status | written |
| Build order | 10 |
| Tracker | 1073 |
| Rules | F37.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle); 0x47faf8:i32 Change Borders setting (0, 1, 2; start 1) |
| Writes | 0x47faf8:i32 Change Borders setting |
| Random | none |
| Calls | 0x425168 MapAreaRedraw; 0x42521a WorldMapViewSatellitePanelRefresh |
| Called by | 0x444b09 MainWindowCommand |
| Data | none |
| Tests |  |

## What it does

Change Borders (B, command 408): in the world view only, steps the borders setting 0x47faf8 on by one, back to 0 after 2 (a value above 2 read signed becomes 0), then redraws the map and the satellite map; in the other views it does nothing.

## How it is used

Called only by the menu command switch 0x444b09 for command 408 (the B key and the Map menu's Change Borders) at 0x4450ac; the setting also decides whether the Event Log shows messages 90 to 96 (spec .246968).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43235c-0x43235d
if u32[0x47fa9c] == 0     # view: only in the world view; else nothing ; 0x43235f-0x432366
    u32[0x47faf8] = u32[0x47faf8] + 1     # Change Borders setting ; 0x432368
    i32 setting = u32[0x47faf8]                                  ; 0x43236e
    if setting > 2 (signed)                                      ; 0x432373-0x432376
        setting = 0                                              ; 0x432378
        u32[0x47faf8] = setting                                  ; 0x43237a
    end
    MapAreaRedraw 0x425168()                                     ; 0x43237f
    WorldMapViewSatellitePanelRefresh 0x42521a()                 ; 0x432384
end
frame pop ebp; ret                                               ; 0x432389-0x43238a
```
