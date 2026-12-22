# 0x439737 WorldBuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439737 |
| Name | WorldBuild |
| Range | 0x439737-0x4398ea 435 sha256:f563d584b02694e9c53761b2b146ea4af4ce8c01ce1f74f9282d592d2695c1ae |
| System | 1 |
| File | 01_setup_world/0x439737_WorldBuild.md |
| Status | written |
| Build order | 11 |
| Tracker | 1227 |
| Rules | F18.2 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fb60:world settings base (the address is used as a number); 0x47fb60+0x4:u32 world seed 2 (0x47fb64); 0x47fb60+0x8:i16 territory count (0x47fb68); 0x47fb60+0xa:i8 world width in blocks (0x47fb6a); 0x47fb60+0xb:i8 world height in blocks (0x47fb6b); 0x47fb60+0x12:i8 territory size (0x47fb72); 0x47fb48:u32 player count (also read as u16); 0x4a1788:ptr text "Launching Colony Ship"; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; 0x4d2d10:u32 progress box window (the address is also used as a number) |
| Writes | 0x47fb60:u32 world seed 1 (a fresh draw, 0 to 32,767, at each start of the build); 0x47fb60+0x8:u16 territory count (0x47fb68): width x height / the larger of territory size and 12, at least 2 x players + 1, at most 104; 0x4d2d10:u32 progress box window (dialog 9850) |
| Random | second generator xN @0x439769 loop |
| Calls | 0x465abb; 0x4636e0 SecondGeneratorNextShort; 0x4636cc SecondGeneratorSetSeed; 0x465a55; 0x438c49 WorldBlockGridClear; 0x465a5b; 0x454266 VideoTick; 0x438944 WorldBuildMessagePumpAndQuitCheck; 0x438ca2 WorldTerritorySeedRectanglePlace; 0x438ed2 WorldTerritoriesGrowOverFreeBlocks; 0x439469 WorldTerrainAndOceansRoll; 0x4395c0 WorldUnassignedBlocksToTerritoryZero; 0x43c170 WorldTerritoryRecordsBuild; 0x43f115 WorldPictureMake; 0x4659c5; 0x43c64d SquareValuesOfAllTerritoriesSetUp; 0x43965c WorldTerrainColorPaletteLoad |
| Called by | 0x441680 NewGamePlayersAndWorldSetup |
| Data | dialogs.json; strings.json |
| Tests |  |

## What it does

Builds the world map (spec F18.2): opens the progress box (dialog 9850), draws world seed 1 and seeds the second generator with it, sets the territory count, then runs grid clear, seed rectangles for territories 1 to the count, growth, terrain and oceans, clean-up and records, starting again from a new world seed 1 whenever the records step fails; then it seeds the generator with world seed 2, draws the world picture (0x43f115), sets up the settlement squares and loads the terrain color palette. A quit seen by 0x438944 between the steps leaves at once.

## How it is used

Called by the new-game setup 0x441680 at 0x4417b9. Draw order of the second generator: the routine's own draw of world seed 1 (0x439769, SecondGeneratorNextShort; at the first start it is the draw after setup's two world seed draws, so the world follows from the game seed; on a retry it continues from the failed build); then, after reseeding with world seed 1, the draws of 0x438ca2 (per territory, per try: shape, column, row), 0x438ed2 (pass 1 per try column, row, start side and the acceptance draws of 0x438dbe; pass 2 one start side per free block), 0x439469 (one terrain roll per territory, then per ocean try size and start) and 0x43c170 (one name draw per record 0 to the count); 0x438c49 and 0x4395c0 draw nothing. After reseeding with world seed 2, the world picture 0x43f115 draws in the order its file gives; then, unless the quit flag is set, SquareValuesOfAllTerritoriesSetUp 0x43c64d makes the square rolls of TerritorySquareKindsAndBonusesRoll 0x43c563 (RandomBelowLimit 0x440678 at 0x43c5ed for the kind and 0x43c61a for the bonus; every land territory twice, every ocean territory once, in record order, as the file of 0x43c64d says); 0x43965c draws nothing. The calls 0x454266 (video frame advance) and 0x438944 (message pump 0x4411b8) reach only the first generator as far as the Calls cells show (advisor idle clips, 0x42aaa3); the pump draws nothing itself, and of the window messages it passes on, the main window's timer message runs GameTimerStep 0x444445, whose movie and music ticks draw from the first generator and whose received commands draw as the file of 0x44717a says (no copy-check draw while the turn number is below 20, 0x42fe68); the progress box's procedure 0x457b5c has no draw but through the same video frame advance 0x454266.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x439737-0x43973f
ptr settings = 0x47fb60     # world settings: + 0 world seed 1, + 4 world seed 2, + 8 territory count, + 0xa width, + 0xb height, + 0x12 territory size ; 0x439740
ptr dialog_cell = 0x4d2d10     # holds the progress box window ; 0x439745
u32[dialog_cell] = CreateDialogParamA 0x465abb(u32[0x4dd8bc] program handle, 0x267a, u32[0x4dd8c4] main window, 0x457b5c, 0)     # dialog 9850 Approaching Gallius IV, procedure 0x457b5c ; 0x43974a-0x439767
retry: u32[settings + 0] = SecondGeneratorNextShort 0x4636e0()     # world seed 1, 0 to 32,767; the build starts again here when the records step fails ; 0x439769-0x43976e
SecondGeneratorSetSeed 0x4636cc(u32[settings + 0])     # pop ecx removes the argument ; 0x439770-0x439777
SetDlgItemTextA 0x465a55(u32[dialog_cell], 8, u32[0x4a1788])     # control 8 gets the text "Launching Colony Ship" ; 0x439778-0x439782
i32 area = sx8(i8[settings + 0xa]) * sx8(i8[settings + 0xb])     # width x height, signed 64-bit product in edx:eax ; 0x439787-0x43978f
i32 territory_size = sx8(i8[settings + 0x12])     # local [ebp-4] ; 0x439791-0x439795
i32 smallest_size = 12     # local [ebp-8] ; 0x439798
if smallest_size <= territory_size (signed)                      ; 0x43979f-0x4397a5
    ptr larger = address of territory_size                       ; 0x4397ac
