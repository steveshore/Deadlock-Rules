# 0x45020c ComputerTaskForceAttackPlatformsTakeOver
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45020c |
| Name | ComputerTaskForceAttackPlatformsTakeOver |
| Range | 0x45020c-0x4502f2 230 sha256:cf7a8917b77f6a983dc8c46e51acebe88a67a1bc19f8bbbcc52dbfa3a71a3a6f |
| System | 12 |
| File | 12_computer_players/0x45020c_ComputerTaskForceAttackPlatformsTakeOver.md |
| Status | written |
| Build order | 4 |
| Tracker | 1780 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (the Attack or Ghosts task-force record) |
| Returns | none |
| Reads | task_force+0x10:ptr destination territory (0 none); task_force+0xa:i16 player; task_force+0x24:i16 member values, 16; 0x4b6904:task-force records (8 of 0x84 bytes per player, 0x420 bytes per player; the address is used as a number); 0x4b6d24:end of player 0's task forces, + 0x420 x player (the address is used as a number, the loop end); platform+0x0:u32 kind (8 Platform); platform+0x24:i16 member values, 16; platform+0x44:ptr member unit pointers, 16; unit+0x3c:ptr territory whose list holds the unit; territory+0x22:i8 continent number; 0x4b8f80:u32 continent records + 8 continents next to it (bit per continent, not itself; 0x14e-byte records from 0x4b8f78) |
| Writes | none |
| Random | none |
| Calls | 0x41cf43 ComputerTaskForceEnd; 0x41c110 ComputerTaskForceUnitAdd |
| Called by | 0x450af4 ComputerTaskForceAttackMembersOrdersSetAndCount |
| Data | none |
| Tests |  |

## What it does

When the task force has a destination, takes over each Platform task force (kind 8) of the same player that holds a unit in its first slot, whose first unit stands on a continent next to the destination's continent, and whose filled slots together with the task force's filled slots are 16 or fewer: the Platform task force ends (0x41cf43) and each of its former units is added to the task force (0x41c110) in slot order.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x44; push ebx; push esi; push edi ; 0x45020c-0x450214
ptr task_force = argument 1     # the Attack or Ghosts task-force record ; 0x450215
if u32[task_force + 0x10] == 0, return     # no destination territory: jumps to the frame exit ; 0x450218-0x45021c
ptr platform = 0x4b6904 + sx16(i16[task_force + 0xa]) * 0x420     # the player's first task-force record (signed product, lower 32 bits kept) ; 0x450222-0x45022c
# the loop is tested first: the code jumps to its test; the end bound is worked out again on each test
while platform < 0x4b6d24 + sx16(i16[task_force + 0xa]) * 0x420 (unsigned)     # 0x4b6d24 end of player 0's task forces; the player's 8 records of 0x84 bytes (signed product, lower 32 bits kept) ; 0x450232, 0x4502d1-0x4502e3
    # take over a Platform task force (kind 8) that holds a unit in its first slot
    if u32[platform] == 8 and u32[platform + 0x44] != 0     ; 0x450237-0x450244
        # its first unit's continent must border the destination's continent (continent record + 8 holds no bit for the continent itself)
        u32 destination_continent_bit = 1 << u8[u32[task_force + 0x10] + 0x22]     # destination territory's continent number; the shift wraps ; 0x45024a-0x450255
        i32 platform_continent = sx8(i8[u32[u32[platform + 0x44] + 0x3c] + 0x22])     # continent of the territory holding the first unit ; 0x450257-0x45025d
        if destination_continent_bit & u32[0x4b8f80 + platform_continent * 0x14e] != 0     # 0x4b8f80 continent records + 8 continents next to it; the index is continent x 0xa7 16-bit values ; 0x450261-0x45026e
            i32 platform_count = 0     # kept in local_0x4       ; 0x450270-0x450272
            i32 task_force_count = 0                             ; 0x450275
            i32 slot = 0                                         ; 0x450277
            while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x450279
                if i16[platform + 0x24 + slot * 2] > 0 (signed)     # a filled member slot ; 0x450279-0x45027f
                    ptr[ebp - 0x44 + platform_count * 4] = u32[platform + 0x44 + slot * 4]     # local list of up to 16 unit pointers ; 0x450281-0x450288
                    platform_count = platform_count + 1          ; 0x45028c
                end
                slot = slot + 1                                  ; 0x45028f
            end     # loop test: slot < 16 (signed)              ; 0x450290-0x450293
            slot = 0                                             ; 0x450295
            while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x450297
                if i16[task_force + 0x24 + slot * 2] > 0 (signed), task_force_count = task_force_count + 1 ; 0x450297-0x45029f
                slot = slot + 1                                  ; 0x4502a0
            end     # loop test: slot < 16 (signed)              ; 0x4502a1-0x4502a4
            if task_force_count + platform_count <= 16 (signed)  ; 0x4502a6-0x4502ac
                ComputerTaskForceEnd 0x41cf43(platform)     # its units leave it ; 0x4502ae-0x4502af
                i32 index = 0                                    ; 0x4502b4
                while index < platform_count (signed)     # tested before the first pass and at the end of each pass ; 0x4502b6-0x4502b9, 0x4502c6-0x4502c9
                    ComputerTaskForceUnitAdd 0x41c110(task_force, ptr[ebp - 0x44 + index * 4] unit)     # adds the unit to the task force ; 0x4502bb-0x4502c0
                    index = index + 1                            ; 0x4502c5
                end
            end
        end
    end
    platform = platform + 0x84     # next task-force record      ; 0x4502cb
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x4502e9-0x4502ef
```
