# 0x45dbb8 SkirineenInformationPurchaseApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45dbb8 |
| Name | SkirineenInformationPurchaseApply |
| Range | 0x45dbb8-0x45dc4f 151 sha256:e11d13df319a4f34cc71440110d244cdab9f79f29d87a40316895b7db418b584 |
| System | 10 |
| File | 10_missions_events/0x45dbb8_SkirineenInformationPurchaseApply.md |
| Status | written |
| Build order | 3 |
| Tracker | 2035 |
| Rules | Formulas 14 |
| Arguments | stdcall ret 8; player:ptr@[ebp+8] (player record of the buyer); territory:i32@[ebp+0xc] (territory number bought) |
| Returns | none (eax is left as the last call left it) |
| Reads | player + 0 (i8 player number), + 6 (i16 home territory number), + 0xc (i32 credits); 0x47fa78:u32 local player record pointer; 0x4a129c:u32 pointer to the format 'A secret transmission lets you view %s for the rest of this turn. ...'; 0x4a1298:u32 pointer to the title 'Done Deal'; 0x4f241e:territory records of 0x6ce bytes (the address is used as a number; + 0 name); 0x481b2c:message box frame record (16 bytes; the address is passed to 0x45a5fc) |
| Writes | player + 0xc (i32 credits, less 25); 0x4f2484:u8 seen level of a territory by player (territory + 0x66 + player number, 0x6ce bytes a territory) = 3; the deal log through 0x448491 |
| Random | none |
| Calls | 0x448491 SkirineenDealLogAdd; 0x461e8c; 0x45a5fc MessageBoxShow; 0x430287 DebugLogMessageWrite |
| Called by | 0x446309 ReceiveSkirineenInformationPurchase; 0x44632e SendSkirineenInformationPurchase |
| Data | dialogs.json; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Carries out a Skirineen information purchase (spec Formulas 14 .79735): with credits of 25 or more, the buyer's seen level of the territory (+ 0x66 + player number) becomes 3, 25 credits are taken, and the deal is logged (0x448491) at the buyer's home territory (player + 6) as kind 0, information; when the buyer is the local player a 'Done Deal' message box names the territory. With fewer than 25 credits it only writes 'Not enough cash in _SkirBlackInfo' to DEBUG.TXT (0x430287).

## How it is used

Called by the sender of command 44, 0x44632e (after sending the command, 0x446945), and by its receiver 0x446309.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x100; push ebx     # 256-byte local text buffer ; 0x45dbb8-0x45dbc1
ptr player = argument 1     # player record of the buyer          ; 0x45dbc2
if i32[player + 0xc] >= 25 (signed)     # credits                ; 0x45dbc5-0x45dbc9
{
    u8[0x4f2484 + argument 2 * 0x6ce + sx8(i8[player + 0])] = 3     # territory + 0x66 + player number: the buyer's seen level of the territory becomes 3 ; 0x45dbcb-0x45dbdc
    i32[player + 0xc] = i32[player + 0xc] - 25     # pay 25 credits  ; 0x45dbe0
    SkirineenDealLogAdd 0x448491(sx8(i8[player + 0]), sx16(i16[player + 6]), 0, 0)     # logged at the buyer's home territory (+ 6), kind 0 information, credits 0 ; 0x45dbe4-0x45dbf1
    if player == u32[0x47fa78]     # the local player's record     ; 0x45dbf6-0x45dbfc
    {
        call 0x461e8c(address of local_buffer, u32[0x4a129c], 0x4f241e + argument 2 * 0x6ce)     # sprintf: "A secret transmission lets you view %s ..." with the territory's name (record + 0); cdecl ; 0x45dbfe-0x45dc1e
        MessageBoxShow 0x45a5fc(u32[0x4a1298], address of local_buffer, 4, 0, 0x481b2c)     # message box "Done Deal", buttons 4, no advice, frame 0x481b2c; then to the exit ; 0x45dc21-0x45dc3c
    }
}
else
{
    DebugLogMessageWrite 0x430287(0x4af424 "Not enough cash in _SkirBlackInfo")     # DEBUG.TXT line ; 0x45dc3e-0x45dc43
}
frame pop ebx; mov esp, ebp; pop ebp; ret 8     # eax is left as the last step left it ; 0x45dc48-0x45dc4c
```
