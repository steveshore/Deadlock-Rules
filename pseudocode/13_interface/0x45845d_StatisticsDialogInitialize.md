# 0x45845d StatisticsDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45845d |
| Name | StatisticsDialogInitialize |
| Range | 0x45845d-0x4584b5 88 sha256:46e6b70fedb10919e141d724478d02ed5fb1dd464042fd9c80a725bad16a17a5 |
| System | 13 |
| File | 13_interface/0x45845d_StatisticsDialogInitialize.md |
| Status | written |
| Build order | 3 |
| Tracker | 1937 |
| Rules | UI U7 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (Statistics, template 13400) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x4af054:u32 Statistics opened before in this run (0 or 1); 0x47fa78:ptr local player record (+ 2 u8 race) |
| Writes | 0x57eb58:u32 Statistics list window handle; 0x4af04c:u32 Statistics race filter (first opening only); 0x4af054:u32 Statistics opened before in this run (1) |
| Random | none |
| Calls | 0x465a61; 0x457fdd StatisticsDialogRaceBoxesTick; 0x457f9c StatisticsDialogKindBoxesTick; 0x45803b StatisticsDialogListFill; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x458d61 StatisticsDialogProcedure |
| Data | dialogs.json#dialogs.13400 |
| Tests |  |

## What it does

Initializes Statistics (13400): keeps the handle of list 6, and at the first opening in a program run sets the race filter to the local colony's race alone. It then ticks the race boxes and view boxes, builds the list and centers the box.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x45845d-0x458460
ptr dialog = argument 1                                          ; 0x458461
u32[0x57eb58] statistics_list_window = GetDlgItem 0x465a61(dialog, 6)     # control 6, the list ; 0x458464-0x45846c
if u32[0x4af054] statistics_opened_before == 0     # first opening in this run of the program ; 0x458471-0x458478
    ptr local_player_record = u32[0x47fa78]                      ; 0x45847a
    u32[0x4af04c] race_filter = 1 << u8[local_player_record + 0x2]     # only the local colony's race; a 32-bit shift ; 0x45847f-0x458489
    u32[0x4af054] statistics_opened_before = 1                   ; 0x45848e
end
StatisticsDialogRaceBoxesTick 0x457fdd(dialog)     # boxes 10 to 17 ; 0x458498-0x458499
StatisticsDialogKindBoxesTick 0x457f9c(dialog)     # boxes 18 to 22 ; 0x45849e-0x45849f
StatisticsDialogListFill 0x45803b(dialog)     # builds the list  ; 0x4584a4-0x4584a5
DialogPlaceCenteredUpperThird 0x441339(dialog)                   ; 0x4584aa-0x4584ab
frame pop ebx; pop ebp; ret 4                                    ; 0x4584b0-0x4584b2
```
