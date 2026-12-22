# 0x41372f ComputerPlayerMinisterBuildingPlace
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41372f |
| Name | ComputerPlayerMinisterBuildingPlace |
| Range | 0x41372f-0x4138e1 434 sha256:6eeac0ee419929758e0eae75986d29adcb5220288961087e0885fe80cb9cb384 |
| System | 12 |
| File | 12_computer_players/0x41372f_ComputerPlayerMinisterBuildingPlace.md |
| Status | written |
| Build order | 24 |
| Tracker | 496 |
| Rules | F33.8 |
| Arguments | stdcall ret 0x10; player:ptr@[ebp+8] (player record); slot:ptr@[ebp+0xc] (the minister's slot record, player + 0x5a + 0x56 x minister); only_territory:ptr@[ebp+0x10] (territory record to try alone, or 0 for every territory of the colony's list); purpose:u32@[ebp+0x14] (what the building is wanted for, a bar code: 12 food, 13 wood, 3 iron, 15 energy, 4 endurium; any other value is no resource purpose) |
| Returns | i32@eax 1 when the building was started; 0 when nothing was started (no wanted building, no site, cannot pay, waiting on a poor site, or the start was refused) |
| Reads | slot + 0 (u8 minister number), + 0x24 (i16 upkeep grant, granted value 11), + 0x3e (i16 power share), + 0x44 (i16 wanted building type), + 0x46 (i16 turn the poor site was first met, 0 none); player + 0 (i8 player number); 0x4ed500:u32 turn number (its low 16 bits read at 0x4137a1, all 32 bits at 0x4137b1); 0x4b4d14:i32 colony summary wood stock (0x4b4ce8 + 0x20 + 4 x 3); 0x498bc4:i32 the Colonizer's wood cost, 10 (unit cost table 0x498798 + 24 x 44 + 12); 0x4979b0:i8 building table + 0xc energy upkeep, low byte (40-byte records from 0x4979a4); 0x4b4d60:the colony's territory list ring, first entry (the address is passed as a number); local price record and site outputs filled by ComputerPlayerMinisterBuildingSiteFind 0x413583 |
| Writes | slot + 0x46 (u16 the turn number when a poor site is first met; 0 when the 3 turns have passed and before a build); slot + 0x3e (u16 power share less the building's energy upkeep); slot + 0x24 (u16 upkeep grant plus the energy upkeep); building + 0xe (u8 owning minister number) of the new building; through callees: the minister's budget and the shared pool (0x4124cc), a new Expand task force (0x41bc04), the new building (0x4457ff) |
| Random | none |
| Calls | 0x413583 ComputerPlayerMinisterBuildingSiteFind; 0x41bc04 ComputerTaskForceExpandForPurposeRequest; 0x4457ff SendBuildingStart; 0x4124cc ComputerPlayerBudgetSpendOnCost |
| Called by | 0x417fd8 DefenseMinisterDefensePlace; 0x4183cc CommerceMinisterListedBuildingsPlace; 0x418a06 GovernmentMinisterOrders; 0x418e72 LaborMinisterWantedBuildingsPlace; 0x419eb9 TechnologyMinisterOrders; 0x41ba63 WarMinisterOrders |
| Data | buildings.csv; units.csv; computer_players.json#tables.expand_purposes |
| Tests |  |

## What it does

Places a minister's wanted building (slot + 0x44, spec F33.8): it asks the site finder 0x413583 and builds at once on a good site with the human build command 0x4457ff, pays the price out of the minister's budget, moves the energy upkeep from the power share to the upkeep grant and gives the building to the minister. On a poor site it notes the turn and builds once 3 turns have passed; until then a farm for wood builds at once while the wood stock is below 10, a resource purpose (food, wood, iron, energy, endurium as Expand purposes 1 to 5) builds at once only when the site is worth under 15 and 0x41bc04 answers 0, and any other purpose asks for an Expand task force for housing; with no free room anywhere it asks for an Expand task force for housing with value 0.

## How it is used

Called by the ministers' orders steps (Defense 0x417fd8, Commerce 0x4183cc, Government 0x418a06, Labor 0x418e72, Technology 0x419eb9, War 0x41ba63), each with its own purpose.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x44; push ebx; push esi; push edi ; 0x41372f-0x413737
ptr slot = argument 2     # the minister's slot record (ebx)    ; 0x413738
u32 expand_purpose = 0     # Expand purpose while the site is poor (local_0x10) ; 0x41373b-0x41373d
i32 type = sx16(i16[slot + 0x44])     # wanted building type (esi) ; 0x413740
if type == 0, return 0     # no wanted building                  ; 0x413744-0x413746
# local_0x4 site territory, local_0x8 site square, local_0xc site value, local_0x44 price record (13 32-bit numbers)
i32 result = ComputerPlayerMinisterBuildingSiteFind 0x413583(argument 1, slot, argument 3, type, argument 4, 0x4b4d60, address of local_0x4, address of local_0x8, address of local_0xc, address of local_0x44)     # player record, slot, only territory, type, purpose, first entry of the colony's territory list ring (edi) ; 0x41374c-0x413771
if result == -1, return 0     # the site finder never gives -1   ; 0x413773-0x413776
if result == 0     # affordable but no free room (result - 1 borrows) ; 0x41377c-0x41377f
    ComputerTaskForceExpandForPurposeRequest 0x41bc04(sx8(i8[argument 1 + 0]), 1, 0, 0)     # player number, minister 1 War, purpose 0 housing, value to beat 0 ; 0x4138c4-0x4138d1
    return 0                                                     ; 0x4138d6
end
if result == 1, return 0     # cannot pay anywhere               ; 0x413785
if result == 2, go to poor_site     # result - 2 == 0            ; 0x41378b-0x41378c
if result == 3, go to build     # result - 3 == 0: a good site   ; 0x41378e-0x41378f
return 0     # any other result                                  ; 0x413795
poor_site: if u16[slot + 0x46] == 0     # no turn noted yet      ; 0x41379a-0x41379f
    u16[slot + 0x46] = u16[0x4ed500]     # note the turn number (its low 16 bits); then on to the purpose test ; 0x4137a1-0x4137ab
else
    if i32[0x4ed500] - sx16(i16[slot + 0x46]) >= 3 (signed)     # 3 turns have passed since the noted turn ; 0x4137ad-0x4137bc
        u16[slot + 0x46] = 0                                     ; 0x4137be
        go to build     # build on the poor site anyway          ; 0x4137c4
    end
end
u32 purpose = argument 4     # the purpose the building is wanted for ; 0x4137c9
if purpose <= 15 (unsigned)     # above 15 keeps Expand purpose 0 ; 0x4137cc-0x4137cf
    switch purpose through index table 0x4137de and jump table 0x4137ee     # cases from d.sh func; the byte load keeps the upper bytes of eax, which are 0; cases 0, 1, 2, 5 to 11 and 14 keep Expand purpose 0 ; 0x4137d1-0x4137d7
    # table 0x4137de, 16 bytes (index)
    # table 0x4137ee, 24 bytes (jump)
        case 12: expand_purpose = 1     # farm wanted for food   ; 0x413806-0x41380d
        case 13: if i32[0x4b4d14] < i32[0x498bc4] (signed), go to build     # farm wanted for wood: the wood stock is below the Colonizer's wood cost (10), build at once ; 0x41380f-0x41381a
                 expand_purpose = 2                              ; 0x41381c-0x413823
        case 3: expand_purpose = 3     # mine wanted for iron    ; 0x413825-0x41382c
        case 15: expand_purpose = 4     # Nuclear Plant wanted for energy ; 0x41382e-0x413835
        case 4: expand_purpose = 5     # mine wanted for endurium ; 0x413837
    end
end
if expand_purpose == 0     # any other purpose: an Expand task force for housing, and wait ; 0x41383e-0x413842
    ComputerTaskForceExpandForPurposeRequest 0x41bc04(sx8(i8[argument 1 + 0]), 1, expand_purpose, i32 local_0xc)     # player number, minister 1 War, purpose 0, value to beat the site value ; 0x413844-0x413853
    return 0                                                     ; 0x413858
end
if i32 local_0xc >= 15 (signed), return 0     # a site worth 15 or more: wait ; 0x41385a-0x41385e
if ComputerTaskForceExpandForPurposeRequest 0x41bc04(sx8(i8[argument 1 + 0]), 1, expand_purpose, i32 local_0xc) != 0, return 0     # one for that resource exists or was formed: wait ; 0x413860-0x413876
build: u16[slot + 0x46] = 0     # clear the noted turn           ; 0x413878
ptr building = SendBuildingStart 0x4457ff(local_0x4, type, local_0x8)     # site territory, type, site square (edi) ; 0x41387e-0x41388a
if building == 0, return 0     # not started                    ; 0x41388c-0x41388e
ComputerPlayerBudgetSpendOnCost 0x4124cc(slot, address of local_0x44)     # pay the price out of the minister's budget ; 0x413890-0x413895
u16[slot + 0x3e] = trunc16(u16[slot + 0x3e] - sx8(i8[0x4979b0 + type * 40]))     # power share less the energy upkeep (building table + 0xc, low byte) ; 0x41389a-0x4138a5
u16[slot + 0x24] = trunc16(u16[slot + 0x24] + sx8(i8[0x4979b0 + type * 40]))     # upkeep grant (granted 16-bit value 11) plus the energy upkeep ; 0x4138a9-0x4138b4
u8[building + 0xe] = u8[slot + 0]     # the building belongs to the slot's minister ; 0x4138b8-0x4138ba
return 1                                                         ; 0x4138bd-0x4138c2
# every "return 0" above leaves through 0x4138d6 (eax = 0)
return 0                                                         ; 0x4138d6
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x4138d8-0x4138de
```
