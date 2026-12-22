# 0x439eda ClipBoxSetInsideSurface
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439eda |
| Name | ClipBoxSetInsideSurface |
| Range | 0x439eda-0x439f66 140 sha256:061530a06ec23fcf52708db8ad8d0a57b8df83476d94d9feaaa1431ce6fa1bdd |
| System | 13 |
| File | 13_interface/0x439eda_ClipBoxSetInsideSurface.md |
| Status | written |
| Build order | 0 |
| Tracker | 1241 |
| Rules | UI U9.2 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+8] (box left); y:i32@[ebp+0xc] (box top); width:i32@[ebp+0x10]; height:i32@[ebp+0x14] |
| Returns | none (eax holds the drawing clip box bottom at the return) |
| Reads | 0x4d2d74:i32 current surface width (also its address, picked as the place to read from); 0x4d2d78:i32 current surface height (also its address, picked as the place to read from) |
| Writes | 0x4dce9c:i32 drawing clip box left; 0x4dcea0:i32 drawing clip box top; 0x4dcea4:i32 drawing clip box right (one past the last column); 0x4dcea8:i32 drawing clip box bottom (one past the last row) |
| Random | none |
| Calls | none |
| Called by | 0x4242c8 StatsBarResearchDraw; 0x4245b5 StatsBarMoraleDraw; 0x4247b3 StatsBarProductionDraw; 0x425133 ScreenSurfaceSelectClippedToMapView; 0x431c82 WorldMapViewTopDownDraw; 0x432dfc WorldMapViewIsometricDraw; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x449a6a SettlementPictureSelectAsCurrentSurface; 0x44a66f SettlementViewDraw; 0x44bb65 WorldMapViewSatellitePanelDraw |
| Data | none |
| Tests |  |

## What it does

Sets the drawing clip box to the box cut to the current surface: left = the larger of 0 and x, top = the larger of 0 and y, right = the smaller of x + width and the surface width, bottom = the smaller of y + height and the surface height (signed compares; sums wrap). Left and top are not cut to the surface size, nor right and bottom raised to 0, so a box off the surface gives an empty rectangle.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10                 ; 0x439eda-0x439edd
# each bound picks the address of one of two values and then reads through it (0x439ef5, 0x439f19, 0x439f35, 0x439f59)
i32 lowest_left = 0     # [ebp-0x4] ; 0x439ee0-0x439ee5
if lowest_left <= argument 1 (signed)     # argument 1 is the box's left x ; 0x439ee8-0x439eeb
    ptr chosen = address of argument 1                         ; 0x439ef2
else
    chosen = address of lowest_left                            ; 0x439eed-0x439ef0
end
i32[0x4dce9c] = i32[chosen]     # drawing clip box left = the larger of 0 and x ; 0x439ef5-0x439ef7
i32 wanted_right = argument 1 + argument 3     # x + width, wraps; [ebp-0x8] ; 0x439efc-0x439f02
if i32[0x4d2d74] >= wanted_right (signed)     # current surface width ; 0x439f05-0x439f0d
    chosen = address of wanted_right                           ; 0x439f16
else
    chosen = 0x4d2d74     # the address of the current surface width ; 0x439f0f-0x439f14
end
i32[0x4dcea4] = i32[chosen]     # drawing clip box right (one past the last column) = the smaller of x + width and the surface width ; 0x439f19-0x439f1b
i32 lowest_top = 0     # [ebp-0xc] ; 0x439f20-0x439f25
if lowest_top <= argument 2 (signed)     # argument 2 is the box's top y ; 0x439f28-0x439f2b
    chosen = address of argument 2                             ; 0x439f32
else
    chosen = address of lowest_top                             ; 0x439f2d-0x439f30
end
i32[0x4dcea0] = i32[chosen]     # drawing clip box top = the larger of 0 and y ; 0x439f35-0x439f37
i32 wanted_bottom = argument 2 + argument 4     # y + height, wraps; [ebp-0x10] ; 0x439f3c-0x439f42
if i32[0x4d2d78] >= wanted_bottom (signed)     # current surface height ; 0x439f45-0x439f4d
    chosen = address of wanted_bottom                          ; 0x439f56
else
    chosen = 0x4d2d78     # the address of the current surface height ; 0x439f4f-0x439f54
end
i32[0x4dcea8] = i32[chosen]     # drawing clip box bottom (one past the last row) = the smaller of y + height and the surface height ; 0x439f59-0x439f5b
frame mov esp, ebp; pop ebp; ret 0x10                          ; 0x439f60-0x439f63
```
