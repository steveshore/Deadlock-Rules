# 0x45b834 RaceDialogPickerRecordAndPromptShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45b834 |
| Name | RaceDialogPickerRecordAndPromptShow |
| Range | 0x45b834-0x45b8cb 151 sha256:29fd8d85422cc6ef3523f8848a8ff1bf4142b0f016820d66d6611883926e8395 |
| System | 13 |
| File | 13_interface/0x45b834_RaceDialogPickerRecordAndPromptShow.md |
| Status | written |
| Build order | 1 |
| Tracker | 1985 |
| Rules | T4 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the Select Your Race window, 9800) |
| Returns | none |
| Reads | 0x57f2e0:i32 race-pick order count; 0x57f2e8:i32 race picker (player number of the colony picking now); 0x4dd920:i32 local player; 0x4a13b0:ptr text "Select which race you will command."; 0x4a13b4:ptr format text "Player #n is selecting a race." (n = picker + 1) |
| Writes | 0x57f2c4:i32 race-pick order list, 7 entries of 4 bytes (entry [count] = the race picker; no bound check); 0x57f2e0:i32 race-pick order count (one more) |
| Random | none |
| Calls | 0x461e8c; 0x465a61; 0x4659ad; 0x4412dd DialogDefaultButtonSet; 0x465a55 |
| Called by | 0x45b8cb RaceDialogPickerAdvance; 0x45ba81 RaceDialogInitialize |
| Data | none |
| Tests |  |

## What it does

Appends the current race picker to the race-pick order (0x57f2c4, which later sets the landing order) and sets the dialog's prompt line (control 8): for the local player "Select which race you will command." with OK enabled and made the default button, for anyone else "Player #n is selecting a race." (n = picker + 1) with OK disabled.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x80; push ebx       ; 0x45b834-0x45b83a
ptr dialog = argument 1     # the Select Your Race window      ; 0x45b83b
i32[0x57f2c4 + i32[0x57f2e0] * 4] = i32[0x57f2e8]     # race-pick order list [race-pick order count] = race picker; no bound check against the 7 entries ; 0x45b83e-0x45b849
i32[0x57f2e0] = i32[0x57f2e0] + 1     # race-pick order count  ; 0x45b850
# text: the 128-byte local text at ebp - 0x80
if i32[0x57f2e8] == i32[0x4dd920]     # the race picker is the local player ; 0x45b856-0x45b861
    call 0x461e8c(address of text, u32[0x4a13b0])     # C runtime sprintf: "Select which race you will command."; cdecl, caller removes 8 bytes ; 0x45b863-0x45b872
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 1), 1)     # OK enabled ; 0x45b875-0x45b880
    DialogDefaultButtonSet 0x4412dd(dialog, 1)     # OK is the default button ; 0x45b885-0x45b888
    go to show     # past the else branch                      ; 0x45b88d
else
    call 0x461e8c(address of text, u32[0x4a13b4], i32[0x57f2e8] + 1)     # C runtime sprintf: "Player #n is selecting a race." with n = picker + 1; cdecl, caller removes 12 bytes ; 0x45b88f-0x45b8a5
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 1), 0)     # OK disabled ; 0x45b8a8-0x45b8b3
end
show: SetDlgItemTextA 0x465a55(dialog, 8, address of text)     # control 8: the prompt line ; 0x45b8b8-0x45b8bf
frame pop ebx; mov esp, ebp; pop ebp; ret 4     # returns nothing ; 0x45b8c4-0x45b8c8
```
