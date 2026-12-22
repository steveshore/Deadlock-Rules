# 0x4459c0 ReceiveAllWorkersHome
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4459c0 |
| Name | ReceiveAllWorkersHome |
| Range | 0x4459c0-0x4459e0 32 sha256:9ae8d36645713756331c430455000dd770c0c3c0dc6636c0dfb2db49264c0d53 |
| System | 6 |
| File | 06_buildings/0x4459c0_ReceiveAllWorkersHome.md |
| Status | written |
| Build order | 2 |
| Tracker | 1509;120 |
| Rules | B14; F33.16 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 27 record) |
| Returns | none (eax is left as 0x428168 left it) |
| Reads | 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); command + 0x12 (u16 territory number) |
| Writes | none (0x428168 writes) |
| Random | none |
| Calls | 0x428168 AllWorkersHomeApply |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 27, all workers home (spec B14): it passes the territory record of the command's territory number (+ 0x12, zero-extended) to 0x428168.

## How it is used

Its only caller is the command receiver 0x44717a (command 27). The command is sent by 0x4459e0, which computer players run for every territory every turn (0x416c0d, F33.16).

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x4459c0-0x4459c1
ptr command = argument 1                                     ; 0x4459c3
ptr territory = 0x4f241e + zx16(u16[command + 0x12]) * 0x6ce     # territory record of the command's territory number ; 0x4459c6-0x4459d0
call 0x428168(territory)     # AllWorkersHome (command 27)   ; 0x4459d6-0x4459d7
frame pop ebp; ret 4                                         ; 0x4459dc-0x4459dd
```
