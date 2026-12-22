# 0x445e2f ReceiveResearchChoice
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445e2f |
| Name | ReceiveResearchChoice |
| Range | 0x445e2f-0x445e48 25 sha256:3cc30cd20c78d7dc50d9688d10f4e89aff6f4094b2f1cb60f52d0b4b630bee87 |
| System | 7 |
| File | 07_research/0x445e2f_ReceiveResearchChoice.md |
| Status | written |
| Build order | 1 |
| Tracker | 1523;124 |
| Rules | Formulas 31 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 32 record) |
| Returns | none (eax is left as 0x44dfc4 left it) |
| Reads | command + 0x10 (u16 player number), + 0x12 (u16 technology number) |
| Writes | none (0x44dfc4 writes) |
| Random | none |
| Calls | 0x44dfc4 ResearchChoiceOfPlayerSet |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 32, the choice of the technology to research: it passes the command's player number (+ 0x10) and technology number (+ 0x12), both zero-extended, to 0x44dfc4, which stores the technology as the player's research.

## How it is used

Its only caller is the command receiver 0x44717a (command 32). The command is sent by 0x445e48.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x445e2f-0x445e30
ptr command = argument 1     # command 32 record                 ; 0x445e32
u32 player_number = zx16(u16[command + 0x10])                    ; 0x445e35
u32 technology = zx16(u16[command + 0x12])                       ; 0x445e39
call 0x44dfc4(player_number, technology)     # ResearchChoiceOfPlayerSet: keeps the low 8 bits of technology ; 0x445e3d-0x445e3f
frame pop ebp; ret 4                                             ; 0x445e44-0x445e45
```
