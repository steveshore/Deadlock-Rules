# 0x412aa2 ComputerPlayerBudgetAllocate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x412aa2 |
| Name | ComputerPlayerBudgetAllocate |
| Range | 0x412aa2-0x412dc2 800 sha256:9599cc1774fb52e7020b1cf2e6240cf90823b097903458e6ba27124229a16f05 |
| System | 12 |
| File | 12_computer_players/0x412aa2_ComputerPlayerBudgetAllocate.md |
| Status | written |
| Build order | 26 |
| Tracker | 486 |
| Rules | F33.6 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); percent:i32@[ebp+0xc] (percentage of each stock moved into the shared pool; 100 from every caller; still in ebx when 0x416c7c runs, which reads it) |
| Returns | none |
| Reads | 0x4ed518:i32 player records + 0xc credits (0x4ed50c + 0x25e x player); 0x4ed566 player records + 0x5a minister slots (0x56 bytes each, slots 0 to 5; the address is used as a number): slot + 0x1:i8 weight, + 0xe:i16 x 11 granted amounts, + 0x26:i16 x 11 requested amounts; 0x4ed567:i8 minister slot + 0x1 weight (read directly, slots 0 to 5); 0x4b51c4:i32 shared budget pool, 11 amounts (read back right after each is written); 0x4b4d60 colony's territory list ring, first entry (the address is used as a number, passed to 0x416c7c and 0x416fcd) |
| Writes | 0x4b51c4:i32 shared budget pool, 11 amounts, to 0x4b51f0 (stock x percent / 100 each; Steel, Endurium and Triidium 0, counted into Iron); 0x4b51fc:i16 workers handed to each minister slot 0 to 5 and not yet placed (6 entries, all set to 0 through the C runtime memset 0x45f34c); 0x4ed566 slot + 0xe:i16 granted amounts 0 to 10 of each minister slot |
| Random | none |
| Calls | 0x4435f8 ColonyStockTotalsSum; 0x412555 ComputerPlayerMinisterGrantsAndRequestsSum; 0x416eb1 ComputerPlayerMinisterWorkerCountsClear; 0x412944 ComputerPlayerUpkeepOfUnfinishedOrSwitchedOffBuildings; 0x416c7c ComputerPlayerPowerPlantsStaff; 0x45f34c; 0x416fcd LaborMinisterFreeWorkersShareOut; 0x412795 ComputerPlayerPowerShareDistribute |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411b81 PsychoPsusieTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | none |
| Tests | T3-0x412aa2-01 |

## What it does

Works out the colony's power figure (min(all upkeep requests, Energy stock / 10) plus the output of the power plants it staffs), counts Steel and Endurium as 5 Iron and Triidium as 10, moves percent of each of the eleven stocks into the shared pool, and then for each resource lowers every minister's grant by ((100 - weight) x grants total + 499) / 500, never below 0, when the grants are more than the stock left (all of it with percent 100), or else shares a surplus out by weight with the grant capped at the request. It ends by clearing the workers handed out, sharing out the free workers (0x416fcd) and sharing out spare power (0x412795) with the power figure less all upkeep grants.

## How it is used

