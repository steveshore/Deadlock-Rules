# 0x445e6d ReceiveColonyTaxLevel
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445e6d |
| Name | ReceiveColonyTaxLevel |
| Range | 0x445e6d-0x445e95 40 sha256:77b135d1ab885c8da5ada4d87b3fee204f24f046c666d9b686221a22ef029c41 |
| System | 4 |
| File | 04_economy/0x445e6d_ReceiveColonyTaxLevel.md |
| Status | written |
| Build order | 21 |
| Tracker | 1525;125 |
| Rules | P10 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 33 record) |
| Returns | none (eax is left as 0x435d3e left it) |
| Reads | 0x4ed50c:i8 player records + 0 player number (0x25e-byte records, indexed by the command's player number); command + 0x10 (u16 player number), + 0x12 (u16 tax level) |
| Writes | none (0x435d3e writes) |
| Random | none |
| Calls | 0x435d3e ColonyTaxLevelApply |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 33, the colony-wide tax level (spec P10): it passes the player number stored in the player record that the command's player number (+ 0x10, zero-extended) picks, and the level (+ 0x12, zero-extended), to 0x435d3e.

## How it is used

Its only caller is the command receiver 0x44717a (command 33). The command is sent by 0x445e95.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x445e6d-0x445e6e
ptr command = argument 1                                         ; 0x445e70
ptr player = 0x4ed50c + zx16(u16[command + 0x10]) * 0x25e     # player record of the command's player number ; 0x445e73-0x445e7d
call 0x435d3e(sx8(i8[player + 0]), zx16(u16[command + 0x12]))     # ColonyTaxLevelApply(the record's own player number, tax level) ; 0x445e83-0x445e8c
frame pop ebp; ret 4                                             ; 0x445e91-0x445e92
```
