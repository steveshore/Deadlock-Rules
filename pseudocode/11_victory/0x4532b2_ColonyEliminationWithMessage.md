# 0x4532b2 ColonyEliminationWithMessage
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4532b2 |
| Name | ColonyEliminationWithMessage |
| Range | 0x4532b2-0x453338 134 sha256:f8254c0a994892a158122c2e85618674b1aa29527b5eebc52f63e3f382f0cfa7 |
| System | 11 |
| File | 11_victory/0x4532b2_ColonyEliminationWithMessage.md |
| Status | written |
| Build order | 24 |
| Tracker | 1845 |
| Rules | F25.3 |
| Arguments | stdcall ret 4; colony:i32@[ebp+8] (colony slot 0 to 6) |
| Returns | none |
| Reads | 0x4d1d14:u32 debug see-all switch; 0x4dd920:u32 local player; 0x47fb5c:u32 computer flags (bit 0x40 computers ally against humans); 0x4ed50c+0x1:u8 player type, player records of 0x25e bytes (0 = empty slot or out of the game); 0x4ed50c+0x2:i8 race, player records of 0x25e bytes; 0x4a1068:ptr race name strings (one 32-bit pointer per race) |
| Writes | 0x47fb5c:u32 computer flags (bit 0x40 cleared, debug case only); the message log through 0x437021 and 0x437118; units, territories and the player type through 0x45318c |
| Random | none |
| Calls | 0x437021 EventMessagePost; 0x437118 EventMessagePostWithLogValues; 0x45318c ColonyEliminationRemoveEverything |
| Called by | 0x453338 VictoryCityCenterCheck |
| Data | none |
| Tests | T3-0x4532b2-01 |

## What it does

Eliminates one colony (spec F25.3 .438872): with the debug see-all switch 0x4d1d14 on and the colony the local player's, it only clears bit 0x40 (computers ally against humans) of the computer flags 0x47fb5c; otherwise, when the slot's player type is not 0, it posts message 92 to the local player if the colony is theirs (0x437021, the event message poster: for the local player it formats the message text with its arguments and adds it to the message log unless that message's Events option is off), or else message 90 naming the colony's race (0x437118, the same poster that also keeps the colony number at +8 of the log entry), and then removes the colony with ColonyEliminationRemoveEverything 0x45318c.

## How it is used

The victory check 0x453338 calls it for each colony slot with no counted territory (empty slots included, which it skips) and for the local colony ended by the limited version at turn 40 after message 96. Draws no random number itself; the relayout 0x4253ce in 0x45318c draws from the first generator when the settlement view is open or, in the isometric world view, when its sound tick draws for the music (0x432f5a, 0x44e7fa, 0x44f5a3: the next track, or the wait after one, 0x44f62f).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x4532b2-0x4532b5
i32 colony = argument 1     # colony slot 0 to 6                 ; 0x4532b6
if u32[0x4d1d14] != 0 and colony == u32[0x4dd920]     # debug see-all switch on, and the local player's colony ; 0x4532b9-0x4532c8
    u32[0x47fb5c] = u32[0x47fb5c] & 0xffffffbf     # computer flags: clear bit 0x40, computers ally against humans ; 0x4532ca
    go to done     # the colony is not eliminated                ; 0x4532d1
end
if u8[0x4ed50d + colony * 0x25e] == 0, go to done     # player type 0: empty slot or already out ; 0x4532d3-0x4532e1
if colony == u32[0x4dd920]     # the local player's own colony    ; 0x4532e3-0x4532e9
    EventMessagePost 0x437021(u32[0x4dd920], 92, 0, 0, 0, 0)     # post message 92 to the local player (defeat); then skip the else ; 0x4532eb-0x453300
else
    # post message 90 to the local player, naming the colony's race; the log entry keeps the colony number at +8 and 0 at +0xc
    EventMessagePostWithLogValues 0x437118(u32[0x4dd920], 90, u32[0x4a1068 + sx8(i8[0x4ed50e + colony * 0x25e]) * 4], 0, 0, 0, colony, 0)     # race name string of the colony's race ; 0x453302-0x453328
end
ColonyEliminationRemoveEverything 0x45318c(colony)               ; 0x45332d-0x45332e
done: frame pop ebx; pop ebp; ret 4                              ; 0x453333-0x453335
```
