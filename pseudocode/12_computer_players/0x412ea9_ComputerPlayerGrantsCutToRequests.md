# 0x412ea9 ComputerPlayerGrantsCutToRequests
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x412ea9 |
| Name | ComputerPlayerGrantsCutToRequests |
| Range | 0x412ea9-0x412eef 70 sha256:b7335de5002d9ffd0dbbe85f07e240613283a85d646fe469e34f44e738e5aab3 |
| System | 12 |
| File | 12_computer_players/0x412ea9_ComputerPlayerGrantsCutToRequests.md |
| Status | written |
| Build order | 0 |
| Tracker | 491 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | none |
| Reads | slot + 0xe:i16 granted (12 values; the slots reached from 0x4ed54e, player record + 0x42: player x 0x25e; the minister slots start 0x18 further, at + 0x5a, 0x56 bytes each); slot + 0x26:i16 requested, 12 values |
| Writes | slot + 0xe:i16 granted values above the request set to the request (the slots reached from 0x4ed54e, player record + 0x42) |
| Random | none |
| Calls | none |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411b81 PsychoPsusieTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | none |
| Tests | T3-0x412ea9-01 |

## What it does

For each of the six minister slots and each of its twelve 16-bit values (resources 0 to 10 and upkeep), a grant larger than the request (signed 16-bit compare) is set to the request (spec F33.16 .353174).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x412ea9-0x412ead
ptr player_record_0x42 = argument 1 * 0x25e + 0x4ed54e     # player record + 0x42 (signed product, lower 32 bits kept) ; 0x412eae-0x412eb5
i32 slot_index = 0                                               ; 0x412ebb
while slot_index < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412ee4-0x412ee7
    ptr slot = slot_index * 0x56 + player_record_0x42 + 0x18     # minister slot at player record + 0x5a + 0x56 x slot_index ; 0x412ebd-0x412ec2
    i32 word = 0                                                 ; 0x412ec5
    while word < 12 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412ede-0x412ee1
        i16 grant = i16[slot + 0xe + word * 2]     # granted amount: resources 0-10, 16-bit value 11 upkeep ; 0x412ec7
        if grant > i16[slot + 0x26 + word * 2] (signed)     # requested amount ; 0x412ecc-0x412ed1
            i16[slot + 0xe + word * 2] = i16[slot + 0x26 + word * 2]     # grant cut to the request ; 0x412ed3-0x412ed8
        end
        word = word + 1                                          ; 0x412edd
    end
    slot_index = slot_index + 1                                  ; 0x412ee3
end
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x412ee9-0x412eec
```
