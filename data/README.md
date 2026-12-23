# Data files of DEADLOCK.exe v1.31 (GOG) (rewrite\data)

Every file here is written by a script in rewrite\tools from the exe (SHA-256 starting c60867df) and, for some, from SPRITELG.DAT or the game folder. No value is typed by hand: a script reads each value at the address its reader in the code uses. Never edit a file here; change its script and run it again. `--check` runs the script, writes the file again and then compares it with the documents named below; it prints every difference as a `DIFF` line and exits with code 1 if there is any. Run the scripts from rewrite\tools with `python -I -X utf8 <script>.py [--check]`; the arguments each takes are in its first lines (`--exe`, `--spec`, `--ui`, `--names` and others).

## Common shapes

- Addresses are written as text `"0x4977ac"`: virtual addresses of the exe (image base 0x400000), never file offsets unless a key says so.
- A CSV file has comment lines starting with `#` (what each column is, the record layout, the spec references), then a header line, then one row per record of the exe table, in record order.
- Most JSON files have `file`, `source` (the exe and its SHA-256), `made_by` (the script) and `notes` (list of texts), then either `tables` (an object of tables keyed by a name) or sections keyed by a name.
- A table object (in `tables`) gives where it is and what it means, then its data:
  - `address` (or `addresses`), `element` (`int32`, `int16`, `uint8`, `text pointer`, a record), `shape` (`[n]` or `[rows, columns]`), `title`, `index` (what each index means, one text per dimension), `readers` (a list of `[instruction address, routine, how it indexes]`: every instruction the relocation table marks as holding an address inside the table), `spec` (the paragraph ids of the rules spec or the UI doc), `note`.
  - Its data under one of these keys:
    - `values`: the entries in index order; a list of numbers for one dimension, a list of rows (lists) for two.
    - `names`: the name of each index beside `values` (for example terrain or resource names); `value_names`: the name of each value when the values are codes.
    - `records` or `rows`: a list of objects, one per record, with one key per field; or rows given as lists with a `columns` (or `fields`) list naming each place.
    - `lists`: a list of objects, one per sub-list (an address, what picks it and its entries).
    - Rows keyed by name: `rows` or `lists` as an object whose keys are names (a race, a planet size, a planet color).
- `constants`: an object of named numbers read from instructions, each with the instruction that holds it.
- Every list of numbers is on one line; every record of a list of objects on one line where it fits.

## The files

### buildings.csv (buildings.py)

One row per record of the building table 0x4979a4 (40 bytes), joined with the cost table 0x497f1c (11 signed 32-bit costs); index 0 is no building. Columns: the record's fields (name and its pointer, sprite group, icon frame, family, workers, size, labor, energy upkeep, technology, hit points), the 11 costs, the five production bars (rate, code, name) and the eight units it builds (number, name). Names of bars, units and technologies come from names.tsv. `--check`: the spec's Buildings table (.24794), the building hit points (.134366) and the Appendix notes (.119505).

### units.csv (units.py)

One row per record of the unit table 0x498540 (24 bytes), joined with the unit cost table 0x498798; index 0 is no unit. `--check`: the spec's Military units table (.32662), the battle timing table (.135900), rules U1 (stack limits) and U2 (ground movers), the Appendix notes (.119788, .138632) and the units the building table lists.

### technologies.csv (technologies.py)

One row per record of the technology table 0x498be4 (40 bytes); index = technology number (0 = Nothing). Columns: name, level, cost, the four technologies it leads to, the painting frame and entry, and the game-state fields (0 in the exe). `--check`: the spec's Technologies table (.29692), the costs by level (.73745), the automatic-choice order (F24.2 .212611), the painting list (.268103), the five exe spellings (.137385) and the technology of every building and unit.

### races.csv (races.py)

One row per row of the race table 0x499184 (16 bytes: one signed 16-bit number per race 0-6 and the neutral column 7), with the all-have-best column and this script's labels (field, reader, spec reference). `--check`: the race modifiers table (.53375), the notes on the other rows (.139729, .54301), the None option's neutral values (.77462), F11.1's race rows, F24.1's row 49 and the housing row (.50870).

### palette.csv (palette.py)

One row per color of the 24 color tables of the exe (table, table address, entry, the live palette index it is copied to, address, blue, green, red, fourth byte, `#rrggbb`). The comment lines list the tables, every copy into the live table 0x4afbf0, the still screens, the movie palette range, the checked relations between tables and every instruction holding an address inside a table. `--check`: the palette statements of the rules spec (Appendix .121060, .122059) and of the UI doc (U10.1 .115710, .143006, U11 .101182).

