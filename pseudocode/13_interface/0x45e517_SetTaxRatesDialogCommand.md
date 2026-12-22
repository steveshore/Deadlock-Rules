# 0x45e517 SetTaxRatesDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45e517 |
| Name | SetTaxRatesDialogCommand |
| Range | 0x45e517-0x45e681 362 sha256:172ad51445bfcea955f78eabe44347228e3a3afab7ff134227615cab4cea8344 |
| System | 13 |
| File | 13_interface/0x45e517_SetTaxRatesDialogCommand.md |
| Status | written |
| Build order | 24 |
| Tracker | 2050 |
| Rules | F37.9 + P10 |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (window of the Set Tax Rates dialog 11000); word_parameter:u32@[ebp+0xc] (wParam of WM_COMMAND: control id in the low 16 bits, notification code in the high 16 bits; the notification code is never tested) |
| Returns | none (eax is left as the last call or the id arithmetic left it; the procedure 0x45e681 returns 1 itself) |
| Reads | 0x47fa78:ptr local player record (+ 0xb i8 colony tax level 0 to 5, read sign-extended by OK); 0x4dd920:u32 local player; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number; + 0x20 i8 owner, + 0x26 i8 tax adjustment; records 0 to 111); 0x57f648:i32 saved tax adjustments, 112 x 32-bit, one per territory record 0 to 111 (OK compares all 32 bits, Cancel puts back the low byte); 0x57f808:u8 saved colony tax level (the low byte of the 32-bit save); 0x57f644:ptr Set Tax Rates shown territory record |
| Writes | 0x4f2444:u8 territory tax adjustment (territory records 0x4f241e + 0x6ce x number, + 0x26; records 0 to 111, put back by Cancel); player+0xb:u8 local colony tax level (the record at 0x47fa78; a radio 513 to 518 sets id - 513, Cancel the saved level); shown_territory+0x26:u8 tax adjustment of the record at 0x57f644 (a radio 10 to 12 sets id - 11: -1, 0 or +1) |
| Random | none |
| Calls | 0x445e95 SendColonyTaxLevel; 0x445ed8 SendTerritoryTaxAdjustment; 0x4659a7; 0x43b9d9 HelpDialogOpenAtEntry; 0x45e209 SetTaxRatesDialogReadoutsUpdate; 0x45e154 SetTaxRatesDialogNextTerritoryFind; 0x45e30e SetTaxRatesDialogTerritoryShow; 0x45e1b0 SetTaxRatesDialogPreviousTerritoryFind |
| Called by | 0x45e681 SetTaxRatesDialogProcedure |
| Data | dialogs.json |
| Tests |  |

## What it does

The Set Tax Rates dialog's (11000) WM_COMMAND handler, by control id with no notification test: OK (1) sends command 33 with the colony level (0x445e95), then command 34 (0x445ed8) for each territory record 0 to 111 that the local player owns and whose adjustment differs from the one saved at opening, and ends the dialog; Cancel, Esc or the close box (2) puts back the saved colony level and all 112 saved adjustments and ends the dialog; Advice (9) opens the help at Interface entry 8 (Taxes Button); an adjustment radio 10 to 12 writes id - 11 into the shown territory's + 0x26 and a colony level radio 513 to 518 writes id - 513 into the local player's + 0xb, each followed by the readouts 0x45e209; Prev. (20) and Next (21) show the previous or next owned land territory (0x45e1b0, 0x45e154, then 0x45e30e and 0x45e209) when there is one; every other id does nothing.

## How it is used

