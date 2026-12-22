# 0x43d049 SetupSettingsFileWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43d049 |
| Name | SetupSettingsFileWrite |
| Range | 0x43d049-0x43d0a8 95 sha256:d1a05d356def351903661063e6ce1f48b1c919d3082a8784992aacc6ff3aed74 |
| System | 16 |
| File | 16_files/0x43d049_SetupSettingsFileWrite.md |
| Status | written |
| Build order | 1 |
| Tracker | 1306;218 |
| Rules | F29.2 |
| Arguments | cdecl; none |
| Returns | i32@eax 1 when WriteFile reported 134 bytes written, else 0; when the file cannot be made the test reads an unset local (the old ecx value); the caller 0x44341c does not read it |
| Reads | 0x47f3cc file name text "DEADLOCK.PRF"; 0x4dd7f4-0x4dd87a settings file record, 134 bytes (after the fill) |
| Writes | 0x4dd7f4-0x4dd87a settings file record, filled from the current settings by 0x43ccf8; the file DEADLOCK.PRF (made anew, CREATE_ALWAYS) |
| Random | none |
| Calls | 0x43ccf8 SetupSettingsFileRecordFill; 0x46582d; 0x465851; 0x46590b |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | save_layout.json#settings_file |
| Tests |  |

## What it does

Fills the settings file record 0x4dd7f4 from the current settings (0x43ccf8), then makes DEADLOCK.PRF anew (CREATE_ALWAYS) and writes the 134-byte record to it; returns 1 when 134 bytes were written.

## How it is used

Called once by the main routine after the game ends (call 68, 0x44341c), before the game is closed (UI U1.5).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx     # push ecx makes the local bytes_written at [ebp-4]; it keeps whatever ecx held until WriteFile sets it ; 0x43d049-0x43d04d
SetupSettingsFileRecordFill 0x43ccf8(0x4dd7f4)     # fill the settings file record from the current settings ; 0x43d04e-0x43d053
u32 file = CreateFileA 0x46582d(0x47f3cc "DEADLOCK.PRF", 0x40000000 GENERIC_WRITE, 0 no sharing, 0 no security, 2 CREATE_ALWAYS, 0x8000000 FILE_FLAG_SEQUENTIAL_SCAN, 0 no template) ; 0x43d058-0x43d074
if file != -1     # INVALID_HANDLE_VALUE: the file cannot be made ; 0x43d076-0x43d079
    WriteFile 0x465851(file, 0x4dd7f4, 0x86, address of u32 bytes_written, 0)     # 134 bytes; the call's own result is not read ; 0x43d07b-0x43d08c
    CloseHandle 0x46590b(file)                                   ; 0x43d091-0x43d092
end
return (bytes_written == 0x86) ? 1 : 0     # sete al; and eax, 1. When the file cannot be made, bytes_written is the old value of ecx ; 0x43d097-0x43d0a1
frame pop ebx; pop ecx; pop ebp; ret                             ; 0x43d0a4-0x43d0a7
```
