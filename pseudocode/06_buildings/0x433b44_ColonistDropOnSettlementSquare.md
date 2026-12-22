# 0x433b44 ColonistDropOnSettlementSquare
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x433b44 |
| Name | ColonistDropOnSettlementSquare |
| Range | 0x433b44-0x433d96 594 sha256:bb09238b5c8c550b539fd6a28d4fed49db1f4ef2d50488e8fee09e77b5a86cf3 |
| System | 6 |
| File | 06_buildings/0x433b44_ColonistDropOnSettlementSquare.md |
| Status | written |
| Build order | 24 |
| Tracker | 1102 |
| Rules | B12; F37.12 |
| Arguments | stdcall ret 8; x:i32@[ebp+8] (mouse x of the drop, lower 16 bits of the mouse message); y:i32@[ebp+0xc] (mouse y, upper 16 bits) |
| Returns | none |
| Reads | 0x4d1e78:ptr building the workers were picked up from; 0x499c20:u32 tutorial runs; 0x499c34:u32 current tutorial step; 0x577f7c:ptr territory of the settlement view; 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a156c:ptr text "You cannot put workers on this construction site ..."; 0x4a1570:ptr text "This %s has been shut down. ..."; 0x4a1574:ptr text "This %s already has its maximum number of colonists. ..."; 0x4a1578:ptr text "You cannot place colonists over empty land squares. ..."; 0x4a157c:ptr text "Colonists may only be put on buildings that are inside the settlement."; 0x4979a4:ptr building table name pointer (40-byte records, + 0, by the target's type); 0x481b8c: address passed as the fifth argument of the message box 0x45a5fc (not read here); target + 2 (u8 flags, bit 0x2 materials in, bit 0x4 switched on), + 4 (i8 type), + 0x18 (i8 workers); source + 0x18 (i8 workers) |
| Writes | 0x499c30:u32 tutorial step action done |
| Random | none |
| Calls | 0x46596b; 0x424ff8 MainWindowPartAtPoint; 0x449ba1 SettlementViewPartPointToSquare; 0x43392c SettlementSquareBuildingFind; 0x44d4b6 TutorialLastMessageShowAgain; 0x44597f SendMoveOneWorkerBetweenBuildings; 0x4280c8 WorkerLimitOfBuilding; 0x461e8c; 0x45a5fc MessageBoxShow; 0x425287 StatsBarProductionRedraw; 0x425361 StatsBarResearchRedraw; 0x425168 MapAreaRedraw |
| Called by | ptr in 0x433e99 |
| Data | buildings.csv |
| Tests |  |

## What it does

Drops workers picked up from a settlement building onto the square under the mouse: outside the map area nothing happens; off the 6 x 6 grid or on an empty square a message box refuses; on the same building nothing moves; in the tutorial only a drop onto a Farm at step 21 is allowed (others show the current tutorial message again), and it marks the step done when the Farm holds exactly 1 worker before the move. Otherwise one worker moves by command 29 (0x44597f); with Alt held (never in the tutorial) max(1, min(source workers, target worker limit - target workers)), taken after the first move as signed 8-bit numbers, further moves are sent; a failed first move shows why by the target's flags (materials not in, shut down, else full).

## How it is used

The drop routine that the settlement-view press 0x433e99 puts on the pointer (0x430a66); 0x430a38 runs it with the mouse position on the next press (0x425a5b) or release (0x425e9b) in the map area (F37.13). After any drop onto a building, moved or not, the screen parts are refreshed (0x425287, 0x425361, 0x425168). The routine draws no random number itself; SendMoveOneWorkerBetweenBuildings 0x44597f draws nothing (its send 0x446945 waits and applies received commands only for a computer player, 0x446989), nor do StatsBarProductionRedraw 0x425287 and StatsBarResearchRedraw 0x425361 (the colony summary reaches 0x42a312 only as a forecast, which skips its draw at 0x42a47c); the only draws are those of MapAreaRedraw 0x425168, last (in the settlement view, first generator: each road traffic mover's speed 0x451ee5 and first way 0x451dea, then one draw per random script entry, 0x421d17).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x220; push ebx; push esi; push edi ; 0x433b44-0x433b4f
ptr source = u32[0x4d1e78]     # the building the workers were picked up from ; 0x433b50
i32 many = 1                                                 ; 0x433b56
if u32[0x499c20] != 0 or (GetKeyState 0x46596b(0x12) & 0x8000) == 0     # in the tutorial Alt is not read; else Alt (virtual key 0x12) held down keeps many = 1 ; 0x433b5b-0x433b6e
    many = many - 1     # 0: move one worker                     ; 0x433b70
end
i32 local_many = many                                        ; 0x433b71
i32 part_x, part_y                                           ; 0x433b74-0x433b7b
if MainWindowPartAtPoint 0x424ff8(argument 1, argument 2, address of part_x, address of part_y) != 0     # screen part under the drop point; not 0 (the map area) or -1: nothing happens ; 0x433b7c-0x433b89
    return                                                   ; 0x433d8d
end
i32 column, row                                              ; 0x433b8f-0x433b96
SettlementViewPartPointToSquare 0x449ba1(part_x, part_y, address of column, address of row)     # settlement grid cell under the point ; 0x433b97-0x433b9d
if column < 0 or column >= 6 or row < 0 or row >= 6 (signed)     # off the 6 x 6 grid ; 0x433ba2-0x433bc4
    MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a157c], 4, 0, 0x481b8c)     # message box "Oolan's Advice": "Colonists may only be put on buildings that are inside the settlement." ; 0x433d73-0x433d88
    return                                                   ; 0x433d8d
