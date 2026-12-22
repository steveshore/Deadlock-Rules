# 0x445c3f ReceiveBuildingBarShares
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445c3f |
| Name | ReceiveBuildingBarShares |
| Range | 0x445c3f-0x445cb7 120 sha256:b035b79028a8b80691c6457d75c8a2e9e5f4b9b88d00faaf2bc69a491afd7c4c |
| System | 6 |
| File | 06_buildings/0x445c3f_ReceiveBuildingBarShares.md |
| Status | written |
| Build order | 3 |
| Tracker | 1517;118 |
| Rules | B3 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 25 record) |
| Returns | none (eax is left as its last callee left it) |
| Reads | command + 0x12 (u16 building identifier), + 0x14 (u16: low byte bar 0 share, high byte bar 1 share), + 0x16 (u16: low byte bar 2 share, high byte bar 3 share) |
| Writes | none (0x4284eb writes) |
| Random | none |
| Calls | 0x445487 BuildingFindByNumber; 0x4284eb BuildingBarSharesApply; 0x44540c CommandFailureDebugLineWrite |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 25, setting a building's production bar shares (spec B3): it finds the building by its identifier (0x445487), unpacks the four shares of bars 0 to 3 from the bytes of the two 16-bit values (low byte first, each 0 to 255) into four 32-bit numbers and passes them to 0x4284eb, which gives bar 4 what is left of 100. With no such building it writes 'Null Building in NetBuildingTasks' to DEBUG.TXT (0x44540c).

## How it is used

Its only caller is the command receiver 0x44717a (command 25). The command is sent by 0x445cb7.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx           ; 0x445c3f-0x445c45
# i32 shares[4]: four 32-bit numbers in the frame, shares[0] at [ebp-0x10] up to shares[3] at [ebp-4]
ptr command = argument 1     # command 25 record                 ; 0x445c46
ptr building = call 0x445487(zx16(u16[command + 0x12]))     # building record with this identifier; 0 (and a DEBUG.TXT line) when none has it ; 0x445c49-0x445c4e
if building != 0                                                 ; 0x445c53-0x445c55
    shares[0] = sx16(trunc16(u16[command + 0x14] & 0xff))     # low byte: bar 0 share, 0 to 255 ; 0x445c57-0x445c63
    shares[1] = sx16(trunc16((zx16(u16[command + 0x14]) >> 8) & 0xff))     # high byte: bar 1 share (sar of a zero-extended 16-bit value), 0 to 255 ; 0x445c66-0x445c75
    shares[2] = sx16(trunc16(u16[command + 0x16] & 0xff))     # low byte: bar 2 share ; 0x445c78-0x445c84
    shares[3] = sx16(trunc16((zx16(u16[command + 0x16]) >> 8) & 0xff))     # high byte: bar 3 share ; 0x445c87-0x445c96
    BuildingBarSharesApply 0x4284eb(building, address of shares)     # bar 4 gets 100 minus their sum ; 0x445c99-0x445ca3
else
    call 0x44540c(0x48042c, command)     # DEBUG.TXT line 'Null Building in NetBuildingTasks' with the record's fields ; 0x445ca5-0x445cab
end
frame pop ebx; mov esp, ebp; pop ebp; ret 4                      ; 0x445cb0-0x445cb4
```
