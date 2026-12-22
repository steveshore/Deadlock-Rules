# 0x458e5e EventLogDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x458e5e |
| Name | EventLogDialogInitialize |
| Range | 0x458e5e-0x458efa 156 sha256:671bc9ee54af284297526fec47aa30ee991a1bd01a08bdf0b881569ce81c88c5 |
| System | 13 |
| File | 13_interface/0x458e5e_EventLogDialogInitialize.md |
| Status | written |
| Build order | 1 |
| Tracker | 1945 |
| Rules | UI U7.1 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (Event Log, template 10100) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x4a18f8:ptr text "Events for turn %d"; 0x4ed500:u32 turn number; 0x5720d8:i32 message log count; 0x4af070:text "A" (the address is passed only) |
| Writes | the 512-byte local title text (ebp-0x200) |
| Random | none |
| Calls | 0x461e8c; 0x465aaf; 0x465a61; 0x465a73; 0x4659f5; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x458f68 EventLogDialogProcedure |
| Data | dialogs.json#dialogs.10100; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Initializes the Event Log dialog (10100): titles it "Events for turn N" with the current turn, empties list 6 and adds one row per entry of this turn's message log, with the log entry number as its item data. It then selects the first row and centers the box.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x200; push ebx; push esi     # 512 bytes of locals: title_text at [ebp - 0x200] ; 0x458e5e-0x458e68
ptr dialog = argument 1                                          ; 0x458e69
call 0x461e8c(address of title_text, u32[0x4a18f8] "Events for turn %d", u32[0x4ed500] turn_number)     # C runtime sprintf; cdecl, the caller removes 12 bytes ; 0x458e6c-0x458e84
SetWindowTextA 0x465aaf(dialog, address of title_text)           ; 0x458e87-0x458e8f
ptr list = GetDlgItem 0x465a61(dialog, 6)     # control 6, the list ; 0x458e94-0x458e97
SendMessageA 0x465a73(list, 0x184, 0, 0)     # LB_RESETCONTENT: empties the list ; 0x458e9c-0x458ea6
i32 entry = 0                                                    ; 0x458eab
while entry < i32[0x5720d8] message_log_count (signed)     # tested before each pass; the jump at 0x458ead enters the loop at this test ; 0x458ead, 0x458ed3-0x458ed9
    i32 row = SendDlgItemMessageA 0x4659f5(dialog, 6, 0x180, 0, 0x4af070 "A")     # LB_ADDSTRING: every row gets the same text "A", which the row drawing 0x458efa does not show; returns the row number ; 0x458eaf-0x458ebe
    SendDlgItemMessageA 0x4659f5(dialog, 6, 0x19a, row, entry)     # LB_SETITEMDATA: the row's item data is the log entry number ; 0x458ec3-0x458ecd
    entry = entry + 1                                            ; 0x458ed2
end
SendDlgItemMessageA 0x4659f5(dialog, 6, 0x186, 0, 0)     # LB_SETCURSEL: selects row 0 ; 0x458edb-0x458ee7
DialogPlaceCenteredUpperThird 0x441339(dialog)                   ; 0x458eec-0x458eed
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4             ; 0x458ef2-0x458ef7
```
