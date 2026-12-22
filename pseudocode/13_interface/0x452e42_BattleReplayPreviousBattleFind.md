# 0x452e42 BattleReplayPreviousBattleFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x452e42 |
| Name | BattleReplayPreviousBattleFind |
| Range | 0x452e42-0x452e86 68 sha256:4d836857e73781e9312fa24075be3b26dbd366f914f26cd3c868ede748a589eb |
| System | 13 |
| File | 13_interface/0x452e42_BattleReplayPreviousBattleFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 1834 |
| Rules | F37.6 |
| Arguments | stdcall ret 4; battle_index:i32@[ebp+8] (the replayed battle's index, 0x57e84c) |
| Returns | i32@eax the index of the nearest battle before battle_index that the local colony fought as defender or attacker, or the battle just before it with the developer see-all switch on; -1 when there is none |
| Reads | 0x4d03c4:ptr battle records (32 records of 0x68 bytes; the address is used as a number); 0x4dd920:u32 local player; 0x4d1d14:u32 developer see-all switch; battle record + 0x6 (i16 defending player), + 0x8 (i16 attacking player) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x452e86 BattleReplayStart; 0x453072 BattleReplayPreviousButton |
| Data | none |
| Tests |  |

## What it does

Searches the turn's battle records downward from battle_index - 1 to 0 (signed) for the first battle whose defending or attacking player is the local player; with the developer see-all switch on, the battle just before battle_index is taken. Unlike the next-battle search 0x452de5 it does not test the player mask (+ 0xa), so battles the colony only saw are skipped. It returns that battle's index, or -1.

## How it is used

Previous Battle 0x453072 replays the battle it finds; the replay start 0x452e86 disables Previous Battle (0x44c867(1)) when it gives -1.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x452e42-0x452e45
ptr battle_records = 0x4d03c4     # battle records, 0x68 bytes each ; 0x452e46
ptr local_player_address = 0x4dd920     # local player       ; 0x452e4b
i32 index = argument 1 - 1     # start before the current battle ; 0x452e50-0x452e53
while index >= 0 (signed)     # tested once before the first pass (0x452e54) and again at the end of each pass (0x452e7a) ; 0x452e54-0x452e56, 0x452e7a-0x452e7c
    if sx16(i16[battle_records + index * 0x68 + 0x6]) == u32[local_player_address]     # defending player ; 0x452e58-0x452e60
        return index     # jumps to the frame exit            ; 0x452e62
    end
    if sx16(i16[battle_records + index * 0x68 + 0x8]) == u32[local_player_address]     # attacking player ; 0x452e64-0x452e6c
        return index                                         ; 0x452e6e
    end
    if u32[0x4d1d14] != 0     # developer see-all switch: every battle stops the search ; 0x452e70
        return index                                         ; 0x452e77
    end
    index = index - 1                                        ; 0x452e79
end
return -1     # none                                         ; 0x452e7e
frame pop ebx; pop ebp; ret 4                                ; 0x452e81-0x452e83
```
