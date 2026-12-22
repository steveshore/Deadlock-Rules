# 0x435205 WorldMapViewIsometricOriginSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x435205 |
| Name | WorldMapViewIsometricOriginSet |
| Range | 0x435205-0x435284 127 sha256:49b04ca1e45a0c353062ff58bd62ce92ac32adf123b2aee5a58d0e089da93a5f |
| System | 13 |
| File | 13_interface/0x435205_WorldMapViewIsometricOriginSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 1121 |
| Rules | UI U4.1 |
| Arguments | stdcall ret 8; x:i32@[ebp+8]; y:i32@[ebp+0xc] (x and y: the wanted isometric view origin, in cells of 32 pixels) |
| Returns | none (eax holds the new origin y) |
| Reads | 0x4d1e48:i32 isometric view origin x lower limit; 0x4d1e4c:i32 isometric view origin x upper limit; 0x4d1e50:i32 isometric view origin y lower limit; 0x4d1e54:i32 isometric view origin y upper limit |
| Writes | 0x47a70c:i32 isometric view origin x; 0x47a710:i32 isometric view origin y |
| Random | none |
| Calls | none |
| Called by | 0x425841 MapAreaScrollBarVerticalMessage; 0x425940 MapAreaScrollBarHorizontalMessage; 0x43532a WorldMapViewCenterOnTerritoryAtCell; 0x43544b MapAreaScrollBySteps |
| Data | none |
| Tests | T3-0x435205-01 |

## What it does

Sets the isometric world view's origin to the given x and y, each raised to its lower limit and then lowered to its upper limit. The upper limit wins when the two cross.

## How it is used

Used by centering, the arrow keys and the scroll bars.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x435205-0x435206
i32 x = the larger of argument 1 and i32[0x4d1e48] x_lower_limit (signed)     # kept in argument 1's place ; 0x435208-0x43521f
x = the smaller of x and i32[0x4d1e4c] x_upper_limit (signed)     # the upper limit is applied last, so it wins when the limits cross ; 0x435222-0x435239
i32 y = the larger of argument 2 and i32[0x4d1e50] y_lower_limit (signed)     # kept in argument 2's place ; 0x43523c-0x435253
y = the smaller of y and i32[0x4d1e54] y_upper_limit (signed) ; 0x435256-0x43526d
i32[0x47a70c] isometric_origin_x = x                         ; 0x435270-0x435273
i32[0x47a710] isometric_origin_y = y                         ; 0x435278-0x43527b
frame pop ebp; ret 8                                         ; 0x435280-0x435281
```
