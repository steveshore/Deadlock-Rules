# 0x426687 SkirineenDialogTreasuryTextSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x426687 |
| Name | SkirineenDialogTreasuryTextSet |
| Range | 0x426687-0x4266b9 50 sha256:f554138c0ab6a567699dd55b9a1fab69749cea69aa386386c8100e8c6a6d7ad8 |
| System | 13 |
| File | 13_interface/0x426687_SkirineenDialogTreasuryTextSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 860 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of Black Market Resources 13900 or of the mercenary dialog 12700) |
| Returns | none (eax is left as SetDlgItemTextA's result) |
| Reads | 0x4a147c:ptr text 'Your Treasury: %d cr.'; 0x4bf724:i32 working table of the trade dialog, 11 entries: entry 0, the credits |
| Writes | the 80-byte local text (ebp-0x50) |
| Random | none |
| Calls | 0x461e8c; 0x465a55 |
| Called by | 0x42670a SkirineenResourceTradeDialogInitialize; 0x42697a SkirineenResourceTradeDialogCommand; 0x427c82 SkirineenMercenaryDialogInitialize |
| Data | strings.json#tables.string_pointers; dialogs.json#dialogs.13900 |
| Tests |  |

## What it does

Sets text control 34 of the given dialog to the treasury line 'Your Treasury: n cr.' (format 0x4a147c) with the credits of the working copy, entry 0 of 0x4bf724.

## How it is used

Black Market Resources 13900 calls it at initialization 0x42670a and after each trade (0x42697a); the mercenary dialog initialization 0x427c82 calls it too, on template 12700, which has no control 34.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x50     # local_0x50 is the 80-byte text ; 0x426687-0x42668a
call 0x461e8c(address of local_0x50, u32[0x4a147c] "Your Treasury: %d cr.", i32[0x4bf724] working_credits)     # C runtime sprintf; entry 0 of the trade dialog's working table; cdecl, the caller removes 12 bytes ; 0x42668d-0x4266a2
SetDlgItemTextA 0x465a55(argument 1, 34, address of local_0x50)     # control 34 (0x22), the treasury line ; 0x4266a5-0x4266ae
frame mov esp, ebp; pop ebp; ret 4                           ; 0x4266b3-0x4266b6
```
