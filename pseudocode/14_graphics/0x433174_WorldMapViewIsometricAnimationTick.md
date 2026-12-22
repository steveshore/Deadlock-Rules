# 0x433174 WorldMapViewIsometricAnimationTick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x433174 |
| Name | WorldMapViewIsometricAnimationTick |
| Range | 0x433174-0x43317b 7 sha256:fa19148f285d5af720083cf08173cfb925f6e4c830afa1b00f24797b69a92a9e |
| System | 14 |
| File | 14_graphics/0x433174_WorldMapViewIsometricAnimationTick.md |
| Status | written |
| Build order | 0 |
| Tracker | 1083 |
| Rules | UI U5.2 |
| Arguments | stdcall ret 4; steps:i32@[ebp+8] (animation steps since the last tick, 1 to 8; not read) |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x436220 CurrentViewAnimationTick |
| Data | none |
| Tests |  |

## What it does

The animation tick handler of the isometric world map view; it does nothing.

## How it is used

Called by the animation tick 0x436220 when the settlement view is not shown (0x47fa9c = 0) and the world map is in the isometric view (0x47faf4 not 0).

## Pseudocode

```
// The isometric world map view's animation handler: it does nothing; the step count is not read
frame push ebp; mov ebp, esp                                     ; 0x433174-0x433175
frame pop ebp; ret 4                                             ; 0x433177-0x433178
```
