# 0x427695 SkirineenTechnologyDialogOfferDescriptionShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427695 |
| Name | SkirineenTechnologyDialogOfferDescriptionShow |
| Range | 0x427695-0x42775a 197 sha256:a4c540f3b9d66b9d7890b7fe34f326c06609a0bd02fe4bf37ba8e689feabf12b |
| System | 13 |
| File | 13_interface/0x427695_SkirineenTechnologyDialogOfferDescriptionShow.md |
| Status | written |
| Build order | 7 |
| Tracker | 883 |
| Rules | Formulas 14 |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (the Skirineen technology dialog, template 10250); technology:i32@[ebp+0xc] (technology number of the selected offer, from the offer list 0x4bf7dc; 0 when the command routine finds no row selected) |
| Returns | none (eax is left as 0x427324 left it) |
| Reads | 0x47fa78:ptr local player record (passed to 0x44dd41, which does not read it); 0x498be4 technology table, 40-byte records by technology number (the address is used as a number): record + 0x14 (ptr name text), + 0x20, + 0x22, + 0x24 (i16 leads_to1 to leads_to3, tested as 16-bit values for 0, then read signed); 0x498bf8:ptr technology table + 0x14 name text of each leads-to technology (0x498bf8 + 40 x technology); 0x4a14a0:ptr the format text of the description (name, 'ResearchCost', a number, four empty lines, 'Leads To', three names); 0x478263 the text ' ' (one space; the address is used as a number); 0x4bf860:u32 painting panel window of the Skirineen technology dialog (set by its initialization 0x42777d) |
| Writes | the 1,024-byte local text (ebp-0x404); local_0x4 (ebp-0x4, the second leads-to name) |
| Random | none |
| Calls | 0x44dd41 TechnologyResearchCost; 0x461e8c; 0x465a55; 0x427324 SkirineenTechnologyDialogPicturePanelDraw |
| Called by | 0x42777d SkirineenTechnologyDialogInitialize; 0x427824 SkirineenTechnologyDialogCommand |
| Data | technologies.csv; strings.json#tables.string_pointers; strings.json#tables.one_character_texts; dialogs.json#dialogs.10250 |
| Tests |  |

## What it does

Writes the description of one Skirineen technology offer into text 8 of the Skirineen technology dialog (10250): the technology's name, its research cost (0x44dd41, the research points, not the list price or the charge of Formulas 14) and the names of the first three technologies it leads to (one space for each that is 0); then redraws the painting panel with the technology's painting (index technology - 1, so technology 0 draws nothing).

## How it is used

Called by the dialog's initialization 0x42777d with the technology of the selected row (the first offer when LB_GETCURSEL gives -1) and by its command routine 0x427824 for every notification of list 6 (case 6, 0x42799e), with technology 0 when no row is selected.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x404; push ebx; push esi; push edi ; 0x427695-0x4276a0
# local_0x404 is the 1,024-byte description text; local_0x4 holds the second "leads to" name
i32 technology = argument 2     # technology number of the selected offer (0 when no row is selected) ; 0x4276a1
ptr record = technology     # becomes the technology record, 40 bytes each from 0x498be4 ; 0x4276a4
record = record << 3     # wraps                             ; 0x4276a6
record = record + record * 4     # technology x 40            ; 0x4276a9
record = record + 0x498be4     # 0x498be4 technology table (40-byte records) ; 0x4276ac
i32 research_cost = TechnologyResearchCost 0x44dd41(u32[0x47fa78], record)     # 0x47fa78 local player record (not read by the callee); the record's research cost, + 0x1e ; 0x4276b2-0x4276b9, 0x4276be
ptr no_name = 0x478263     # the text " " (one space), shown for a "leads to" entry of 0 ; 0x4276c0
if u16[record + 0x20] != 0     # leads_to1                    ; 0x4276c5-0x4276ca
    ptr leads_to_name_1 = u32[0x498bf8 + sx16(i16[record + 0x20]) * 40]     # 0x498bf8 technology table + 0x14 name text of that technology ; 0x4276cc-0x4276d3, 0x4276da
else
    leads_to_name_1 = no_name                                ; 0x4276dc
end
if u16[record + 0x22] != 0     # leads_to2                    ; 0x4276de-0x4276e3
    ptr leads_to_name_2 = u32[0x498bf8 + sx16(i16[record + 0x22]) * 40]     # name text of that technology ; 0x4276e5-0x4276ec, 0x4276f3
else
    leads_to_name_2 = no_name                                ; 0x4276f5
end
local_0x4 = leads_to_name_2                                  ; 0x4276f7
if u16[record + 0x24] != 0     # leads_to3; leads_to4 (+ 0x26) is never shown ; 0x4276fa-0x4276ff
    ptr leads_to_name_3 = u32[0x498bf8 + sx16(i16[record + 0x24]) * 40]     # name text of that technology ; 0x427701-0x427708, 0x42770f
else
    leads_to_name_3 = no_name                                ; 0x427711
end
call 0x461e8c(address of local_0x404, u32[0x4a14a0] "%s\n\nResearchCost\n%d\n\n\n\n\nLeads To\n%s\n%s\n%s", u32[record + 0x14], research_cost, leads_to_name_1, local_0x4, leads_to_name_3)     # C runtime sprintf: the technology's name, research cost and three "leads to" names; cdecl, caller removes 28 bytes ; 0x427713-0x427730
SetDlgItemTextA 0x465a55(argument 1, 8, address of local_0x404)     # text 8, the technology panel of template 10250 ; 0x427733-0x42773f
SkirineenTechnologyDialogPicturePanelDraw 0x427324(u32[0x4bf860], technology - 1)     # 0x4bf860 painting panel window; painting index technology - 1 (-1 for technology 0, which draws nothing) ; 0x427744-0x42774c
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x427751-0x427757
```
