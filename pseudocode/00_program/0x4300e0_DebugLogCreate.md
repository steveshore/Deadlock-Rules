# 0x4300e0 DebugLogCreate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4300e0 |
| Name | DebugLogCreate |
| Range | 0x4300e0-0x430140 96 sha256:d88eee897d730e6accb266885951751e58a1663f9cd2d8353e268feb69ecee84 |
| System | 0 |
| File | 00_program/0x4300e0_DebugLogCreate.md |
| Status | written |
| Build order | 0 |
| Tracker | 1022;151 |
| Rules | UI U6.6 |
| Arguments | cdecl; none |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x47fb44:i32 settings file version (0x131 in v1.31); 0x47a254 the file name text 'DEBUG.TXT'; 0x47a25e the text 'w' (file mode: create anew); 0x47a260 the text 'Debug Messages Received'; 0x47a279 the text 'Deadlock v%d.%d%d' (all four addresses are passed only) |
| Writes | the file DEBUG.TXT (created anew) |
| Random | none |
| Calls | 0x46162c; 0x461658; 0x46130c |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | strings.json#tables.code_literals; strings.json#tables.one_character_texts |
| Tests |  |

## What it does

Creates DEBUG.TXT anew and writes 'Debug Messages Received', 'Deadlock v1.31' (the number from the version 0x47fb44: bits 8 and up, bits 4 to 7, bits 0 to 3) and an empty line. When the file cannot be opened nothing is written.

## How it is used

Main routine call 1 (0x442e13), so every run starts a new debug log; later writes append (0x430140, 0x43018d).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x4300e0-0x4300e3
ptr file = call 0x46162c(0x47a254 "DEBUG.TXT", 0x47a25e "w")     # C runtime fopen: a new, empty file; cdecl, the caller removes 8 bytes ; 0x4300e4-0x4300f6
if file != 0                                                 ; 0x4300f8-0x4300fa
    call 0x461658(file, 0x47a260 "Debug Messages Received\n")     # C runtime fprintf; cdecl ; 0x4300fc-0x430107
    call 0x461658(file, 0x47a279 "Deadlock v%d.%d%d\n\n", i32[0x47fb44] version >> 8 (signed, rounds toward minus infinity), (i32[0x47fb44] >> 4 (signed, rounds toward minus infinity)) & 0xf, i32[0x47fb44] & 0xf)     # C runtime fprintf: 0x131 gives "Deadlock v1.31" and an empty line ; 0x43010a-0x430133
    call 0x46130c(file)     # C runtime fclose; pop ecx removes the argument ; 0x430136-0x43013c
end
frame pop ebx; pop ebp; ret                                  ; 0x43013d-0x43013f
```
