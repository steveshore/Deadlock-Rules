# 0x42670a SkirineenResourceTradeDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42670a |
| Name | SkirineenResourceTradeDialogInitialize |
| Range | 0x42670a-0x4267b6 172 sha256:ab6090cc277a92fe4088dd41b24d891ba9c424a8c0642c46ec95077b41dbb694 |
| System | 13 |
| File | 13_interface/0x42670a_SkirineenResourceTradeDialogInitialize.md |
| Status | written |
| Build order | 1 |
| Tracker | 862 |
| Rules | Skirineen prices (.79735) |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the Black Market Resources dialog 13900) |
| Returns | none (eax holds the last call's result) |
| Reads | 0x478014:i32 current territory number; 0x4f2458:address territory records + 0x3a, 11 stock 16-bit values (slot 0, then resources 1 to 10; territory n at 0x4f241e + 0x6ce x n + 0x3a), copied as 44 bytes; 0x4bf6f8:address the trade dialog's opening copy (the source of the second copy); 0x47fa78:ptr local player record (+0 u8 player number, +0xc credits); 0x4f243e:u8 territory records + 0x20 owner (0x6ce bytes each); 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a1460:ptr text "You cannot buy or sell resources from a territory that you do not own. ..."; 0x481bbc: picture record passed as the fifth argument of the message box 0x45a5fc (not read here) |
| Writes | 0x4bf6f8:i32 the trade dialog's table as it was when the dialog opened, 11 entries (entry 0 is the territory's slot +0x3a, not the credits; entries 1 to 10 the stocks); 0x4bf724:i32 working table of the trade dialog, 11 entries (entry 0 the local player's credits, entries 1 to 10 the stocks) |
| Random | none |
| Calls | 0x45f2dc; 0x45a5fc MessageBoxShow; 0x4659a7; 0x4266b9 SkirineenResourceTradeDialogRowTextSet; 0x426687 SkirineenDialogTreasuryTextSet; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x426b88 SkirineenResourceTradeDialogProcedure |
| Data | dialogs.json |
| Tests |  |

## What it does

Opens the Black Market Resources dialog 13900 (spec Skirineen prices .79735): copies the current territory's 11 stock 16-bit values into the opening copy 0x4bf6f8 and the working copy 0x4bf724, puts the local player's credits in entry 0 of the working copy; then, when the territory's owner is not the local player, shows Oolan's refusal and ends the dialog with 0, else fills the ten resource rows (0x4266b9) and the treasury line (0x426687) and places the dialog centered in the upper third.

## How it is used

Called by the dialog procedure 0x426b88 when the dialog opens; the copies are made before the owner test, so they are also made for a territory that is refused.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x42670a-0x42670e
ptr dialog = argument 1     # the Black Market Resources dialog 13900 ; 0x42670f
ptr stocks = u32[0x478014] current territory number * 0x6ce + 0x4f2458     # territory record + 0x3a: 11 stock 16-bit values (slot 0, then resources 1 to 10); product signed, lower 32 bits kept ; 0x426712-0x426724
memcpy 0x45f2dc(0x4bf6f8, stocks, 0x2c)     # the opening copy: 44 bytes, 11 values; C runtime, cdecl ; 0x426725-0x42672f
memcpy 0x45f2dc(0x4bf724, 0x4bf6f8, 0x2c)     # the working copy ; 0x426732-0x426743
u32[0x4bf724] working table entry 0 = u32[u32[0x47fa78] local player record + 0xc]     # credits replace slot 0 in the working copy only ; 0x426746-0x42674e
u8 owner = u8[u32[0x478014] * 0x367 * 2 + 0x4f243e]     # territory record + 0x20 owner; product signed, lower 32 bits kept ; 0x426753-0x42675d
if owner != u8[u32[0x47fa78] + 0]     # not the local player's number ; 0x426764-0x42676c
    MessageBoxShow 0x45a5fc(u32[0x4a1054] "Oolan's Advice", u32[0x4a1460] "You cannot buy or sell resources from a territory that you do not own. ...", 4, 0, 0x481bbc)     # buttons 4, advice 0, picture record 0x481bbc ; 0x42676e-0x426783
    EndDialog 0x4659a7(dialog, 0)                            ; 0x426788-0x42678b
    return     # jumps to the frame exit                     ; 0x426790
end
i32 row = 1                                                  ; 0x426792
while row < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42679f-0x4267a2
    SkirineenResourceTradeDialogRowTextSet 0x4266b9(dialog, row)     # resource row 1 to 10 ; 0x426797-0x426799
    row = row + 1                                            ; 0x42679e
end
SkirineenDialogTreasuryTextSet 0x426687(dialog)              ; 0x4267a4-0x4267a5
DialogPlaceCenteredUpperThird 0x441339(dialog)               ; 0x4267aa-0x4267ab
frame pop esi; pop ebx; pop ebp; ret 4                       ; 0x4267b0-0x4267b3
```
