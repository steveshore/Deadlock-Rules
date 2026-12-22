# 0x452de5 BattleReplayNextBattleFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x452de5 |
| Name | BattleReplayNextBattleFind |
| Range | 0x452de5-0x452e42 93 sha256:69db7b6893cb5b07f9ad6f1164d300558fe95b295a41d0bbaaf388a9c888bbaa |
| System | 13 |
| File | 13_interface/0x452de5_BattleReplayNextBattleFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 1833 |
| Rules | F37.6 |
| Arguments | stdcall ret 4; battle_index:u32@[ebp+8] (the replayed battle's index, 0x57e84c) |
| Returns | i32@eax the index of the next battle after battle_index that the local colony took part in or saw, or any next battle with the developer see-all switch on; -1 when there is none |
| Reads | 0x4d03c4:ptr battle records (32 records of 0x68 bytes; the address is used as a number); 0x4dd920:u32 local player; 0x4bfdb8:u32 battle record count; 0x4d1d14:u32 developer see-all switch; battle record + 0x6 (i16 defending player), + 0x8 (i16 attacking player), + 0xa (u8 player mask of the colonies in the battle) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x452e86 BattleReplayStart; 0x45309f BattleReplayNextButton |
| Data | none |
| Tests |  |

## What it does

Searches the turn's battle records upward from battle_index + 1 to the count (unsigned compare) for the first battle whose defending or attacking player is the local player, or whose player mask (+ 0xa) has the local player's bit; with the developer see-all switch on, the first battle after battle_index is taken. It returns that battle's index, or -1.

## How it is used

Next Battle 0x45309f replays the battle it finds; the replay start 0x452e86 disables Next Battle (0x44c867(2)) when it gives -1.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x452de5-0x452de9
ptr battle_records = 0x4d03c4     # battle records, 0x68 bytes each ; 0x452dea
ptr local_player_address = 0x4dd920     # local player       ; 0x452def
u32 index = argument 1 + 1     # start after the current battle ; 0x452df4-0x452df7
while index < u32[0x4bfdb8] (unsigned)     # battle record count; the jump at 0x452df8 enters at this test ; 0x452df8, 0x452e31-0x452e37
    if sx16(i16[battle_records + index * 0x68 + 0x6]) == u32[local_player_address]     # defending player ; 0x452dfa-0x452e02
        return index     # jumps to the frame exit            ; 0x452e04
    end
    if sx16(i16[battle_records + index * 0x68 + 0x8]) == u32[local_player_address]     # attacking player ; 0x452e06-0x452e0e
        return index                                         ; 0x452e10
    end
    u32 local_bit = 1 << u32[local_player_address]     # shift count is the low 5 bits ; 0x452e12-0x452e19
    if local_bit & zx8(u8[battle_records + index * 0x68 + 0xa]) != 0     # player mask of the colonies in the battle ; 0x452e1b-0x452e23
        return index                                         ; 0x452e25
    end
    if u32[0x4d1d14] != 0     # developer see-all switch: every battle stops the search ; 0x452e27
        return index                                         ; 0x452e2e
    end
    index = index + 1                                        ; 0x452e30
end
return -1     # none                                         ; 0x452e39
frame pop esi; pop ebx; pop ebp; ret 4                       ; 0x452e3c-0x452e3f
```
