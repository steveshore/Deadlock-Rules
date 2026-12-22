# 0x445841 ReceiveBuildingDemolish
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445841 |
| Name | ReceiveBuildingDemolish |
| Range | 0x445841-0x44587e 61 sha256:74b283f864ac9d8b5d5ab575ad6f65e733f83e8cdc7aefcef04632671267794b |
| System | 3 |
| File | 03_territories/0x445841_ReceiveBuildingDemolish.md |
| Status | written |
| Build order | 5 |
| Tracker | 1505;115 |
| Rules | G9 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 22 record) |
| Returns | none (eax is left as 0x428caa left it) |
| Reads | 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x4ed50c:player records of 0x25e bytes (the address is used as a number: the owner's record); command + 0x12 (u16 territory number), + 0x14 (u16 anchor square), + 0x16 (u16 unused value); territory + 0x20 (i8 owner) |
| Writes | none (0x428caa writes) |
| Random | none |
| Calls | 0x428caa BuildingDemolishWithRefund |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 22, demolishing a building (spec G9): it runs the demolition with refund 0x428caa for the command's territory and square, the refund going to the territory's current owner.

## How it is used

Called by the command receiver 0x44717a for command 22; the sender is 0x44587e. The command's player (+ 0x10) is not read.

## Pseudocode

```
frame push ebp; mov ebp, esp; push esi                           ; 0x445841-0x445844
ptr command = argument 1     # command 22 record               ; 0x445845
ptr territory = 0x4f241e + zx16(u16[command + 0x12]) * 0x6ce     # territory record by number; product signed, lower 32 bits kept ; 0x445848-0x445852
ptr owner = 0x4ed50c + sx8(i8[territory + 0x20]) * 0x25e     # player record of the territory's owner ; 0x445858-0x445862
BuildingDemolishWithRefund 0x428caa(owner, territory, zx16(u16[command + 0x14]), zx16(u16[command + 0x16]))     # + 0x14 square; + 0x16 the unused fourth value ; 0x445868-0x445874
frame pop esi; pop ebp; ret 4                                    ; 0x445879-0x44587b
```
