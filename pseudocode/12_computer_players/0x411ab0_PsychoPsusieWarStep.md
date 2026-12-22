# 0x411ab0 PsychoPsusieWarStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x411ab0 |
| Name | PsychoPsusieWarStep |
| Range | 0x411ab0-0x411b81 209 sha256:dfcf9fcb89f36c8e42c605d2f0eb7d056436d02c217615f7f6e20e09e472ffd0 |
| System | 12 |
| File | 12_computer_players/0x411ab0_PsychoPsusieWarStep.md |
| Status | written |
| Build order | 26 |
| Tracker | 464 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (Psycho Psusie's player number, 0 to 6) |
| Returns | none |
| Reads | 0x4b5330:u32 enemy masks, one per player (0x4b5330 + 4 x player) |
| Writes | 0x4b5330:u32 enemy masks, one per player (0x4b5330 + 4 x player; set to 0 when she has no Attack or Ghosts task force); 0x4b85e4:u32 Ghosts flag per player (7 x 32-bit at 4 x player; set to 0 on an Attack choice); task_force + 0x14 (i32 target continent) of a new Colonize Continent task force |
| Random | none |
| Calls | 0x41d0f1 ComputerTaskForceOfKindFind; 0x4140a9 ComputerPlayerEnemyAndTaskForceKindChoose; 0x41447d ComputerPlayerWarDeclare; 0x41cec4 ComputerTaskForceCreate |
| Called by | 0x411b81 PsychoPsusieTurn |
| Data | none |
| Tests | T3-0x411ab0-01 |

## What it does

Psycho Psusie's war step: with no Attack (3) and no Ghosts (9) task force her enemy mask is cleared without peace notices; then, when she is at war with nobody, she picks an enemy and a task-force kind (0x4140a9 with no forced Ghosts choice). Attack: declare war, clear her Ghosts flag, create an Attack task force against the enemy (weight 100); Ghosts: declare war, create a Ghosts task force against it; Colonize Continent: when she has none, create one with no enemy and set its target continent; any other result does nothing.

## How it is used

Draw order: no draws of its own; first the draws of the choice 0x4140a9 (first generator at 0x4140d5, then its loop draws at 0x4141c4 and 0x414296), then, for an Attack or Ghosts choice, the one first-generator draw of the war declaration 0x41447d (0x4144d0) when it declares war; 0x41d0f1 and 0x41cec4 draw none.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x411ab0-0x411ab8
i32 player = argument 1     # Psycho Psusie's player number, 0 to 6 ; 0x411ab9
if ComputerTaskForceOfKindFind 0x41d0f1(player, 3) == 0     # no Attack task force ; 0x411abc-0x411ac6
{
    if ComputerTaskForceOfKindFind 0x41d0f1(player, 9) == 0     # and no Ghosts task force ; 0x411ac8-0x411ad2
    {
        u32[0x4b5330 + player * 4] = 0     # enemy mask cleared; no peace notices are sent ; 0x411ad4-0x411ad6
    }
}
if u32[0x4b5330 + player * 4] != 0, return     # at war with someone: nothing more ; 0x411add-0x411ae5
i32 kind     # 32-bit result of the choice: task-force kind ; 0x411aef-0x411af2
i32 continent     # 32-bit result of the choice: continent number ; 0x411aeb-0x411aee
i32 enemy = ComputerPlayerEnemyAndTaskForceKindChoose 0x4140a9(player, 0, address of kind, address of continent)     # 0: no forced Ghosts choice ; 0x411af3-0x411afb
if enemy == -1, return     # no player found ; 0x411afd-0x411b00
if kind == 3     # Attack ; 0x411b02-0x411b08
{
    ComputerPlayerWarDeclare 0x41447d(player, enemy)     # result not looked at ; 0x411b14-0x411b16
    u32[0x4b85e4 + player * 4] = 0     # Ghosts flag of the player cleared ; 0x411b1b-0x411b1d
    ComputerTaskForceCreate 0x41cec4(player, -1, enemy, 0, kind, 100)     # no region, against the enemy, no destination, weight 100 ; 0x411b24-0x411b2f
    return                                                   ; 0x411b34
}
if kind == 4     # Colonize Continent ; 0x411b0a-0x411b0b
{
    if ComputerTaskForceOfKindFind 0x41d0f1(player, 4) != 0, return     # she has one already ; 0x411b4f-0x411b59
    ptr task_force = ComputerTaskForceCreate 0x41cec4(player, -1, -1, 0, kind, 100)     # no region, no enemy, no destination, weight 100 ; 0x411b5b-0x411b6c
    if task_force != 0                                       ; 0x411b6e-0x411b70
    {
        i32[task_force + 0x14] = continent     # target continent ; 0x411b72-0x411b75
    }
    return     # war is not declared for this kind; falls through to the end ; 0x411b78
}
if kind == 9     # Ghosts ; 0x411b0d-0x411b10
{
    ComputerPlayerWarDeclare 0x41447d(player, enemy)     # result not looked at ; 0x411b36-0x411b38
    ComputerTaskForceCreate 0x41cec4(player, -1, enemy, 0, kind, 100)     # the Ghosts flag is left as it is ; 0x411b3d-0x411b48
    return                                                   ; 0x411b4d
}
return     # any other kind (0 when no player is found): nothing ; 0x411b12
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4 ; 0x411b78-0x411b7e
```
