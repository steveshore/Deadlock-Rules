# 0x45d7d8 GlobalProductionDialogBarPaint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45d7d8 |
| Name | GlobalProductionDialogBarPaint |
| Range | 0x45d7d8-0x45d855 125 sha256:8965c9a4460b3cf7357b05d01395b6b38ccaae8bb62e4dc5782d5d6bedb7585c |
| System | 13 |
| File | 13_interface/0x45d7d8_GlobalProductionDialogBarPaint.md |
| Status | written |
| Build order | 3 |
| Tracker | 2027 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 4; window:ptr@[ebp+8] (a bar control, 20 to 34 of Global Production 13700) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x4af41c:text " " (one space), the bars' blank label, first 4 bytes; 0x4af420:u32 the label's last 4 bytes, 0; the control's user data (i32 value 0 to 100, or -1) |
| Writes | none |
| Random | none |
| Calls | 0x465935; 0x465989; 0x4659e9; 0x43a79a PanelPercentBarDrawOnDeviceContext; 0x4659a1 |
| Called by | 0x45d8fc GlobalProductionDialogBarWindowProcedure |
| Data | dialogs.json#dialogs.13700 |
| Tests |  |

## What it does

Paints one bar of the Global Production dialog from the value kept in the control's user data: a dark blue percent bar, or a full gray bar for -1, both with a blank label.

## Pseudocode

```
# client_rectangle is at [ebp - 0x58] (16 bytes), paint_record (PAINTSTRUCT, 0x40 bytes) at [ebp - 0x48], label (8 bytes) at [ebp - 0x8]
frame push ebp; mov ebp, esp; add esp, -0x58; push ebx; push esi ; 0x45d7d8-0x45d7df
ptr window = argument 1     # a bar control, 20 to 34 of Global Production 13700 ; 0x45d7e0
i32 value = GetWindowLongA 0x465935(window, -21)     # GWL_USERDATA: the bar's value, 0 to 100, or -1 for a gray bar ; 0x45d7e3-0x45d7eb
u32[label + 0x0] = u32[0x4af41c]     # the bars' text " " (one space) ; 0x45d7ed-0x45d7f3
u32[label + 0x4] = u32[0x4af420]     # the last 4 bytes of its 8, all 0 ; 0x45d7f6-0x45d7fc
GetClientRect 0x465989(window, address of client_rectangle) ; 0x45d7ff-0x45d804
ptr device_context = BeginPaint 0x4659e9(window, address of paint_record) ; 0x45d809-0x45d80e
if value == -1 ; 0x45d813-0x45d816
    PanelPercentBarDrawOnDeviceContext 0x43a79a(device_context, address of client_rectangle, 0x808080, 100, address of label)     # a full gray bar ; 0x45d818-0x45d82d
else
    PanelPercentBarDrawOnDeviceContext 0x43a79a(device_context, address of client_rectangle, 0x800000, value, address of label)     # a dark blue bar to value percent ; 0x45d82f-0x45d83e
end
EndPaint 0x4659a1(window, address of paint_record) ; 0x45d843-0x45d848
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x45d84d-0x45d852
```
