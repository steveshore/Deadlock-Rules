# 0x44517b MainWindowBadGameFileBoxShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44517b |
| Name | MainWindowBadGameFileBoxShow |
| Range | 0x44517b-0x445199 30 sha256:d30fcb33e5aaab6186fecb9aa2235484002dc040c37f498b58b84fc07b6c63f3 |
| System | 13 |
| File | 13_interface/0x44517b_MainWindowBadGameFileBoxShow.md |
| Status | written |
| Build order | 0 |
| Tracker | 1481 |
| Rules | UI U2 |
| Arguments | cdecl; none |
| Returns | none (eax holds MessageBoxA's result, not read) |
| Reads | 0x4dd8c4:u32 main window; 0x4a1a00:ptr text 'The game files have been corrupted or tampered with...'; 0x4a1a04:ptr text 'Bad Game File' |
| Writes | none |
| Random | none |
| Calls | 0x465959 |
| Called by | 0x445199 MainWindowProcedure |
| Data | strings.json#tables.string_pointers |
| Tests |  |

## What it does

Shows the Windows message box 'Bad Game File', owned by the main window, which says that the game files have been corrupted or tampered with; it has only an OK button.

## How it is used

Runs on the program's own message 0x7b0, which the tamper check 0x42fe65 sends; the window procedure returns 1 after it.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x44517b-0x44517c
MessageBoxA 0x465959(u32[0x4dd8c4] main_window, ptr[0x4a1a00] "The game files have been corrupted or tampered with...", ptr[0x4a1a04] "Bad Game File", 0)     # type 0: an OK button only ; 0x44517e-0x445192
frame pop ebp; ret                                           ; 0x445197-0x445198
```
