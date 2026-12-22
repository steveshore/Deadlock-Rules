# 0x446309 ReceiveSkirineenInformationPurchase
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446309 |
| Name | ReceiveSkirineenInformationPurchase |
| Range | 0x446309-0x44632e 37 sha256:63475537abb68dc782bf96fa2ad2ed673a1a0e055884f89d62b36e456e820388 |
| System | 10 |
| File | 10_missions_events/0x446309_ReceiveSkirineenInformationPurchase.md |
| Status | written |
| Build order | 4 |
| Tracker | 1543;134 |
| Rules | Formulas 14 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command record of command 44) |
| Returns | none (eax is left as 0x45dbb8 left it) |
| Reads | command + 0x10 (u16 player number), + 0x12 (u16 territory number); 0x4ed50c:player records of 0x25e bytes (the address is used as a number) |
| Writes | none (through 0x45dbb8) |
| Random | none |
| Calls | 0x45dbb8 SkirineenInformationPurchaseApply |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receiver of command 44, a Skirineen information purchase: passes the buyer's player record (command + 0x10) and the territory number (command + 0x12) to 0x45dbb8.

## Pseudocode

```
frame push ebp; mov ebp, esp                                           ; 0x446309-0x44630a
ptr command = argument 1     # command record                      ; 0x44630c
ptr player = 0x4ed50c + zx16(u16[command + 0x10]) * 0x25e     # player record of the buyer (+ 0x10 player number) ; 0x44630f-0x446319
i32 territory_number = zx16(u16[command + 0x12])     # + 0x12 territory number ; 0x44631f
SkirineenInformationPurchaseApply 0x45dbb8(player, territory_number)     ; 0x446323-0x446325
frame pop ebp; ret 4     # eax is left as 0x45dbb8 left it          ; 0x44632a-0x44632b
```
