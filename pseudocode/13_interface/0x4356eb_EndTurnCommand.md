# 0x4356eb EndTurnCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4356eb |
| Name | EndTurnCommand |
| Range | 0x4356eb-0x43576f 132 sha256:381b9e788ade48c6453daf66a75075a967adbfd8126f8bdf28c4067355d1f679 |
| System | 13 |
| File | 13_interface/0x4356eb_EndTurnCommand.md |
| Status | written |
| Build order | 23 |
| Tracker | 1127 |
| Rules | F37.1; F37.11 (.412799) + T1 |
| Arguments | cdecl; none |
| Returns | none (eax holds what the last call left) |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle); 0x4dd920:u32 local player; 0x4ed514:u8 player records + 8 turn done (0x25e-byte records from 0x4ed50c); 0x4a15c4:ptr text "Relax, colony leader." (message box title); 0x4a15c8:ptr text "Your turn has been logged. (You probably push elevator buttons a million times too, don't you)?"; 0x481b1c frame record 4 of sprite group 014 (list 0x481adc), the message box's picture (address passed on); 0x4dd908:u32 modeless box handle (shared by the modeless boxes); 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | 0x4dd908:u32 modeless box handle (the new Waiting For Opponents box); player record + 8 turn done and the network command 48 through SendEndTurn 0x4464b1 |
| Random | none |
| Calls | 0x45a5fc MessageBoxShow; 0x4464b1 SendEndTurn; 0x4361bc ColoniesWithTurnEndedCount; 0x4333fd ColoniesInGameCount; 0x465abb |
| Called by | 0x444b09 MainWindowCommand; ptr@0x481070; ptr@0x4814c0 |
| Data | dialogs.json#dialogs; strings.json#tables.string_pointers; menus_keys.json#commands; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

End Turn (command 350, Alt+E, and the End Turn toolbar button; spec .392403, F37.11 .412799): outside the battle view it shows the "Relax, colony leader." message box first when the local colony's turn is already ended, then sends End Turn for the local player (0x4464b1, command 48, which does nothing when the turn is already ended). When fewer colonies have ended their turn (0x4361bc) than are in the game (0x4333fd) and no modeless box is open (0x4dd908 is 0), it opens the modeless Waiting For Opponents box (template 10400, WaitEndTurnDialogProcedure 0x45f184) and keeps its handle in 0x4dd908.

## How it is used

Called by the menu command switch 0x444b09 for command 350 (at 0x444fae) and through the two toolbar button tables (pointers 0x481070 and 0x4814c0: the End Turn button of the world and settlement toolbars, spec .402080). Draw order: it draws nothing itself and its callees have no draws of their own; while the message box 0x45a5fc is open, the main window's timer step GameTimerStep 0x444445 can run, with the draws its file gives in order (movie tick, music tick, received commands, then the copy check 0x42fe65 from turn 20); the network send 0x446945 does not wait here, as it is made for the local player (0x435726, 0x446989).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                         ; 0x4356eb-0x4356ee
if u32[0x47fa9c] != 2     # 0x47fa9c view: 0 world, 1 settlement, 2 battle; in the battle view nothing is done ; 0x4356ef-0x4356f6
    # player records of 0x25e bytes from 0x4ed50c: 0x12f x 2; the product is signed, lower 32 bits kept
    if u8[0x4ed514 + u32[0x4dd920] * 0x25e] != 0     # 0x4ed514 player records + 8 turn done, of the 0x4dd920 local player ; 0x4356f8-0x43570a
        MessageBoxShow 0x45a5fc(u32[0x4a15c4], u32[0x4a15c8], 4, 0, 0x481b1c)     # title "Relax, colony leader.", text "Your turn has been logged. (You probably push elevator buttons a million times too, don't you)?", buttons 4 (OK), no help, picture frame record 4 of sprite group 014; then goes on below ; 0x43570c-0x435721
    end
    SendEndTurn 0x4464b1(u32[0x4dd920])     # command 48 for the local player; does nothing when its turn is already done ; 0x435726-0x43572c
    i32 colonies_with_turn_ended = ColoniesWithTurnEndedCount 0x4361bc() ; 0x435731-0x435736
    if colonies_with_turn_ended < ColoniesInGameCount 0x4333fd() (signed)     # some colony has not yet ended its turn ; 0x435738-0x43573f
        if u32[0x4dd908] == 0     # 0x4dd908 modeless box handle: no modeless box open ; 0x435741-0x435748
            u32[0x4dd908] = CreateDialogParamA 0x465abb(u32[0x4dd8bc], 0x28a0, u32[0x4dd8c4], 0x45f184, 0)     # 0x4dd8bc program handle, template 10400, parent 0x4dd8c4 main window, procedure WaitEndTurnDialogProcedure 0x45f184, parameter 0: the modeless Waiting For Opponents box ; 0x43574a-0x435767
        end
    end
end
frame pop ebx; pop ebp; ret                                    ; 0x43576c-0x43576e
```