### formula_tables.json (formula_tables.py)

`tables`: 33 small tables, each a table object as above with `values` (one or two dimensions) and, where the index or the values are codes, `names` and `value_names`. Among them: worker efficiency (11 x 11), tax, morale, growth and overpopulation by level or terrain, metal order and value, bar code to resource, the settlement placement order, road costs, the Skirineen prices, unit limits by category (with `class_names` and `category_by_class`), the settlement square roll and bonus tables, the mountain spread chances; the world picture height table (`field_names` per column, `peak_table_by_kind`) and its four peak tables (`pointer`: reached only through world_picture_heights +0x1c); the world picture ground patch tables (colors by pass; counts, sizes and percents by ground kind and pass); the settlement view tables (drawing order and its inverse, road frame, bonus icon frame) and the terrain colors. `--check`: every value the spec gives for each table (Formulas 2, 4-7, 35, R1, F7.1, F12.2, F23.4, F33.8, F33.12, F33.15, W4, the Skirineen table .79900 and others), the world picture tables against UI table .149331 and paragraph .145445, the ground patch tables against UI paragraph .146559 and table .149767, and the settlement view tables and terrain colors against UI .65542, .65791, .65996, .90541, .113424, .83271 and .212089.

### setup.json (setup.py)

`tables`: Planet Type presets (`rows` keyed by planet size), terrain color paintings (`lists` keyed by planet color), the world creation sliders (`rows`, one object per slider), victory cities, difficulty rating, skill flags and names, racial abilities names, the version limits (the two functions behind the pointer 0x479338), the setup defaults, the message switches and the tutorial setup. `--check`: every value the rules spec gives for these tables.

### battle_tables.json (battle_tables.py)

`tables`: field cell costs, move delay changes, the field shape (`rows`, 18 rows), the start cells (four lists of number pairs, for land and sea attackers and defenders), the path flood steps (`dx`, `dy`), the aircraft turn and veer tables, the ship steps, the special unit names, the replay steps and `constants` (60 named numbers of the battle code). `--check`: every value the rules spec gives.

### events.json (events.py)

`tables`: the event message table (`records`, one object per message: number, priority, category, picture), every post site of the two post routines, the random event handlers, the bonus kinds, the earthquake words, the scandal deals and severities, and `constants`. `--check`: every value the rules spec gives (and code.asm for the post sites).

### strings.json (strings.py)

`tables`: the game's text. `string_resources` (`records`, one per string resource: number, length, text, users), `help_tree` (`records`), the tutorial, diplomacy and clip transcript tables (`values`: rows of numbers, with `columns`), `string_pointers` (`singles`: one object per pointer slot; `arrays`: an object keyed by the array's name, each with its base, count, index and fields; `buffers`; `unread`), `territory_names` (`lists`, one per terrain), `pointer_tables` (an object of nine tables keyed by name), `code_literals` (`strings`, one per literal with its sites), `runtime_strings`, `name_tables` (computer leaders, stats bar parts, toolbar buttons, mercenary offers: each with its `values` rows), `dll_function_names`, `register_base_texts`, `path_buffers`, `one_character_texts` and `elsewhere` (where every string of the data section lives: in this file or in which other data file). A `*_fields` list names the places of the rows next to it. `--check`: every value the rules spec gives.

### computer_players.json (computer_players.py)

`tables`: the computer players' tables, 28 of them: personalities and ministers (`records`), minister order and weights, research lists, the opening scripts (`rows` of [address, step bytes, what the step does]; `race_script_choice` has `rows` keyed by race name, each a list of script numbers), build-up lists (`lists`), site distances, the minister wish lists, the Commerce tables, wanted unit types, task force templates, class substitutes, expand purposes, reply tables, message reactions, `not_tables` (tables of other files or no tables) and `cross_references` (every relocated address inside a table of this file and which table holds it). `--check`: every value the rules spec gives (F33 and the formulas it names).

### dialogs.json (dialogs.py)

