# 0x45aae7 ResearchDialogTechnologyDetailsShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45aae7 |
| Name | ResearchDialogTechnologyDetailsShow |
| Range | 0x45aae7-0x45ac65 382 sha256:6eb152a4831fa1e75256b5f20f2da3793185cf8c1276587e3b663a62237aa5f4 |
| System | 13 |
| File | 13_interface/0x45aae7_ResearchDialogTechnologyDetailsShow.md |
| Status | written |
| Build order | 17 |
| Tracker | 1970 |
| Rules | F37.5 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the Assign Research Project dialog window, template 10250); technology:i32@[ebp+0xc] (technology number, 0 to 35: the current research or the list's selected technology) |
| Returns | none (eax is left as ResearchDialogPicturePanelDraw 0x45aa34 returned it) |
| Reads | 0x47fa78:ptr local player record (passed to 0x44dd41 and 0x44dd4f); 0x4dd920:u32 local player number (passed to 0x43f4b5); 0x498be4:technology table, 40-byte records (the address is used as a number: the record of the technology); technology+0x14 (ptr name text); technology+0x20, +0x22, +0x24 (i16 the first three leads-to technology numbers, tested for 0 as u16, read sign-extended); 0x498bf8:ptr technology table + 0x14 name text (indexed by a leads-to technology number x 40); 0x4a11ec:ptr text 'Never'; 0x4a11f0:ptr text '1 turn'; 0x4a11f4:ptr text '%s turns'; 0x4a11f8:ptr text 'Finished'; 0x4a145c:ptr text '%s\n\nResearch Cost\n%d\n\nMonths To Complete\n%s\n\nLeads To\n%s\n%s\n%s'; 0x4af182:text ' ' (one space; the address is used as a number); 0x57f2ac:u32 the dialog's painting panel window (made by 0x43b6f0 at initialization) |
| Writes | none (its own locals only; the callee ColonySummaryBuild 0x43f4b5 rewrites the local player's research points, player + 0x3c, and each owned territory's forecast and wanted levels through 0x43f3b8) |
| Random | none |
| Calls | 0x44dd41 TechnologyResearchCost; 0x43f4b5 ColonySummaryBuild; 0x44dd4f TechnologyResearchTurnsToComplete; 0x461e8c; 0x441405 NumberToTextWithThousandsCommas; 0x465a55; 0x45aa34 ResearchDialogPicturePanelDraw |
| Called by | 0x45ac91 ResearchDialogInitialize; 0x45af0f ResearchDialogCommand |
| Data | technologies.csv; strings.json#tables.string_pointers; strings.json#tables.one_character_texts |
| Tests |  |

## What it does

Fills the Research dialog's technology panel (control 8) for one technology: its name, Research Cost (0x44dd41, + 0x1e, as a plain number), Months To Complete from 0x44dd4f ('Never' at 0 or below, '1 turn', else '<n> turns' with thousands commas), and Leads To, the names of its first three follow-on technologies (+ 0x20, + 0x22, + 0x24) with a single space for an empty place; then it draws the technology's painting (0x45aa34 with the technology number less 1). Before the turns it builds a colony summary of the local player (0x43f4b5) only to bring the research points (player + 0x3c) up to date; the summary itself is not read.

## How it is used

The initialization 0x45ac91 calls it at 0x45aefb with the current research (player + 0x3a), or with the list's selected technology (0x45ac65) when nothing is being researched; the commands 0x45af0f call it at 0x45b043 for every command from list 6 (only the id 16-bit value is compared, so any notification) with the selected technology from 0x45ac65, which is -1 with no selection and is not tested here. Draw order: the routine draws no random number itself; ColonySummaryBuild 0x43f4b5 > ColonySummaryAddTerritory 0x43f3b8 > 0x42a312 (territory production only as a forecast, second argument 0), which skips its only draw, the Art roll at 0x42a497 (RandomBelowLimit 0x440678, second generator; skipped at 0x42a47c), so that path draws no random number; no other callee draws (0x44dd41, 0x44dd4f, 0x441405, 0x45aa34 and its callees have Random none). After the call at 0x45b043 the caller itself draws the first generator at 0x45b048 (the 1 in 10 advisor clip).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x4a0; push ebx; push esi; push edi ; 0x45aae7-0x45aaf2
i32 technology = argument 2     # technology number ; 0x45aaf3
ptr record = technology * 8     # wraps ; 0x45aaf6-0x45aaf8
record = record + record * 4     # technology x 40 ; 0x45aafb
record = record + 0x498be4     # 0x498be4 technology table, 40-byte records: the technology's record ; 0x45aafe
i32 research_cost = TechnologyResearchCost 0x44dd41(u32[0x47fa78], record)     # 0x47fa78 local player record (not read by the callee); technology + 0x1e ; 0x45ab04-0x45ab0b, 0x45ab10
ptr blank_text = 0x4af182     # the text " " (one space) for an empty Leads To place ; 0x45ab13
ColonySummaryBuild 0x43f4b5(address of summary at ebp - 0x4a0, u32[0x4dd920])     # 0x4dd920 local player number; the 0x78-byte summary is not read afterwards: the call is for its side effect, the local player's research points (player + 0x3c) made current ; 0x45ab18-0x45ab25
i32 turns = TechnologyResearchTurnsToComplete 0x44dd4f(u32[0x47fa78], technology)     # -1 when the work left is 0, 0 with no research points, else 1 or more ; 0x45ab2a-0x45ab31, 0x45ab36
if turns > 0 (signed) ; 0x45ab39-0x45ab3b
{
    if turns < 1 (signed)     # never true: turns is above 0 here ; 0x45ab3d-0x45ab41
    {
        call 0x461e8c(address of turns_text at ebp - 0x418, u32[0x4a11f8] "Finished")     # C runtime sprintf into the 16-byte local; cdecl, caller removes 8 bytes ; 0x45ab43-0x45ab58
    }
    else if turns == 1 ; 0x45ab5a-0x45ab5e
    {
        call 0x461e8c(address of turns_text at ebp - 0x418, u32[0x4a11f0] "1 turn")     # C runtime sprintf; cdecl, caller removes 8 bytes ; 0x45ab60-0x45ab75
    }
    else
    {
        ptr number_text = NumberToTextWithThousandsCommas 0x441405(turns, address of number_text at ebp - 0x428)     # 16-byte local, a comma every three digits ; 0x45ab77-0x45ab81
        call 0x461e8c(address of turns_text at ebp - 0x418, u32[0x4a11f4] "%s turns", number_text)     # C runtime sprintf; cdecl, caller removes 12 bytes ; 0x45ab86-0x45ab9c
    }
}
else
{
    copy the text u32[0x4a11ec] "Never" with its ending 0 into turns_text at ebp - 0x418     # inline strcpy: the length by repne scasb, then 4 bytes at a time and the 0 to 3 bytes left; esi and edi are saved and restored around it ; 0x45ab9e-0x45abcb
}
if u16[record + 0x20] != 0     # first leads-to technology number ; 0x45abcc-0x45abd1
{
    ptr first_name = u32[0x498bf8 + sx16(i16[record + 0x20]) * 40]     # 0x498bf8 technology table + 0x14 name text of that technology ; 0x45abd3-0x45abe1
}
else
{
    first_name = blank_text ; 0x45abe3
}
if u16[record + 0x22] != 0     # second leads-to technology number ; 0x45abe5-0x45abea
{
    ptr second_name = u32[0x498bf8 + sx16(i16[record + 0x22]) * 40] ; 0x45abec-0x45abfa
}
else
{
    second_name = blank_text ; 0x45abfc
}
if u16[record + 0x24] != 0     # third leads-to technology number ; 0x45abfe-0x45ac03
{
    ptr third_name = u32[0x498bf8 + sx16(i16[record + 0x24]) * 40] ; 0x45ac05-0x45ac13
}
else
{
    third_name = blank_text ; 0x45ac15
}
blank_text = third_name     # esi reused ; 0x45ac17
call 0x461e8c(address of panel_text at ebp - 0x408, u32[0x4a145c] "%s\n\nResearch Cost\n%d\n\nMonths To Complete\n%s\n\nLeads To\n%s\n%s\n%s", u32[record + 0x14] name text, research_cost, address of turns_text, first_name, second_name, third_name)     # C runtime sprintf into the 1,024-byte local; cdecl, caller removes 32 bytes ; 0x45ac19-0x45ac3b
SetDlgItemTextA 0x465a55(argument 1 dialog, 8, address of panel_text)     # control 8, the panel text ; 0x45ac3e-0x45ac4a
technology = technology - 1 ; 0x45ac4f
ResearchDialogPicturePanelDraw 0x45aa34(u32[0x57f2ac], technology)     # 0x57f2ac the dialog's painting panel window; the technology number less 1 (below 0 draws nothing) ; 0x45ac50-0x45ac57
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x45ac5c-0x45ac62
```
