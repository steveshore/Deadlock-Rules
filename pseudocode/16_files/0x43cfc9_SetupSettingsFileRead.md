# 0x43cfc9 SetupSettingsFileRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43cfc9 |
| Name | SetupSettingsFileRead |
| Range | 0x43cfc9-0x43d049 128 sha256:1b3081fd89f09609651c2e307246808745f5660b37c3aeaa95a2d28f56607d32 |
| System | 16 |
| File | 16_files/0x43cfc9_SetupSettingsFileRead.md |
| Status | written |
| Build order | 2 |
| Tracker | 1305 |
| Rules | F29.2 |
| Arguments | cdecl; none |
| Returns | i32@eax 1 when 134 bytes were read and the record starts with "DEAD" (even when the apply 0x43ce4f then refuses the version); 0 when the file cannot be opened, is shorter or has another start; neither caller reads it |
| Reads | 0x47f3cc file name text "DEADLOCK.PRF"; 0x4dd7f4:u32 settings file record + 0x0 magic ("DEAD" = 0x44414544) |
| Writes | 0x4dd7f4-0x4dd87a settings file record, 134 bytes (read from the file, or filled from the current settings by 0x43ccf8 when the file cannot be opened); the settings the apply 0x43ce4f sets |
| Random | none |
| Calls | 0x46582d; 0x465827; 0x43ce4f SetupSettingsFileRecordApply; 0x46590b; 0x43ccf8 SetupSettingsFileRecordFill |
| Called by | 0x43cb4e StartupIntroductionAndSettingsFileLoad; 0x43ddcd SetupStateFourteenLoadGame |
| Data | save_layout.json#settings_file |
| Tests |  |

## What it does

Opens DEADLOCK.PRF (OPEN_EXISTING) and reads 134 bytes into the settings file record 0x4dd7f4; when all 134 were read and the record starts with "DEAD" it applies the record to the settings (0x43ce4f) and returns 1, else it closes the file and returns 0 with the settings unchanged. When the file cannot be opened the record is filled from the current settings (0x43ccf8) and 0 is returned.

## How it is used

Called at startup (0x43cb85 in the introduction routine, main-routine call 13) and by setup state 14 when Load Game loads nothing (0x43ddfe); neither reads the result.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi     # push ecx makes the local bytes_read at [ebp-4] ; 0x43cfc9-0x43cfce
i32 result = 0                                                   ; 0x43cfcf
u32 file = CreateFileA 0x46582d(0x47f3cc "DEADLOCK.PRF", 0x80000000 GENERIC_READ, 0 no sharing, 0 no security, 3 OPEN_EXISTING, 0x8000000 FILE_FLAG_SEQUENTIAL_SCAN, 0 no template) ; 0x43cfd1-0x43cfed
if file == -1     # INVALID_HANDLE_VALUE: no file, or it cannot be opened ; 0x43cfef-0x43cff2
    SetupSettingsFileRecordFill 0x43ccf8(0x4dd7f4)     # fill the settings file record from the current settings ; 0x43d038-0x43d03d
    return 0                                                     ; 0x43d042
end
ReadFile 0x465827(file, 0x4dd7f4, 0x86, address of u32 bytes_read, 0)     # 134 bytes into the settings file record; the call's own result is not read ; 0x43cff4-0x43d005
if u32 bytes_read == 0x86 and u32[0x4dd7f4] == 0x44414544     # 134 bytes read, and record +0 is "DEAD" ; 0x43d00a-0x43d01d
    SetupSettingsFileRecordApply 0x43ce4f(0x4dd7f4)     # checks "DEAD" and the version 0x131 itself; its result is not read ; 0x43d01f-0x43d024
    result = 1                                                   ; 0x43d029
end
CloseHandle 0x46590b(file)                                       ; 0x43d02e-0x43d02f
return result     # jumps to the frame exit                      ; 0x43d034-0x43d036
frame pop esi; pop ebx; pop ecx; pop ebp; ret                    ; 0x43d044-0x43d048
```
