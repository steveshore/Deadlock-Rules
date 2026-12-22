# 0x430140 DebugLogLineWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430140 |
| Name | DebugLogLineWrite |
| Range | 0x430140-0x43018d 77 sha256:e78cf80e4a8512bc0bf3ed99453bf552e8c265f3847183f7915340efef5f71f6 |
| System | 0 |
| File | 00_program/0x430140_DebugLogLineWrite.md |
| Status | written |
| Build order | 0 |
| Tracker | 1023 |
| Rules |  |
| Arguments | stdcall ret 4; text:ptr@[ebp+8] (the text to write, ended by a 0) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x4ed500:u32 turn number; 0x47a254 the file name text 'DEBUG.TXT'; 0x47a28d the text 'a' (file mode: append); 0x47a28f the text 'Turn %3d: '; 0x47a29a the text '%s' with a new line (all four addresses are passed only) |
| Writes | the file DEBUG.TXT (one line added at its end) |
| Random | none |
| Calls | 0x46162c; 0x461658; 0x46130c |
| Called by | 0x430287 DebugLogMessageWrite; 0x430477 SystemInformationDebugLogWrite; 0x442dd1 MainRoutineAndTurnLoop |
| Data | strings.json#tables.code_literals; strings.json#tables.one_character_texts |
| Tests |  |

## What it does

Adds one line to the end of DEBUG.TXT: 'Turn n: ' with the turn number in at least three places, then the given text. When the file cannot be opened the line is lost without a message.

## How it is used

The main routine calls it directly for the startup step labels, and 0x430477 for the system figures; every other routine goes through 0x430287.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x430140-0x430143
ptr file = call 0x46162c(0x47a254 "DEBUG.TXT", 0x47a28d "a")     # C runtime fopen: append at the end; cdecl, the caller removes 8 bytes ; 0x430144-0x430156
if file != 0                                                 ; 0x430158-0x43015a
    call 0x461658(file, 0x47a28f "Turn %3d: ", u32[0x4ed500] turn_number)     # C runtime fprintf; cdecl ; 0x43015c-0x43016d
    call 0x461658(file, 0x47a29a "%s\n", argument 1)     # C runtime fprintf: the text and a new line ; 0x430170-0x43017e
    call 0x46130c(file)     # C runtime fclose; pop ecx removes the argument ; 0x430181-0x430187
end
frame pop ebx; pop ebp; ret 4                                ; 0x430188-0x43018a
```