else
    larger = address of smallest_size                            ; 0x4397a7-0x4397aa
end
i32 divisor = i32[larger]     # the larger of territory size and 12 ; 0x4397af
u16[settings + 0x8] = trunc16(area / divisor)     # territory count; eax sign-extended to edx:eax, signed division rounding toward zero, quotient kept ; 0x4397b1-0x4397b4
if sx16(i16[settings + 0x8]) < u32[0x47fb48] * 2 + 1 (signed)     # at least 2 x players + 1 ; 0x4397b8-0x4397c7
    u16[settings + 0x8] = trunc16(u16[0x47fb48] * 2 + 1)         ; 0x4397c9-0x4397d2
end
if i16[settings + 0x8] > 0x68 (signed), u16[settings + 0x8] = 0x68     # at most 104 ; 0x4397d6-0x4397dd
WorldBlockGridClear 0x438c49()                                   ; 0x4397e3
SetDlgItemInt 0x465a5b(u32[dialog_cell], 0xc, 10, 0)     # progress 10 ; 0x4397e8-0x4397f0
VideoTick 0x454266()     # advances the advisor box and movie window videos ; 0x4397f5
i32 territory = 1                                                ; 0x4397fa-0x4397ff
while territory <= sx16(i16[settings + 0x8]) (signed)     # count read again each pass; the seed step may lower it ; 0x439815-0x43981b
    if WorldBuildMessagePumpAndQuitCheck 0x438944() != 0, go to leave     # quit flag 0x4dd918 set; the progress box is left open ; 0x439801-0x439808
    WorldTerritorySeedRectanglePlace 0x438ca2(territory)         ; 0x43980e-0x43980f
    territory = territory + 1                                    ; 0x439814
end
SetDlgItemInt 0x465a5b(u32[dialog_cell], 0xc, 0x19, 0)     # progress 25 ; 0x43981d-0x439825
if WorldBuildMessagePumpAndQuitCheck 0x438944() != 0, go to leave ; 0x43982a-0x439831
VideoTick 0x454266() ; 0x439837
WorldTerritoriesGrowOverFreeBlocks 0x438ed2()                    ; 0x43983c
if WorldBuildMessagePumpAndQuitCheck 0x438944() != 0, go to leave ; 0x439841-0x439848
VideoTick 0x454266() ; 0x43984e
WorldTerrainAndOceansRoll 0x439469()                             ; 0x439853
SetDlgItemInt 0x465a5b(u32[dialog_cell], 0xc, 0x4b, 0)     # progress 75 ; 0x439858-0x439860
if WorldBuildMessagePumpAndQuitCheck 0x438944() != 0, go to leave ; 0x439865-0x43986c
VideoTick 0x454266() ; 0x43986e
WorldUnassignedBlocksToTerritoryZero 0x4395c0()                  ; 0x439873
SetDlgItemInt 0x465a5b(u32[dialog_cell], 0xc, 0x5a, 0)     # progress 90 ; 0x439878-0x439880
if WorldBuildMessagePumpAndQuitCheck 0x438944() != 0, go to leave ; 0x439885-0x43988c
VideoTick 0x454266() ; 0x43988e
if WorldTerritoryRecordsBuild 0x43c170() == 0, go to retry     # a territory has no inland spot: new world seed 1 ; 0x439893-0x43989a
SetDlgItemInt 0x465a5b(u32[dialog_cell], 0xc, 0x64, 0)     # progress 100 ; 0x4398a0-0x4398a8
VideoTick 0x454266() ; 0x4398ad
SecondGeneratorSetSeed 0x4636cc(u32[settings + 0x4])     # world seed 2; pop ecx removes the argument ; 0x4398b2-0x4398ba
WorldPictureMake 0x43f115()     # world picture ; 0x4398bb
if WorldBuildMessagePumpAndQuitCheck 0x438944() != 0 ; 0x4398c0-0x4398c7
    DestroyWindow 0x4659c5(u32[dialog_cell])                     ; 0x4398c9-0x4398cb
    go to leave                                                  ; 0x4398d0
end
SquareValuesOfAllTerritoriesSetUp 0x43c64d()                     ; 0x4398d2
WorldTerrainColorPaletteLoad 0x43965c()                          ; 0x4398d7
DestroyWindow 0x4659c5(u32[dialog_cell])                         ; 0x4398dc-0x4398de
leave: frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret ; 0x4398e3-0x4398e9
```
