# 0x432dbf RoadStyleOfLocalPlayer
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x432dbf |
| Name | RoadStyleOfLocalPlayer |
| Range | 0x432dbf-0x432dfc 61 sha256:ab0121bd7f92af6f492cc71416b70f91c3d53d26f3dbb60f538ba65a67b03ecc |
| System | 3 |
| File | 03_territories/0x432dbf_RoadStyleOfLocalPlayer.md |
| Status | written |
| Build order | 0 |
| Tracker | 1081 |
| Rules | W4 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax road style of the world map for the local player: 0 road, 1 Hoverway, 2 Transporters |
| Reads | 0x4dd920:u32 local player; 0x498dc4:i16 Hoverway known-by bits (technology 12); 0x499134:i16 Transporters known-by bits (technology 34) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x431c82 WorldMapViewTopDownDraw; 0x432dfc WorldMapViewIsometricDraw |
| Data | none |
| Tests |  |

## What it does

Gives the road pieces the world map draws for the local player (W4): 2 when the local player knows Transporters, else 1 when it knows Hoverway, else 0 for plain road.

## How it is used

The two world views (0x432dfc isometric, the default, and 0x431c82 top-down) pass it as the style to the road drawing of group 013 (0x43159b).

## Pseudocode

```
// no frame: no arguments, no saved registers
i32 style = 0     # 0 plain road                                ; 0x432dbf
u32 bit = 1 << (u32[0x4dd920] local_player & 31)               ; 0x432dc1-0x432dcc
if bit & sx16(i16[0x498dc4]) Hoverway_known_by != 0     # the local player knows Hoverway (technology 12) ; 0x432dce-0x432dd7
    style = 1     # Hoverway pieces                             ; 0x432dd9
end
bit = 1 << (u32[0x4dd920] local_player & 31)                   ; 0x432dde-0x432de9
if bit & sx16(i16[0x499134]) Transporters_known_by != 0     # the local player knows Transporters (technology 34); wins over Hoverway ; 0x432deb-0x432df4
    style = 2     # Transporters pieces                         ; 0x432df6
end
return style                                                     ; 0x432dfb
frame ret     # returns style in eax                           ; 0x432dfb
```
