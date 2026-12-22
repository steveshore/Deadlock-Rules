# 0x45c6c7 LandingDialogPickingPlayerShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45c6c7 |
| Name | LandingDialogPickingPlayerShow |
| Range | 0x45c6c7-0x45c7b5 238 sha256:fe1e3c467efcc6880933b308daf19b79db2cf3a1cf0d04a8f18926d611df1211 |
| System | 13 |
| File | 13_interface/0x45c6c7_LandingDialogPickingPlayerShow.md |
| Status | written |
| Build order | 8 |
| Tracker | 2004 |
| Rules | UI U6 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of Select Your Landing Site 9875) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x57f5e4:u32 landing picker; 0x4dd920:u32 local player; 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4a1068:ptr race name texts (7, by race); 0x4a14d0:ptr text "%s colony leader, please select your landing site."; 0x4a14d4:ptr text "Please wait while the %s colony leader chooses a landing site..."; 0x4af2b0:ptr race movie names "MISC\RACE_xx.SMK" (7, by race) |
| Writes | none (its local text of 0x400 bytes only; the pick is prepared by 0x45c66a) |
| Random | none |
| Calls | 0x45c66a LandingPickPrepare; 0x461e8c; 0x465a61; 0x4659ad; 0x4412dd DialogDefaultButtonSet; 0x454013 MoviePopUpWindowOpenAndPlay; 0x465a55 |
| Called by | 0x45c7b5 LandingPickerAdvance; 0x45c91e LandingDialogInitialize |
| Data | strings.json#tables.string_pointers; audio_video.json#tables.race_movies_2; races.csv; dialogs.json#dialogs.9875 |
| Tests |  |

## What it does

Shows whose turn it is to pick a landing site: it prepares the pick, writes the prompt with the picking colony's race name into control 8 and plays that race's movie as a pop-up. OK is enabled and the default button only when the local player picks; otherwise it is disabled and Advice is the default.

## How it is used

Called by LandingDialogInitialize 0x45c91e for the first picker and by LandingPickerAdvance 0x45c7b5 each time the turn passes to the next colony, computer colonies included.

## Pseudocode

```
# prompt is a 0x400-byte text at [ebp - 0x400]
frame push ebp; mov ebp, esp; add esp, -0x400; push ebx ; 0x45c6c7-0x45c6d0
ptr dialog = argument 1     # window of Select Your Landing Site (9875) ; 0x45c6d1
if u32[0x57f5e4] == u32[0x4dd920]     # 0x57f5e4 landing picker, 0x4dd920 local player ; 0x45c6d4-0x45c6df
    LandingPickPrepare 0x45c66a()     # marks the barred territories and the first pick ; 0x45c6e1
    i32 race = sx8(i8[0x4ed50e + u32[0x57f5e4] * 0x25e])     # player records + 2 race ; 0x45c6e6-0x45c6f0
    call 0x461e8c(address of prompt, u32[0x4a14d0] "%s colony leader, please select your landing site.", u32[0x4a1068 + race * 4])     # C runtime sprintf with the race name; cdecl ; 0x45c6f8-0x45c711
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 1), 1)     # enables OK ; 0x45c714-0x45c71f
    DialogDefaultButtonSet 0x4412dd(dialog, 1)     # OK ; 0x45c724-0x45c72c
else
    LandingPickPrepare 0x45c66a() ; 0x45c72e
    race = sx8(i8[0x4ed50e + u32[0x57f5e4] * 0x25e]) ; 0x45c733-0x45c73d
    call 0x461e8c(address of prompt, u32[0x4a14d4] "Please wait while the %s colony leader chooses a landing site...", u32[0x4a1068 + race * 4])     # C runtime sprintf with the race name; cdecl ; 0x45c745-0x45c75e
    DialogDefaultButtonSet 0x4412dd(dialog, 9)     # Advice ; 0x45c761-0x45c764
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 1), 0)     # disables OK ; 0x45c769-0x45c774
end
race = sx8(i8[0x4ed50e + u32[0x57f5e4] * 0x25e]) ; 0x45c781-0x45c78b
MoviePopUpWindowOpenAndPlay 0x454013(u32[0x4af2b0 + race * 4], 0, 1, 0, 0)     # the race's movie "MISC\RACE_xx.SMK"; place 0, pop-up 1, close at end 0, no caption ; 0x45c779-0x45c77f, 0x45c793-0x45c79a
SetDlgItemTextA 0x465a55(dialog, 8, address of prompt)     # control 8, the prompt ; 0x45c79f-0x45c7a9
frame pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x45c7ae-0x45c7b2
```
