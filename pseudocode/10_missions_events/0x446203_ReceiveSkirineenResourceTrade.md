# 0x446203 ReceiveSkirineenResourceTrade
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446203 |
| Name | ReceiveSkirineenResourceTrade |
| Range | 0x446203-0x446234 49 sha256:61ce08deb1db4115cb39f9769d062a15ec3294182a3fb23ea2837db7f6ce662b |
| System | 10 |
| File | 10_missions_events/0x446203_ReceiveSkirineenResourceTrade.md |
| Status | written |
| Build order | 11 |
| Tracker | 1537;131 |
| Rules | Formulas 14 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 41 record) |
| Returns | none (eax is left as 0x426620 left it) |
| Reads | command + 0x10 (u16 trader's player number), + 0x12 (u16 resource number), + 0x14 (i16 amount, a sale negative), + 0x16 (u16 territory number); 0x4ed50c:player records of 0x25e bytes (the address is used as a number to form the record address) |
| Writes | none (SkirineenResourceTradeApply 0x426620 writes) |
| Random | none |
| Calls | 0x426620 SkirineenResourceTradeApply |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 41, a Skirineen resource trade (spec Formulas 14, .79735): turns the trader's player number into the player record and runs SkirineenResourceTradeApply 0x426620 with the resource, the amount (signed 16 bits) and the territory number.

## How it is used

Its only caller is the command receiver 0x44717a (command 41). The command is sent by SendSkirineenResourceTrade 0x446234, which also runs 0x426620 itself on the trader's machine.

## Pseudocode

```
frame push ebp; mov ebp, esp; push esi                          ; 0x446203-0x446206
ptr command = argument 1     # command 41 record                ; 0x446207
ptr player = 0x4ed50c + zx16(u16[command + 0x10]) * 0x25e     # + 0x10 trader's player number; player records of 0x25e bytes ; 0x44620a-0x446214
i32 resource = zx16(u16[command + 0x12])     # + 0x12 resource number ; 0x44621a
i32 amount = sx16(i16[command + 0x14])     # + 0x14 amount, signed 16 bits; a sale is negative ; 0x44621e
i32 territory = zx16(u16[command + 0x16])     # + 0x16 territory number ; 0x446222
SkirineenResourceTradeApply 0x426620(player, resource, amount, territory)     ; 0x446226-0x44622a
frame pop esi; pop ebp; ret 4     # returns nothing; eax is left as 0x426620 left it ; 0x44622f-0x446231
```
