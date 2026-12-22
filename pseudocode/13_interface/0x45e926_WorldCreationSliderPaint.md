# 0x45e926 WorldCreationSliderPaint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45e926 |
| Name | WorldCreationSliderPaint |
| Range | 0x45e926-0x45ea17 241 sha256:1273776cc12ab8514df9758df856411400e7c5648f7c950387b813fc350c8cbf |
| System | 13 |
| File | 13_interface/0x45e926_WorldCreationSliderPaint.md |
| Status | written |
| Build order | 3 |
| Tracker | 2053 |
| Rules | UI U6.1; F18.1 |
| Arguments | stdcall ret 4; window:ptr@[ebp+8] (a World Creation slider control, ids 16 to 23) |
| Returns | none |
| Reads | 0x4af45c:i16 slider minimum (8 rows of 14 bytes, row = control id - 16; rows Width, Height, Territory Size, Oceans, Plains, Forests, Marshes, Mountains); 0x4af45e:i16 slider maximum; 0x4af460:i16 slider value; 0x4af464:u16 percent sign flag (1 on rows 3 to 7); 0x4af4cc:text "%d"; 0x4af4cf:text "%" |
| Writes | none (the control's pixels, through 0x43a79a) |
| Random | none |
| Calls | 0x465935; 0x465989; 0x4659e9; 0x461e8c; 0x45f37c; 0x43a79a PanelPercentBarDrawOnDeviceContext; 0x4659a1 |
| Called by | 0x45ea7d WorldCreationSliderWindowProcedure |
| Data | dialogs.json |
| Tests |  |

## What it does

Paints a World Creation slider (UI U6.1, F18.1) as a dark blue (0x800000) percent bar filled to (value - minimum) x 100 / (maximum - minimum), rounded toward zero, with Oceans (row 3) on a 0 to 100 scale instead of its 0 to 75, labeled with the value, followed by "%" on the five terrain sliders.

## How it is used

Run on WM_PAINT by the slider window procedure 0x45ea7d, which World Creation's initialization 0x45ead6 gives to controls 16 to 23.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x64; push ebx; push esi; push edi ; 0x45e926-0x45e92e
ptr window = argument 1     # the slider control                ; 0x45e92f
# Slider rows: 0x4af45c + 14 x row: +0 i16 minimum, +2 i16 maximum (0x4af45e), +4 i16 value (0x4af460), +8 u16 percent sign flag (0x4af464)
i32 row = GetWindowLongA 0x465935(window, -12) - 16     # GWL_ID: control ids 16 to 23 are rows 0 to 7 ; 0x45e932-0x45e93c
if row == 3     # Oceans                                         ; 0x45e93f-0x45e942
    i32 span = 100     # drawn on a 0 to 100 scale, though its maximum is 75 ; 0x45e944-0x45e949
else
    span = sx16(i16[0x4af45e + row * 14]) - sx16(i16[0x4af45c + row * 14])     # maximum - minimum ; 0x45e94b-0x45e969
end
i32 percent = (sx16(i16[0x4af460 + row * 14]) - sx16(i16[0x4af45c + row * 14])) * 100 / span     # (value - minimum) x 100, signed, lower 32 bits kept; divided signed, rounds toward zero, quotient kept; local_0x4 ; 0x45e96b-0x45e991
GetClientRect 0x465989(window, address of local_0x54)     # the bar rectangle ; 0x45e994-0x45e999
ptr device_context = BeginPaint 0x4659e9(window, address of local_0x44) ; 0x45e99e-0x45e9a8
call 0x461e8c(address of local_0x64, 0x4af4cc "%d", sx16(i16[0x4af460 + row * 14]))     # C runtime sprintf of the value into the local text; cdecl, caller removes 12 bytes ; 0x45e9aa-0x45e9c8
if u16[0x4af464 + row * 14] != 0     # percent sign flag: rows 3 to 7, the terrains ; 0x45e9cb-0x45e9db
    call 0x45f37c(address of local_0x64, 0x4af4cf "%")     # C runtime strcat: appends "%"; cdecl, caller removes 8 bytes ; 0x45e9dd-0x45e9eb
end
PanelPercentBarDrawOnDeviceContext 0x43a79a(device_context, address of local_0x54, 0x800000, percent, address of local_0x64)     # dark blue bar, the text centered over it ; 0x45e9ee-0x45e9ff
EndPaint 0x4659a1(window, address of local_0x44)                 ; 0x45ea04-0x45ea09
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x45ea0e-0x45ea14
```
