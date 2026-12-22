# 0x457f9c StatisticsDialogKindBoxesTick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x457f9c |
| Name | StatisticsDialogKindBoxesTick |
| Range | 0x457f9c-0x457fdd 65 sha256:6ff81aacf154168ef817e663277475d041d94c89caf55c36029f2ac2e44f31ad |
| System | 13 |
| File | 13_interface/0x457f9c_StatisticsDialogKindBoxesTick.md |
| Status | written |
| Build order | 0 |
| Tracker | 1934 |
| Rules | UI U7 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (Statistics, template 13400) |
| Returns | none (eax holds what the last CheckDlgButton returned) |
| Reads | 0x4af050:u32 Statistics view options (bit n = check box 18 + n; 0x1f, all five, in the file) |
| Writes | none |
| Random | none |
| Calls | 0x4659e3 |
| Called by | 0x45845d StatisticsDialogInitialize; 0x45858f StatisticsDialogCommand |
| Data | dialogs.json#dialogs.13400 |
| Tests |  |

## What it does

Ticks or clears the five kind check boxes 18 to 22 of Statistics (13400) from the kind filter 0x4af050, bit n giving box 18 + n.

## How it is used

Called by the initialization 0x45845d and after a kind box is clicked (0x458659, which first flips that bit), each time followed by a rebuild of the list.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x457f9c-0x457fa0
ptr dialog = argument 1                                          ; 0x457fa1
i32 view = 0     # 0 to 4: check boxes 18 to 22                  ; 0x457fa4
while view < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x457fd2-0x457fd5
    if ((1 << view) & u32[0x4af050] view_options) != 0           ; 0x457fa6-0x457fb5
        CheckDlgButton 0x4659e3(dialog, view + 18, 1)     # ticks the box ; 0x457fb7-0x457fc3
    else
        CheckDlgButton 0x4659e3(dialog, view + 18, 0)     # clears the box ; 0x457fc5-0x457fcc
    end
    # the template has no control 21, so the call for view 3 changes nothing
    view = view + 1                                              ; 0x457fd1
end
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x457fd7-0x457fda
```
