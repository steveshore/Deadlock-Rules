# 0x422029 UnitListValidateAll
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x422029 |
| Name | UnitListValidateAll |
| Range | 0x422029-0x42212f 262 sha256:0076820d6a57c15a3e7bbfdc5f6815520b187a92a560aac52c8747e2321efecc |
| System | 13 |
| File | 13_interface/0x422029_UnitListValidateAll.md |
| Status | written |
| Build order | 4 |
| Tracker | 756;221;238 |
| Rules |  |
| Arguments | stdcall ret 4; test_number:i32@[ebp+8] (shown in the message box; the callers pass 1 to 9, one number for each call site) |
| Returns | none |
| Reads | 0x47792c-0x477960:u32 free list table of 13 values: entries 0 to 5 and 7 to 12 are guards that stay 0; 0x477944:ptr free list head (entry 6, the code reaches it as 0x47792c + 0x18); 0x4dd8c4:u32 main window; 0x4f2498:ptr territory records + 0x7a first invader (0x6ce-byte records from 0x4f241e, 112 of them); 0x4f2494:ptr territory records + 0x76 first defender (the same records); 0x56545e:unit records, 560 of 0x5c bytes (the address is used as a number); 0x477ba7:text of the message box (the address is passed only) |
| Writes | 0x47792c-0x477960:u32 free list table (a guard value found not 0 is set back to 0) |
| Random | none |
| Calls | 0x45f34c; 0x465a85; 0x465959; 0x421f23 UnitListValidateOne; 0x421e69 UnitListErrorDebugLogWrite |
| Called by | 0x422191 UnitFreeListRebuildAfterLoad; 0x422204 UnitListAddRecordFromFreeList; 0x42228d UnitListRemoveRecordToFreeList; 0x422318 UnitListMoveUnit; 0x4404a9 EconomyStepOfTurn |
| Data | strings.json#tables.code_literals; dialogs.json |
| Tests |  |

## What it does

Debug check of the unit lists. When a guard value beside the free list head is not 0 it shows the 'Army list validation error' box, clears that value and stops; otherwise it checks the free list and both unit lists of all 112 territories (0x421f23) and reports each of the 560 unit records that is on no list (0x421e69).

## How it is used

The test number tells the call site: 1 in 0x422191 (0x4221fc), 2 and 3 in 0x422204 (0x422214, 0x42227b), 4 and 5 in 0x42228d (0x4222a0, 0x4222f9), 6 and 7 in 0x422318 (0x422334, 0x422388), 8 and 9 in the economy step 0x4404a9 (0x4404bb, 0x440662). It changes nothing while the lists are sound, so the new version can leave it out.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x560; push ebx; push esi; push edi     # locals: text (256 bytes at [ebp-0x560]), marks (560 16-bit values at [ebp-0x460]) ; 0x422029-0x422034
i32 test_number = argument 1                                 ; 0x422035
ptr free_list_table = 0x47792c     # 13 32-bit values: entry 6 (+ 0x18, 0x477944) is the head of the free unit list, the others are guards that stay 0 ; 0x422038
call 0x45f34c(marks, 0, 0x460)     # C runtime memset: 1,120 bytes to 0; cdecl, the caller removes 12 bytes ; 0x42203d-0x422050
i32 entry = 0                                                ; 0x422053
while entry < 13 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4220a6-0x4220a9
    if entry != 6 and u32[free_list_table + entry * 4] != 0     # a guard has been overwritten ; 0x422055-0x42205e
        wsprintfA 0x465a85(text, 0x477ba7 "The freeArmies array has been over written!\nCalled from test #%d\n\nfreeArmies[%d] = %X = %d\nfreeArmies[6] = %X = %d", test_number, entry, u32[free_list_table + entry * 4], u32[free_list_table + entry * 4], u32[free_list_table + 0x18], u32[free_list_table + 0x18])     # cdecl, the caller removes 32 bytes ; 0x422060-0x42207f
        MessageBoxA 0x465959(u32[0x4dd8c4] main_window, text, 0x477adc "Army list validation error", 0)     # 0 = an OK button only ; 0x422082-0x422096
        u32[free_list_table + entry * 4] = 0                 ; 0x42209b-0x42209d
        return     # the rest of the check is skipped this time; jumps to the frame exit ; 0x4220a0
    end
    entry = entry + 1                                        ; 0x4220a5
end
UnitListValidateOne 0x421f23(u32[free_list_table + 0x18], marks, 1)     # the free list, kind 1 Free ; 0x4220ab-0x4220b7
i32 territory = 0                                            ; 0x4220bc
while territory < 112 (signed)     # every territory record, in use or not; tested at the end of each pass; the first pass always runs ; 0x4220f5-0x4220f8
    UnitListValidateOne 0x421f23(u32[0x4f2498 + territory * 0x6ce], marks, 2)     # territory + 0x7a first invader, kind 2 Invader ; 0x4220be-0x4220d4
    UnitListValidateOne 0x421f23(u32[0x4f2494 + territory * 0x6ce], marks, 3)     # territory + 0x76 first defender, kind 3 Defender ; 0x4220d9-0x4220ef
    territory = territory + 1                                ; 0x4220f4
end
i32 unit_number = 0                                          ; 0x4220fa
while unit_number < 560 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42211e-0x422124
    if u16[marks + unit_number * 2] == 0     # on no list    ; 0x4220fc-0x422105
        UnitListErrorDebugLogWrite 0x421e69(0x477c1a "An army is not on any list.", 0x56545e + unit_number * 0x5c, 0)     # the unit record; kind 0 No ; 0x422107-0x422118
    end
    unit_number = unit_number + 1                            ; 0x42211d
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x422126-0x42212c
```