Each personality's turn routine calls it once a turn with percent 100, so the whole stock goes into the pool and the weighted share-out branch is not reached; every turn routine but William the Cool's then takes its units' upkeep off the pool's credits (0x43f9c8 at 0x411720, 0x411c13, 0x411e00, 0x412017).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, 0xffffff1c; push ebx; push esi; push edi ; 0x412aa2-0x412aad
i32 percent = argument 2     # share of each stock moved to the pool; 100 from every caller; kept in ebx until 0x412ba7 (0x416c7c reads it) ; 0x412aae
i32 stock[11] at [ebp-0x54]     # the eleven resources, Money first ; 0x412ab1
ColonyStockTotalsSum 0x4435f8(argument 1, address of stock)     # clears stock and adds territory + 0x3a (11 x i32) of each territory the player owns ; 0x412ab4-0x412ab8
stock[0] = i32[0x4ed518 + argument 1 * 0x25e]     # player record + 0xc credits ; 0x412abd-0x412acb
i32 granted_totals[12] at [ebp-0x84]; i32 requested_totals[12] at [ebp-0xb4] ; 0x412ace-0x412adb
ComputerPlayerMinisterGrantsAndRequestsSum 0x412555(argument 1, address of granted_totals, address of requested_totals) ; 0x412adc-0x412adf
ComputerPlayerMinisterWorkerCountsClear 0x416eb1(argument 1) ; 0x412ae4-0x412ae7
i32 energy_tenth = stock[2] / 10     # Energy stock; signed, rounds toward zero ; 0x412aec-0x412af7
i32 upkeep_requested = requested_totals[11]     # R: all ministers' upkeep requests ; 0x412afa
i32 power_from_stock = min(upkeep_requested, energy_tenth)     # signed; takes energy_tenth when upkeep_requested >= it ; 0x412b00-0x412b10
i32 idle_upkeep = ComputerPlayerUpkeepOfUnfinishedOrSwitchedOffBuildings 0x412944(argument 1) ; 0x412b12-0x412b15
i32 plant_need = upkeep_requested - power_from_stock - idle_upkeep ; 0x412b1a-0x412b24
plant_need = max(0, plant_need)     # signed ; 0x412b27-0x412b3c
i32 plant_output = ComputerPlayerPowerPlantsStaff 0x416c7c(argument 1, plant_need, 0x4b4d60)     # 0x4b4d60 colony's territory list ring, first entry ; 0x412b3e-0x412b47
i32 power_figure = plant_output + power_from_stock ; 0x412b4c-0x412b4f
stock[4] = stock[4] + stock[5] * 5 + stock[6] * 5 + stock[7] * 10     # Iron counts Steel and Endurium at 5, Triidium at 10; wraps ; 0x412b52-0x412b6d
stock[5] = 0; stock[6] = 0; stock[7] = 0     # Steel, Endurium, Triidium ; 0x412b70-0x412b7c
i32 resource = 0 ; 0x412b7f
while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412ba1-0x412ba5
{
    i32 pooled = lower32(stock[resource] * percent) / 100     # imul gives edx:eax, but cdq replaces the upper half; signed, rounds toward zero ; 0x412b81-0x412b8d
    i32[0x4b51c4 + resource * 4] = pooled     # shared budget pool, 11 amounts ; 0x412b8f
    stock[resource] = stock[resource] - i32[0x4b51c4 + resource * 4]     # 0 left when percent is 100 and the product does not wrap ; 0x412b96-0x412b9d
    resource = resource + 1 ; 0x412ba1
}
resource = 0 ; 0x412ba7
while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412d82-0x412d86
{
    i32 minister = 0     # minister slot 0 to 5 ; 0x412ba9
    # i32 weight_working[6] at [ebp-0xe4]; i32 weight_of_pass[6] at [ebp-0xcc]
    while minister < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412bce-0x412bd2
    {
        i32 weight = sx8(i8[0x4ed567 + argument 1 * 0x25e + minister * 0x56])     # player record + 0x5a minister slots + 0x1 weight ; 0x412bab-0x412bbc
        weight_working[minister] = weight ; 0x412bc0
        weight_of_pass[minister] = weight ; 0x412bc7
        minister = minister + 1 ; 0x412bce
    }
    i32 pass = 1 ; 0x412bd4
    while pass <= 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412d75-0x412d7c
    {
        ComputerPlayerMinisterGrantsAndRequestsSum 0x412555(argument 1, address of granted_totals, address of requested_totals) ; 0x412bdb-0x412bec
        i32 slot_number = 0 ; 0x412bf1
        while slot_number < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412d55-0x412d59
        {
            ptr slot = 0x4ed566 + argument 1 * 0x25e + slot_number * 0x56     # player record + 0x5a minister slots ; 0x412bf3-0x412bff
            i32 left_over = stock[resource] - granted_totals[resource]     # stock left after the pool, less all grants of this resource (summed at the start of the pass) ; 0x412c05-0x412c09
            i32 new_grant = sx16(i16[slot + 0xe + resource * 2])     # this minister's grant ; 0x412c10-0x412c15
            if left_over > 0 (signed)     # the weighted share-out: not reached when percent is 100 (spec .298050) ; 0x412c18-0x412c1a
            {
                i32 share = lower32(weight_of_pass[slot_number] * left_over) / 100     # cdq replaces the upper half; signed, rounds toward zero ; 0x412c20-0x412c2f
                if share == 0 and pass > 1 (signed) and weight_of_pass[slot_number] > 0 (signed), share = 1 ; 0x412c31-0x412c45
                new_grant = share + sx16(i16[slot + 0xe + resource * 2]) ; 0x412c4a-0x412c51
                if sx16(i16[slot + 0x26 + resource * 2]) <= new_grant (signed)     # the grant reaches the request ; 0x412c54-0x412c5c
                {
                    new_grant = sx16(i16[slot + 0x26 + resource * 2])     # capped at the request ; 0x412c62-0x412c67
                    i32 askers = 0 ; 0x412c6a
                    i32 weight_sum = 0 ; 0x412c6c-0x412c6e
                    i32 other = 0 ; 0x412c71
                    while other < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412c88-0x412c8c
                    {
                        if weight_working[other] > 0 (signed) ; 0x412c73-0x412c7b
                        {
                            weight_sum = weight_sum + weight_working[other] ; 0x412c7d-0x412c84
                            askers = askers + 1 ; 0x412c87
                        }
                        other = other + 1 ; 0x412c88
                    }
                    askers = askers - 1 ; 0x412c8e
                    if askers <= 0 (signed)     # at most one minister with weight above 0 (this one included) ; 0x412c8f
                    {
                        pass = 6     # this pass is the last; on to the store ; 0x412c91-0x412c98
                    }
                    else
                    {
                        i32 freed_weight = weight_working[slot_number] ; 0x412c9d-0x412ca7
                        weight_sum = weight_sum - freed_weight ; 0x412caa
                        weight_working[slot_number] = 0 ; 0x412cad-0x412caf
                        other = 0 ; 0x412cb6
                        while other < 6 (signed)     # tested at the end of each pass; the first pass always runs; then on to the store ; 0x412cd7-0x412cdd
                        {
                            if weight_working[other] > 0 (signed)     # its weight grows by its part of the freed weight ; 0x412cb8-0x412cc0
                            {
                                weight_working[other] = weight_working[other] + lower32(weight_working[other] * freed_weight) / weight_sum     # cdq replaces the upper half; signed, rounds toward zero ; 0x412cc2-0x412cd0
                            }
                            other = other + 1 ; 0x412cd7
                        }
                    }
                }
            }
            else if left_over < 0 (signed)     # grants exceed what is left: every grant shrinks ; 0x412cdf-0x412ce1
            {
                i32 change = (lower32((100 - sx8(i8[slot + 0x1])) * left_over) - 499) / 500     # slot + 0x1 weight; cdq replaces the upper half; signed, rounds toward zero, so a shrink is rounded up ; 0x412ce3-0x412d00
                if resource == 0     # Money: the same sum is worked out a second time, with the same result ; 0x412d01-0x412d03
                {
                    change = (lower32((100 - sx8(i8[slot + 0x1])) * left_over) - 499) / 500 ; 0x412d05-0x412d1f
                }
                new_grant = max(0, change + sx16(i16[slot + 0xe + resource * 2]))     # signed ; 0x412d21-0x412d42
                pass = 6     # this pass is the last ; 0x412d45
            }
            u16[slot + 0xe + resource * 2] = trunc16(new_grant)     # the grant, unchanged when left_over is 0 ; 0x412d4c-0x412d50
            slot_number = slot_number + 1 ; 0x412d55
        }
        i32 index = 0 ; 0x412d5f
        while index < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412d6f-0x412d73
        {
            weight_of_pass[index] = weight_working[index] ; 0x412d61-0x412d68
            index = index + 1 ; 0x412d6f
        }
        pass = pass + 1 ; 0x412d75
    }
    resource = resource + 1 ; 0x412d82
}
call 0x45f34c(0x4b51fc, 0, 12)     # C runtime memset: 0x4b51fc workers handed to each minister slot 0 to 5 and not yet placed, all six cleared ; 0x412d8c-0x412d9a
LaborMinisterFreeWorkersShareOut 0x416fcd(argument 1, 0x4b4d60) ; 0x412d9d-0x412da5
ComputerPlayerPowerShareDistribute 0x412795(argument 1, power_figure - granted_totals[11])     # granted_totals[11] = all upkeep grants, from the last sum at 0x412bec ; 0x412daa-0x412db4
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x412db9-0x412dbf
```