Called only by the Set Tax Rates procedure 0x45e681 for WM_COMMAND (at 0x45e6f5, with the dialog and wParam), which then returns 1. The radios write the local records directly (no command, no toolbar refresh) and only OK sends them, the colony level always, changed or not; EndDialog gets the whole wParam (1 or 2 in the lower 16 bits), which SetTaxRatesDialogOpen 0x43364c does not use. Draw order: it draws no random number itself, and neither do 0x445e95 (with ColonyTaxLevelApply 0x435d3e > ToolbarReadoutsRefresh 0x44c27b, whose stats-bar path reaches 0x42a312 only as a forecast, which skips its Art roll at 0x42a497) and 0x445ed8 (with 0x4335f3); the command send 0x446945 they call waits and pumps only for a computer player (type 3 or more), never for the local player passed here; 0x45e209 reaches 0x42a312 only as a forecast through 0x43f4b5 > 0x43f3b8, which draws nothing (spec .344005); 0x45e154, 0x45e1b0, 0x45e30e and EndDialog draw none; while the Help box 0x43b9d9 is open its modal message loop lets the main window's timer run the copy check, one first-generator draw a tick from turn 20 (spec .496108).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x45e517-0x45e51b
u32 word_parameter = argument 2     # wParam of WM_COMMAND: control id in the low 16 bits, notification code in the high 16 bits (never tested) ; 0x45e51c
i32 control = zx16(trunc16(word_parameter))                  ; 0x45e51f
if control < 10 (signed)                                     ; 0x45e522-0x45e525
    if control == 1     # OK (control - 1)                    ; 0x45e527-0x45e528
        SendColonyTaxLevel 0x445e95(u32[0x4dd920] local player, sx8(i8[u32[0x47fa78] + 0xb]))     # 0x47fa78 local player record; command 33 with the colony level, sent whether it changed or not ; 0x45e56e-0x45e57e
        i32 number = 0                                       ; 0x45e583
        while number < 0x70 (signed)     # tested at the end of each pass; the first pass always runs; territory records 0 to 111 ; 0x45e5bc-0x45e5bf
            ptr territory = number * 0x6ce + 0x4f241e     # territory record number (signed product, lower 32 bits kept) ; 0x45e585-0x45e58b
            if sx8(i8[territory + 0x20]) == u32[0x4dd920]     # owner is the local player ; 0x45e591-0x45e59b
                if sx8(i8[territory + 0x26]) != i32[0x57f648 + number * 4]     # tax adjustment differs from the one saved when the dialog opened ; 0x45e59d-0x45e5a8
                    SendTerritoryTaxAdjustment 0x445ed8(u32[0x4dd920] local player, number, sx8(i8[territory + 0x26]))     # command 34 ; 0x45e5aa-0x45e5b6
                end
            end
            number = number + 1                              ; 0x45e5bb
        end
        EndDialog 0x4659a7(argument 1 dialog, word_parameter)     # ends with the whole wParam (1 in the lower 16 bits) ; 0x45e5c1-0x45e5c5
        return     # jumps to the frame exit                 ; 0x45e5ca
    else if control == 2     # Cancel, Esc or the close box (control - 1 - 1) ; 0x45e52a-0x45e52b
        u8[u32[0x47fa78] + 0xb] = u8[0x57f808]     # the colony level saved when the dialog opened (its low byte) put back ; 0x45e5cf-0x45e5da
        i32 number = 0                                       ; 0x45e5dd
        while number < 0x70 (signed)     # tested at the end of each pass; the first pass always runs; territory records 0 to 111, owned or not ; 0x45e5f4-0x45e5f7
            u8[0x4f2444 + (number * 0x367) * 2] = u8[0x57f648 + number * 4]     # 0x4f2444 territory tax adjustment (record number + 0x26) set back to the low byte of its saved value ; 0x45e5df-0x45e5ec
            number = number + 1                              ; 0x45e5f3
        end
        EndDialog 0x4659a7(argument 1 dialog, word_parameter)     # ends with the whole wParam (2 in the lower 16 bits) ; 0x45e5f9-0x45e5fd
        return     # jumps to the frame exit                 ; 0x45e602
    else if control == 9     # Advice (control - 1 - 1 - 7); any other id below 10 jumps to the frame exit ; 0x45e531-0x45e53a
        HelpDialogOpenAtEntry 0x43b9d9(argument 1 dialog, 0, 8)     # topic 0 Interface, entry 8 Taxes Button ; 0x45e604-0x45e60b
        return     # jumps to the frame exit                 ; 0x45e610
    end
else
    if control - 10 < 3 (unsigned)     # adjustment radios 10 Reduced, 11 Standard, 12 Increased ((control - 10) - 3 borrows) ; 0x45e53f-0x45e545
        # 0x57f644 is not tested for 0: the radios are hidden whenever no territory of the local colony is shown (0x45e30e)
        u8[u32[0x57f644] + 0x26] = trunc8(word_parameter + 0xf5)     # 0x57f644 Set Tax Rates shown territory record; its tax adjustment = id - 11: -1, 0 or +1 ; 0x45e628-0x45e632
        SetTaxRatesDialogReadoutsUpdate 0x45e209(argument 1 dialog) ; 0x45e635-0x45e638
        return     # jumps to the frame exit                 ; 0x45e63d
    else if control == 20     # Prev. (control - 10 - 3 - 7)  ; 0x45e54b-0x45e54e
        i32 found = SetTaxRatesDialogPreviousTerritoryFind 0x45e1b0()     # previous owned land territory, or -1 ; 0x45e65e-0x45e663
        if found != -1                                       ; 0x45e665-0x45e668
            SetTaxRatesDialogTerritoryShow 0x45e30e(argument 1 dialog, found) ; 0x45e66a-0x45e66e
            SetTaxRatesDialogReadoutsUpdate 0x45e209(argument 1 dialog) ; 0x45e673-0x45e676
        end
    else if control == 21     # Next (control - 20 - 1)        ; 0x45e554-0x45e555
        i32 found = SetTaxRatesDialogNextTerritoryFind 0x45e154()     # next owned land territory, or -1 ; 0x45e63f-0x45e644
        if found != -1                                       ; 0x45e646-0x45e649
            SetTaxRatesDialogTerritoryShow 0x45e30e(argument 1 dialog, found) ; 0x45e64b-0x45e64f
            SetTaxRatesDialogReadoutsUpdate 0x45e209(argument 1 dialog) ; 0x45e654-0x45e657
            return     # jumps to the frame exit             ; 0x45e65c
        end
    else if control - 513 < 6 (unsigned)     # colony level radios 513 No Taxes to 518 Oppressive Taxes ((control - 21 - 0x1ec) - 6 borrows); any other id jumps to the frame exit ; 0x45e55b-0x45e569
        u8[u32[0x47fa78] + 0xb] = trunc8(word_parameter - 1)     # local colony tax level = id - 513 (the low byte of id - 1): 0 to 5 ; 0x45e612-0x45e61b
        SetTaxRatesDialogReadoutsUpdate 0x45e209(argument 1 dialog) ; 0x45e61e-0x45e621
        return     # jumps to the frame exit                 ; 0x45e626
    end
end
frame pop esi; pop ebx; pop ebp; ret 8                       ; 0x45e67b-0x45e67e
```