end
i32 square = row * 6 + column                                ; 0x433bca-0x433bd2
ptr target = SettlementSquareBuildingFind 0x43392c(square)     # the building on the square of the settlement-view territory, or 0 ; 0x433bd5-0x433bdb
if target == 0                                               ; 0x433bdd-0x433bdf
    MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a1578], 4, 0, 0x481b8c)     # "You cannot place colonists over empty land squares. ..." ; 0x433d57-0x433d6c
    return                                                   ; 0x433d71
end
if target != source                                          ; 0x433be5-0x433be7
    i32 allowed = 1                                          ; 0x433bed
    if u32[0x499c20] != 0     # the tutorial runs            ; 0x433bf2-0x433bf9
        if u32[0x499c34] != 21     # current tutorial step   ; 0x433bfb-0x433c04
            TutorialLastMessageShowAgain 0x44d4b6()     # refuse: show the current tutorial message again ; 0x433c2b
            allowed = 0                                      ; 0x433c30
        else if sx8(i8[target + 4]) != 4     # the target is not a Farm ; 0x433c06-0x433c0d
            TutorialLastMessageShowAgain 0x44d4b6()     # refuse: show the current tutorial message again ; 0x433c22
            allowed = 0     # then jumps to the test below   ; 0x433c27-0x433c29
        else if sx8(i8[target + 0x18]) == 1     # the Farm holds 1 worker before this move ; 0x433c0f-0x433c14
            u32[0x499c30] = 1     # the step's action is done ; 0x433c16-0x433c20
        end
    end
    if allowed != 0                                          ; 0x433c32-0x433c34
        if call 0x44597f(u32[0x577f7c], source, target) != 0     # command 29: move one worker from source to target ; 0x433c3a-0x433c49
            if local_many != 0     # Alt held                ; 0x433c4b-0x433c4f
                i8 room = trunc8(call 0x4280c8(target) - u8[target + 0x18])     # WorkerLimitOfBuilding minus the target's workers, after the first move; 8-bit, wraps ; 0x433c55-0x433c5e
                i32 count = sx8(min(i8[source + 0x18], room))     # the smaller, compared signed 8-bit ; 0x433c61-0x433c74
                count = max(count, 1)     # signed               ; 0x433c77-0x433c90
                while count > 0 (signed)     # tested before each pass ; 0x433c93, 0x433ca2, 0x433ca9-0x433cab
                    count = count - 1     # lowered with every test, the last one too; not read after the loop ; 0x433ca5
                    call 0x44597f(u32[0x577f7c], source, target)     # one more worker ; 0x433c95-0x433c9d
                end
            end
        else
            # the move failed: the message depends on the target's flags (building + 2)
            # buffer: 0x220 bytes of text at [ebp - 0x220]
            if (u8[target + 2] & 2) == 0     # materials not all in ; 0x433cb2-0x433cb6
                call 0x461e8c(address of buffer, u32[0x4a156c], u32[0x4979a4 + sx8(i8[target + 4]) * 40])     # sprintf, cdecl: "You cannot put workers on this construction site ..." (no %s: the name is not used) ; 0x433cb8-0x433cd8
            else if (u8[target + 2] & 4) == 0     # shut down (building + 2 bit 4) ; 0x433cdd-0x433ce1
                call 0x461e8c(address of buffer, u32[0x4a1570], u32[0x4979a4 + sx8(i8[target + 4]) * 40])     # sprintf, cdecl: "This %s has been shut down. ..." with the building's name ; 0x433ce3-0x433d03
            else
                call 0x461e8c(address of buffer, u32[0x4a1574], u32[0x4979a4 + sx8(i8[target + 4]) * 40])     # sprintf, cdecl: "This %s already has its maximum number of colonists. ..." ; 0x433d08-0x433d28
            end
            MessageBoxShow 0x45a5fc(u32[0x4a1054], address of buffer, 4, 0, 0x481b8c)     # message box "Oolan's Advice" ; 0x433cdb, 0x433d06, 0x433d2b-0x433d41
        end
    end
end
StatsBarProductionRedraw 0x425287()     # refresh the screen parts ; 0x433cad, 0x433d46
StatsBarResearchRedraw 0x425361() ; 0x433d4b
MapAreaRedraw 0x425168() ; 0x433d50
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x433d55, 0x433d8d-0x433d93
```
