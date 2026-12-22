# 0x41b903 WarMinisterIdleSeaTransportsDisband
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41b903 |
| Name | WarMinisterIdleSeaTransportsDisband |
| Range | 0x41b903-0x41b97b 120 sha256:32ccb407190a1d35e2acd717c55315e54056364c15ea4eceda26441bdbbddf7b |
| System | 12 |
| File | 12_computer_players/0x41b903_WarMinisterIdleSeaTransportsDisband.md |
| Status | written |
| Build order | 23 |
| Tracker | 628 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | none |
| Reads | 0x56545e:unit records, 560 of 0x5c bytes, to 0x571d9e (the addresses are used as numbers): unit + 0x7 (i8 class, 4 = Sea Transport), + 0x8 (i8 owner), + 0x36 (u16 task-force number + 1, 0 = none), + 0x48 + 4 x slot (ptr carried unit, 3 slots) |
| Writes | none |
| Random | none |
| Calls | 0x41c00e ComputerTaskForceMemberRemove; 0x4224a2 UnitLeaveShip; 0x44575c SendUnitDisband |
| Called by | 0x41bbb3 WarMinisterFollowUp |
| Data | none |
| Tests |  |

## What it does

For every Sea Transport of the player that is in no task force, in unit-record order: each unit it carries is taken out of its task force (0x41c00e), leaves the ship (0x4224a2) and is disbanded (command 20, 0x44575c); the first three such transports are kept, and the fourth and every later one is disbanded too.

## How it is used

The last upkeep step of the War minister's task forces: 0x41bbb3 calls it for the player after 0x41cc48, 0x41c995 and 0x41d000 (F33.15).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x41b903-0x41b909
i32 idle_transport_count = 0                                 ; 0x41b90a-0x41b90c
ptr unit = 0x56545e     # unit record 0                      ; 0x41b90f
while unit < 0x571d9e (unsigned)     # tested before each pass ; 0x41b914, 0x41b96b-0x41b971
{
    if sx8(i8[unit + 0x8]) owner == argument 1 player and sx8(i8[unit + 0x7]) class == 4 (Sea Transport) and u16[unit + 0x36] task_force_number == 0     # the player's transport in no task force ; 0x41b916-0x41b92d
    {
        i32 slot = 0                                         ; 0x41b92f
        while slot < 3 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41b94c-0x41b94f
        {
            ptr cargo = u32[unit + 0x48 + slot * 4]          ; 0x41b931
            if cargo != 0                                    ; 0x41b935-0x41b937
            {
                ComputerTaskForceMemberRemove 0x41c00e(cargo) ; 0x41b939-0x41b93a
                UnitLeaveShip 0x4224a2(cargo)                ; 0x41b93f-0x41b940
                SendUnitDisband 0x44575c(cargo)              ; 0x41b945-0x41b946
            }
            slot = slot + 1                                  ; 0x41b94b
        }
        idle_transport_count = idle_transport_count + 1      ; 0x41b951
        if idle_transport_count > 3 (signed)     # the fourth idle transport and every later one ; 0x41b954-0x41b95a
        {
            ComputerTaskForceMemberRemove 0x41c00e(unit)     # does nothing: the transport is in no task force ; 0x41b95c-0x41b95d
            SendUnitDisband 0x44575c(unit)                   ; 0x41b962-0x41b963
        }
    }
    unit = unit + 0x5c                                       ; 0x41b968
}
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 4    ; 0x41b973-0x41b978
```