`dialogs`: an object keyed by the dialog template number (48 templates); each holds the template header (address, size, title, place, style, class, font), `controls` in order, `openers`, `procedures` and `control_use`. Also `counts`, `custom_classes`, `opening` (every call that opens a dialog and the setup flow), `control_calls` and `message_box` (every message box call with its texts). `--check`: runs dlgmd.py (the tool the UI doc's dialog tables were made with) on every template and compares its table row by row with the same table made from the file; with the UI doc, every row of its 48 dialog tables and the message box table of U8.1; every text source naming a strings.json entry is looked up in strings.json.

### menus_keys.json (menus_keys.py)

Sections keyed by name: `menu` (menu resource 100: `popups`, each with its `items` in order), `accelerators` (key table 400: `entries`), `menu_against_keys`, `loading`, `menu_state` (every EnableMenuItem, CheckMenuItem and DrawMenuBar call by routine; each call gives its condition as a phrase in `when` or `condition` and as a machine-readable form in `when_form` or `condition_form`, and a computed item in `command_form`), `main_window`, `window_procedures`, `dialog_keys`, `key_state`, `message_pump`, `commands` (the command switch 0x444b09: `cases`, one per block, each call with its `arguments` as phrases and `argument_forms` as values, named globals with their address, or arguments of the switch), `command_codes`, `battle_keys` and `toolbars` (the 55 whole records of the world, settlement and battle toolbar lists 0x480c84, 0x4810a4 and 0x4814f4: `lists`, each with its `rows`, one object per 48-byte record keyed as `columns` describes: help entry, name, id, kind, icon frame, flags, width in units, rectangle, picture, readout text and routine). `--check`: resdump.py as a second parser of both resources; UI section U3 (menu and key tables and sentences), U2.2 (toolbar paragraphs and table .46272); the rules spec F37.1, F37.2, F37.6 (button routines, table .400844 and .402156) and F37.8; dialogs.json; every machine-readable form against the phrase beside it; every text given with an address against the exe and strings.json.

### fonts.json (fonts.py)

`bitmap_fonts` (the two bitmap fonts: start-up, glyphs cut from SPRITELG.DAT, routines, cells, selections, every text call with its font and color), `windows_text` (the Windows text calls) and `dialog_fonts`. `--check`: the font statements of the UI doc (U10.1 .104819 and the four paragraphs after it) and, in strings.json, every text with a byte from 128 up.

### sprite_groups.json (sprite_groups.py)

`sprite_file` (the layout of SPRITELG.DAT), `frame_record`, `group_table` (0x479470 with its entries), `groups` (a list of 293 objects, one per group: frames, frame list, script, flags), `animation` (the script interpreter and every script), `script_users`, `table_readers`, `record_tables` (the data tables holding frame records, with `toolbar_pictures`), `loading`, `lists_without_group_entry` and `group_014_frames`. `--check`: the rules spec (.93650, the group tables, .270416 and the paragraph before it) and the UI doc (U10.1 .87525, its table of lists, the paragraph after it and .112897).

### audio_video.json (audio_video.py)

`tables`: sound files (`values` rows with `columns`), loop flags, music files, ambience lists, the sound rules, every sound call and cell, video clips (1,464 rows), clip ranges, which clips can be reached, race movies, CD check movies, every clip pick and video call, the video cells and the video rules. `--check`: the rules spec (Assets: audio, Assets: Videos), the UI doc (U11.1, U11.3, U11.4 and others), audio.json and the files in the game folder.

### save_layout.json (save_layout.py)

The layout of a saved game: `about`, `file` (save, load, file dialog), `blocks` (a list of the 12 blocks in file order: name, writer, reader and their calls), `records` (an object keyed by record name: id block, game header, world seeds, player, race table, technologies, message log, world cells, buildings, units, territories, computer players; each with its block, memory address, record size and count and its `fields` by offset), `settings_file` (DEADLOCK.PRF), `pointer_conversions`, `after_load`, `not_saved` (what lasts in memory but is in no block: memory address, size, name, and what a load during play, a load from the start menu and a new game do to it; spec .958866), `block_constants` and `routines` (each with a SHA-256 of its bytes). `--check`: the spec Appendix "Save file layout" (.498015, the master copy; block table .498579) and the UI doc; with `--saves` and `--prf`, real save and settings files read by the layout.

### data_section.json (data_section.py)

The initial bytes of the exe's DATA section, for replaying the test vectors without the exe: `data_section` (address, end, `lines` of 32 bytes in hex, SHA-256) and `code_constants` (the two numbers a formula reads out of the code). It holds no meanings: those are in the other files. `--check`: the exe, and the section's place in the spec (.117274).

### names.tsv

The project's names list: building, technology, unit, resource, race, minister and bar names by code. Tab-separated; the first line is a comment (`#`), and there is no header line: kind (`bldg`, `tech`, `unit`, `res`, `race`, `minister`, `bar`), code, name. A bar's name is followed by `:` and the buildings and bars that make it. The data scripts read it with `--names` to put names beside codes.
