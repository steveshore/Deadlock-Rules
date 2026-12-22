# 0x45615a UnitOrdersDialogControlsFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45615a |
| Name | UnitOrdersDialogControlsFill |
| Range | 0x45615a-0x4564a2 840 sha256:3a6a68fbdab4f94154d28d6ea24abf8091eec4eac98069f35cbeb5603300e41b |
| System | 13 |
| File | 13_interface/0x45615a_UnitOrdersDialogControlsFill.md |
| Status | written |
| Build order | 4 |
| Tracker | 1911 |
| Rules | U10 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of the Unit Orders dialog 12900) |
| Returns | none (eax holds what SetDlgItemInt left; 0x4564a2 does not use it) |
| Reads | 0x57e9cc:ptr orders dialog's unit record (set by 0x4564a2); 0x57e9c8:u32 group orders flag (1 when Alt was held as the dialog opened, outside the tutorial; set by 0x4564a2); unit+0x6:i8 unit type; unit+0x8:i8 owner (player number); unit+0xb:text name (25 bytes); unit+0x24:i8 battle order; unit+0x25:i8 mission; unit+0x26:i8 retreat setting (percent); unit+0x28:i16 experience; unit+0x2a:i16 rank (0 to 2); unit+0x2c:i16 damage; 0x498540:ptr unit table (24-byte records by unit type), byte 0 to 3 name pointer; 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540; 1 infantry, 9 warhead); 0x498551:i8 unit table byte 17 move type (24-byte records from 0x498540; 2 sea); 0x4a1834:ptr experience level names (3 pointers by rank: Green, Veteran, ...); 0x4aec58:ptr mission names (20 pointers, missions 0 to 19); 0x4aeca8:ptr battle order names (19 pointers, orders 0 to 18); 0x47fa78:ptr local player record (+2 i8 race); 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, slots 0 to 6); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b877a:i16 race table row 27 Berserk switch (working table 0x4b8600 + 14 x 27, 16-bit value per race); 0x4b8788:i16 race table row 28 Juggernaut switch (working table 0x4b8600 + 14 x 28, 16-bit value per race); 0x4aef69:text format '%s\n%s\n%s\n%d%%\n%d%%' |
| Writes | unit+0x25:u8 mission (set to 0, No Mission, when the unit's mission is not offered); unit+0x24:u8 battle order (set to 0, Attack Normal, when not offered; set to 18, Attack Forts, for a warhead); dialog controls 11 (readout text), 23 (Mission list), 25 (Battle Orders list), 10 (name, one unit only), 16 (retreat setting) |
| Random | none |
| Calls | 0x423b46 DefenseOfMapUnit; 0x423bca BaseHitChanceOfMapUnit; 0x441405 NumberToTextWithThousandsCommas; 0x461e8c; 0x465a55; 0x455e35 UnitDetailsTextFill; 0x4560ad MissionAllowedForUnitGroup; 0x455cde MissionAllowedForUnit; 0x4659f5; 0x465a5b |
| Called by | 0x4564a2 UnitOrdersDialogInitialize |
| Data | units.csv; races.csv; strings.json#tables.string_pointers; strings.json#tables.pointer_tables.tables.mission_names; strings.json#tables.pointer_tables.tables.battle_order_names; strings.json#tables.code_literals; dialogs.json#dialogs |
| Tests |  |

## What it does

Fills the Unit Orders dialog (12900) for the unit in 0x57e9cc: the readout Type, Experience (with thousands commas), Rank, Accuracy (base hit chance) and Health (100 - damage x 100 / defense, rounded toward zero) in control 11, the second readout through 0x455e35, the Mission list 23 with each mission the unit (or in group orders every unit of the group) may take, Transfer entries only for a race other than the local colony's that some used player slot has, the Battle Orders list 25 (Berserk and Juggernaut only for infantry of a race with the switch, ships only Attack Normal, warheads only Attack Forts), the name box 10 for one unit and the retreat setting 16. A mission or battle order of the unit that is not offered is reset in the unit record (mission to 0, order to 0, for a warhead to 18).

## How it is used

Called once, from 0x4564a2, the WM_INITDIALOG step of the Unit Orders procedure 0x4567a7, after it has set 0x57e9cc and 0x57e9c8; each list entry carries its mission or order number as item data, which the OK step 0x456535 reads back from the selected entry.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, 0xfffffedc; push ebx; push esi; push edi ; 0x45615a-0x456165
# local_0x124 is experience_text: a 16-byte text buffer at [ebp - 0x124]; local_0x114 is readout_text: a 272-byte text buffer at [ebp - 0x114]
# u32[0x57e9cc] orders_unit is the unit record the dialog is for (set by 0x4564a2); the code reads the cell again at each use
ptr dialog = argument 1     # window of the Unit Orders dialog 12900 ; 0x456166
ptr unit_type_record = 0x498540 + sx8(i8[u32[0x57e9cc] orders_unit + 0x6]) * 24     # unit table record of the unit's type (shift by 3, then times 3) ; 0x456169-0x45617a
i32 defense = DefenseOfMapUnit 0x423b46(u32[0x57e9cc])     # at least 1, halved when the colony is unpaid ; 0x456180-0x456186
i32 health = 100 - (sx16(i16[u32[0x57e9cc] + 0x2c]) * 100) / defense     # damage taken as a share of the defense; signed multiply, lower 32 bits kept; signed divide, rounds toward zero, quotient kept ; 0x45618b-0x4561a3
i32 hit_chance = BaseHitChanceOfMapUnit 0x423bca(u32[0x57e9cc])     # the Accuracy line ; 0x4561a6-0x4561ac
ptr experience_shown = NumberToTextWithThousandsCommas 0x441405(sx16(i16[u32[0x57e9cc] + 0x28]) experience, address of experience_text)     # returns the buffer's address ; 0x4561c2-0x4561d3
call 0x461e8c(address of readout_text, 0x4aef69 "%s\n%s\n%s\n%d%%\n%d%%", u32[unit_type_record + 0] type name, experience_shown, u32[0x4a1834 + sx16(i16[u32[0x57e9cc] + 0x2a]) rank * 4] rank name, hit_chance, health)     # C runtime sprintf; cdecl, the caller removes 28 bytes ; 0x4561a5, 0x4561b1-0x4561bb, 0x4561d8-0x4561ec
SetDlgItemTextA 0x465a55(dialog, 11, address of readout_text)     # Type, Experience, Rank, Accuracy, Health ; 0x4561ef-0x4561f9
UnitDetailsTextFill 0x455e35(dialog, u32[0x57e9cc])     # fills the second readout, control 15 (Attack to Upkeep) ; 0x4561fe-0x456205
i32 owner_race = sx8(i8[0x4ed50e + sx8(i8[u32[0x57e9cc] + 0x8]) * 0x25e])     # race of the unit's owner (player records of 0x25e bytes; the code multiplies by 0x12f, then by 2) ; 0x45620a-0x456221
# the Mission list, control 23: missions 0 to 19 (13 to 19 are Transfer to the colony of race 0 to 6)
i32 mission = 0                                                  ; 0x456224
while mission < 20 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4562fe-0x456301
{
    if u32[0x57e9c8] group_orders != 0                           ; 0x456226-0x45622d
        i32 offered = MissionAllowedForUnitGroup 0x4560ad(u32[0x57e9cc], mission, owner_race) ; 0x45622f-0x456239
    else
        offered = MissionAllowedForUnit 0x455cde(u32[0x57e9cc], mission, owner_race) ; 0x456244-0x45624e
    end
    if offered != 0     # the test is made in each branch; the group branch then jumps over the other ; 0x45623e-0x456242, 0x456253-0x456255
    {
        if mission >= 13 (signed)     # a Transfer entry          ; 0x456257-0x45625a
        {
            i32 transfer_race = mission - 13                     ; 0x45625c
            if transfer_race == sx8(i8[u32[0x47fa78] local_player + 0x2])     # the local colony's own race ; 0x45625f-0x456268
                offered = 0     # the code jumps straight to the not-offered step ; 0x45626a
            else
            {
                i32 slot = 0                                     ; 0x45626c
                i32 race_in_play = 0                             ; 0x45626e
                while slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x456298-0x45629b
                {
                    if u8[0x4ed50d + slot * 0x25e] != 0 and sx8(i8[0x4ed50e + slot * 0x25e]) == transfer_race, race_in_play = 1     # a used player slot of that race (signed multiplies by 0x12f, then by 2) ; 0x456270-0x456292
                    slot = slot + 1                              ; 0x456297
                }
                offered = race_in_play     # 0 jumps to the not-offered step, 1 to the list entry ; 0x45629d-0x45629f
            }
        }
    }
    if offered == 0     # not offered: the jumps above land at 0x4562a1, which loads the unit record address ; 0x4562a1
    {
        if mission == sx8(i8[u32[0x57e9cc] + 0x25]), u8[u32[0x57e9cc] + 0x25] = 0     # the unit's mission becomes No Mission; then jumps to the next pass ; 0x4562a6-0x4562b7
    }
    else
    {
        i32 entry = SendDlgItemMessageA 0x4659f5(dialog, 23, 0x143 CB_ADDSTRING, 0, u32[0x4aec58 + mission * 4] mission name) ; 0x4562b9-0x4562cf
        SendDlgItemMessageA 0x4659f5(dialog, 23, 0x151 CB_SETITEMDATA, entry, mission) ; 0x4562d1-0x4562db
        if mission == sx8(i8[u32[0x57e9cc] + 0x25])     # the unit's mission ; 0x4562e0-0x4562eb
            SendDlgItemMessageA 0x4659f5(dialog, 23, 0x14e CB_SETCURSEL, entry, 0) ; 0x4562ed-0x4562f8
        end
    }
    mission = mission + 1                                        ; 0x4562fd
}
# the Battle Orders list, control 25: orders 0 to 18
i32 is_infantry = (sx8(i8[0x49854b + sx8(i8[u32[0x57e9cc] + 0x6]) * 24]) == 1)     # unit table byte 11 class 1; 1 or 0 (dec, then sete) ; 0x456307-0x45631f
i32 is_warhead = (sx8(i8[0x49854b + sx8(i8[u32[0x57e9cc] + 0x6]) * 24]) == 9)     # class 9; 1 or 0 ; 0x456322-0x456340
i32 is_ship = (sx8(i8[0x498551 + sx8(i8[u32[0x57e9cc] + 0x6]) * 24]) == 2)     # unit table byte 17 move type 2, sea; 1 or 0 ; 0x456343-0x456361
i32 berserk_offered = 1 if is_infantry != 0 and u16[0x4b877a + sx8(i8[0x4ed50e + sx8(i8[u32[0x57e9cc] + 0x8]) * 0x25e]) * 2] != 0, else 0     # race table row 27 Berserk switch, of the race of the unit's owner (read again from the player record) ; 0x456364-0x456394
i32 juggernaut_offered = 1 if is_infantry != 0 and u16[0x4b8788 + sx8(i8[0x4ed50e + sx8(i8[u32[0x57e9cc] + 0x8]) * 0x25e]) * 2] != 0, else 0     # race table row 28 Juggernaut switch ; 0x456397-0x4563c6
i32 order = 0                                                    ; 0x4563c9
while order < 19 (signed)     # tested at the end of each pass; the first pass always runs ; 0x456462-0x456465
{
    if (order == 1 and berserk_offered == 0) or (order == 2 and juggernaut_offered == 0) or (is_warhead != 0 and order != 18) or (is_ship != 0 and order != 0)     # not offered ; 0x4563cb-0x4563f4
    {
        if order == sx8(i8[u32[0x57e9cc] + 0x24]), u8[u32[0x57e9cc] + 0x24] = 0     # the unit's battle order becomes Attack Normal ; 0x4563f6-0x456408
        if is_warhead != 0, u8[u32[0x57e9cc] + 0x24] = 18     # Attack Forts, written again at every pass not offered; then jumps to the next pass ; 0x45640c-0x45641b
    }
    else
    {
        entry = SendDlgItemMessageA 0x4659f5(dialog, 25, 0x143 CB_ADDSTRING, 0, u32[0x4aeca8 + order * 4] battle order name) ; 0x45641d-0x456433
        SendDlgItemMessageA 0x4659f5(dialog, 25, 0x151 CB_SETITEMDATA, entry, order) ; 0x456435-0x45643f
        if order == sx8(i8[u32[0x57e9cc] + 0x24])     # the unit's battle order ; 0x456444-0x45644f
            SendDlgItemMessageA 0x4659f5(dialog, 25, 0x14e CB_SETCURSEL, entry, 0) ; 0x456451-0x45645c
        end
    }
    order = order + 1                                            ; 0x456461
}
if u32[0x57e9c8] group_orders == 0     # one unit: the name box shows its name (in group orders 0x4564a2 has put "Group orders" there) ; 0x45646b-0x456472
    SetDlgItemTextA 0x465a55(dialog, 10, u32[0x57e9cc] + 0xb)     # the unit's name, up to 24 characters ; 0x456474-0x456480
end
SetDlgItemInt 0x465a5b(dialog, 16, sx8(i8[u32[0x57e9cc] + 0x26]) retreat setting, 0)     # Retreat at n % damage, shown unsigned ; 0x456485-0x456494
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x456499-0x45649f
```
