"""formula_tables.py - write rewrite/data/formula_tables.json from DEADLOCK.exe v1.31 (GOG).

Rewrite plan data file 5. Reads the small formula tables straight from the exe, each at
the address its reader in the code uses (checked in session 71), and writes one JSON
object per table: address, element type, shape, what each index means, the readers in
the code, the spec reference and the values (index order as in the exe).
Uses the exe reader of buildings.py (same folder). From session 81 the readers of every
table are compared with the exe's base relocation table (fixups and dword_hits of
computer_players.py): each relocated address inside a table must belong to a listed
reader and each listed reader must hold one, or the script stops.
Session 138 added square_kind_roll (0x47f338), square_bonus (0x47f2d8) and
mountain_spread_chance (0x47f4bc).
Session 177 (Steve's decision of 2026-12-16) added the world picture height table
world_picture_heights (0x47f6e0, 6 kinds x 8 dwords, read by 0x43e296) and two of its four
64-word peak tables, world_picture_peaks_kind_4 (0x47f5e0) and world_picture_peaks_mountains
(0x47f660), which no instruction names: each is reached through its pointer at
world_picture_heights +0x1c (checked: the only relocated address into it) and read at 0x43e444.
Session 178 added the other two peak tables, world_picture_peaks_ocean_and_swamp (0x47f4e0, kinds 0
and 1) and world_picture_peaks_forest_and_plains (0x47f560, kinds 2 and 3), each reached through two
pointers; --check compares them with the run lists of UI table .149331 ("-1 x32, -2 x16, ...").
Session 180 (Steve's decisions of 2026-12-17, REVIEW_QUEUE lines 46 and 47) added the world picture ground
patch tables of 0x43e0b1 (world_picture_patch_colors 0x47f7a0, 5 dwords; world_picture_patch_counts
0x47f7b4, world_picture_patch_sizes 0x47f82c and world_picture_patch_percents 0x47f8a4, 6 kinds x 5 passes
each), checked against UI paragraph .146559 and table .149767, and the settlement view tables
settlement_drawing_order (0x480b54), settlement_drawing_place (0x480a80, its inverse), settlement_road_frame
(0x480b14), settlement_bonus_icon_frame (0x480be4) and terrain_color (0x480c50), checked against the UI
paragraphs that give their values (.65542, .65791, .65996, .90541, .113424, .83271, .212089).

Usage (any Python 3.8+, no packages):
  python -I formula_tables.py [--exe PATH] [--names PATH] [--out PATH]
  python -I formula_tables.py --check [--spec PATH] [--ui PATH]   also compares with the rules spec
                                                                  and the UI doc
Defaults as in buildings.py; out = ../data/formula_tables.json; ui = ui.txt beside spec.txt.
--check compares every value the spec gives for each table, the world picture tables with
UI doc table .149331 and paragraph .145445, the ground patch tables with paragraph .146559 and table
.149767 and the settlement view tables with the UI paragraphs named above, and prints each difference;
exit code 1 if any.
"""
import argparse, json, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True   # no __pycache__ beside the scripts
sys.path.insert(0, HERE)         # -I leaves the script folder off the path
from buildings import Exe, load_names, TOOLS, DEF_EXE, EXE_SHA  # noqa: E402

from computer_players import fixups, dword_hits  # noqa: E402

FMT = {"int32": "i", "int16": "h", "uint8": "B"}


def read_table(exe, addr, element, shape):
    n = 1
    for d in shape:
        n *= d
    f = FMT[element]
    vals = list(struct.unpack("<%d%s" % (n, f), exe.read(addr, n * struct.calcsize(f))))
    if len(shape) == 2:
        vals = [vals[r * shape[1]:(r + 1) * shape[1]] for r in range(shape[0])]
    return vals


# Names beside codes (spec: terrain .513299, tax levels .52102 / .53032)
TERRAINS = ["ocean", "plains", "forest", "swamp", "mountains"]
SQUARE_KINDS = ["Clear", "Rough", "Lightly wooded", "Densely wooded", "Rocky", "Worthless"]
WORLD_CELL_KINDS = ["ocean", "swamp", "forest", "plains", "variant", "mountains"]
TAX_LEVELS = ["none", "minimal", "light", "moderate", "heavy", "oppressive"]
UNIT_CLASSES = ["none", "infantry", "artillery", "aircraft", "Sea Transport", "warship", "Command Corps",
                "Scout", "Colonizer", "warhead", "fortification"]
LAND_CATEGORIES = ["infantry, Command Corps, Scout, fortification (and classes 0, 4, 5)",
                   "artillery, Colonizer", "aircraft", "warhead"]
OCEAN_CATEGORIES = ["Sea Transport, warship", "other non-air units", "aircraft", "warhead"]

# Each table: key, address, element, shape, index meanings, readers, spec, note.
TABLES = [
    dict(key="building_efficiency", address=0x4977ac, element="int32", shape=[11, 11],
         title="Worker efficiency % of a building bar",
         index=["row: the building's worker limit W (0x4280c8)",
                "column: its workers w"],
         readers=[
             ("0x429e78", "0x429d62 bar output (Formulas 2)", "row min(W, 10), column min(w, 10)"),
             ("0x429fe1", "0x429f55 bar output for a given worker count (F33.13)",
              "row W and column w not capped"),
             ("0x417597", "0x417493 (never runs: called only at 0x4175fa in 0x4175e0, which has no call or pointer)",
              "row W not capped, column min(W, worker count 0x42868d)"),
         ],
         spec="Formulas 2 .48406",
         note="Row 0 is 10 then 0s; a column above the row reads 0. Rows 11 on would run "
              "into the 20 bytes before the building table 0x4979a4 and then that table; "
              "only Housing types have limits above 10 (Luxury Housing 15, doubled for "
              "ChCh-t), and 0x429f55 is only asked for food bars (bar code 12: 0x418fd0, "
              "0x4148cb, 0x4164d0), whose buildings have limits of 8 at most."),
    dict(key="tax_morale", address=0x47f934, element="int32", shape=[6],
         title="Morale change per turn by tax level (T)",
         index=["tax level 0-5 (0x43f579: colony level player +0xb + territory adjustment "
                "terr +0x26, held within 0-5)"],
         names=TAX_LEVELS,
         readers=[("0x43fd9a", "0x43fd2c morale of one territory (Formulas 6)", "tax level of the territory"),
                  ("0x45e270", "0x45e209 Set Tax Rates readout 'Morale Effect' (F37.9)", "level being set"),
                  ("0x45e2e1", "0x45e209 Set Tax Rates readout (F37.9)", "level being set")],
         spec="Formulas 6 .52102"),
    dict(key="growth_by_terrain", address=0x47f94c, element="int32", shape=[5],
         title="Population growth % G by terrain",
         index=["terrain terr +0x21"], names=TERRAINS,
         readers=[("0x43f896", "0x43f847 population growth, economy call L-12 (Formulas 4)", "terrain")],
         spec="Formulas 4 .51219"),
    dict(key="overpopulation_limit", address=0x47f960, element="int32", shape=[5],
         title="Overpopulation limit (colonists) by terrain, before the race housing factor",
         index=["terrain terr +0x21"], names=TERRAINS,
         readers=[("0x43fda8", "0x43fd2c morale of one territory (Formulas 6)", "terrain"),
                  ("0x418c44", "0x418b83 Labor minister territory step (F33.13)", "terrain"),
                  ("0x418d6b", "0x418d21 Labor minister (F33.13)", "terrain; compared with 1,500")],
         spec="Formulas 6 .52181"),
    dict(key="tax_rate", address=0x47f974, element="int32", shape=[6],
         title="Tax rate % by tax level",
         index=["tax level 0-5 (0x43f579, as for tax_morale)"], names=TAX_LEVELS,
         readers=[("0x43f60c", "0x43f5dc tax of one territory (F7.1)", "tax level of the territory")],
         spec="Formulas 7 .53032, F7.1 .216044"),
    dict(key="starvation_morale", address=0x47f98c, element="int32", shape=[8],
         title="Morale change per turn by starvation counter (F)",
         index=["starvation counter terr +0x29 (0-7)"],
         readers=[("0x43fe07", "0x43fd2c morale of one territory (Formulas 6)", "counter")],
         spec="Formulas 5 .51624"),
    dict(key="metal_order", address=0x47ff78, element="int32", shape=[4],
         title="Metal resources in the order they are shipped in and paid (resource codes)",
         index=["k = 0-3"], value_names="res",
         readers=[("0x4438cb", "0x4438bd ship in metal for a metal cost (R1)", "k = 0-3"),
                  ("0x443a66", "0x443935 pay a cost, metal branch 0x443a31 (R1)", "k = 0-3")],
         spec="R1 .156939"),
    dict(key="metal_value", address=0x47ff88, element="int32", shape=[4],
         title="Metal value of one unit of metal_order[k]",
         index=["k = 0-3, as metal_order"],
         readers=[("0x4438d2", "0x4438bd ship in metal (R1)", "n = ceil(r / value)"),
                  ("0x4438dd", "0x4438bd (R1)", "divisor of the same"),
                  ("0x443917", "0x4438bd (R1)", "r -= value x min(n, stock)"),
                  ("0x443a70", "0x443935 metal branch (R1)", "value of the unit paid")],
         spec="R1 .156939",
         note="The territory's metal value 0x443896 and the value already paid 0x443684 do not "
              "read this table: they use the same values as constants (0x443896: stock +0x4a "
              "x 1 + +0x4e x 5 + +0x52 x 5 + +0x56 x 10)."),
    dict(key="bar_resource", address=0x476958, element="int32", shape=[18],
         title="Resource a production bar's output counts as (resource code, -1 none)",
         index=["bar code 0-17 (building table +0x18.., building +0x1e..)"],
         names="bar", value_names="res",
         readers=[("0x41810a", "0x418055 Commerce minister forecast (F33.12)",
                   "bar code of each bar of a Commerce-owned building (0x4979bc)"),
                  ("0x4185ac", "0x41844c Commerce minister bars on or off (F33.12)", "bar code (building +0x1e)"),
                  ("0x4185bb", "0x41844c (F33.12)", "the same"),
                  ("0x4185cb", "0x41844c (F33.12)", "the same; resource 2 (energy) always on")],
         spec="F33.12 .306077",
         note="Only the computer players' Commerce minister reads it. Steel, endurium and "
              "triidium bars count as iron; trade counts as money. Bar codes 0 and 1 are not "
              "used by any building."),
    dict(key="placement_order", address=0x478418, element="int32", shape=[36],
         title="Settlement squares in the order they are tried (rank -> square 6y + x)",
         index=["rank 0-35 (0 is tried first)"],
         readers=[("0x428f13", "0x428eba automatic placement (Formulas 35)",
                   "rank 0-35; first free square (0x428f5b) whose footprint covers no bonus "
                   "(0x428e44), else the last free one"),
                  ("0x428f25", "0x428eba (Formulas 35)", "the same"),
                  ("0x428f37", "0x428eba (Formulas 35)", "the same"),
                  ("0x428f40", "0x428eba (Formulas 35)", "the same"),
                  ("0x412fbb", "0x412f75 computer square score (F33.8)",
                   "rank 0-35; highest score wins, the first on a tie")],
         spec="Formulas 35 .91799, F33.8 .312915",
         note="Squares are numbered row by row from the top left, square = 6 x row + column "
              "(rows and columns 0-5)."),
    dict(key="settlement_road_cost", address=0x480a44, element="int32", shape=[6],
         title="Settlement road search: cost of a step into a square, by the square's kind",
         index=["square kind (square +2, low 12 bits; Formulas 1 order, counts 0x43c39e)"],
         names=SQUARE_KINDS,
         readers=[("0x448d8b", "0x448cc1 settlement road path search (W4)",
                   "kind of the square entered; +1 instead when it has road links (+0x10), "
                   "+25 when its kind is 0xFFF, never into a 0x2000 square")],
         spec="W4 .153048, square kinds .528486",
         note="Kind 5 (Worthless) is never rolled (roll table 0x47f338 gives 0-4 or 0xFFF)."),
    dict(key="world_road_cost", address=0x480a5c, element="int16", shape=[6],
         title="World-map road search: cost of a cell, by world cell byte +5",
         index=["world cell byte +5 (cells 0x4ee59e, 10 bytes, 400 a row)"],
         names=WORLD_CELL_KINDS,
         readers=[("0x448a0f", "0x4489f7 cell cost for 0x448a1b world road search (W4)",
                   "byte +5 of the cell (0x4ee5a3 + 400y + 10x)")],
         spec="W4 .153048",
         note="Display only: the world-map roads are not read by any rule. Byte +5 values per "
              "W4: 3 also marks a land territory's centre cell and 4 a rolled variant of forest "
              "or plains or a mountain cell next to the centre."),
    dict(key="skirineen_sale_price", address=0x4781bc, element="int32", shape=[11],
         title="Skirineen black market: credits paid to the colony per unit of a resource sold",
         index=["resource code 0-10"], names="res",
         readers=[("0x426643", "0x426620 command 41, resource trade (Skirineen prices)",
                   "resource of the command, when the amount is negative: cost = amount x price"),
                  ("0x4266d4", "0x4266b9 Black Market Resources row text (UI U6.3)", "resource of the row"),
                  ("0x426847", "0x4267b6 amount cut of the trade dialog (Skirineen prices)",
                   "purchase: units sold earlier in the dialog are bought back at this price"),
                  ("0x426870", "0x4267b6", "the same: cost of the units bought back"),
                  ("0x42695f", "0x4267b6", "sale: units beyond those bought earlier in the dialog"),
                  ("0x426c84", "0x426c33 Trading Materials text (UI U6.3)", "resource 0x4bf754 when selling")],
         spec="Skirineen prices .79735, table .79900",
         note="Entry 0 (money) is 0 and is never traded: the dialogs offer resources 1-10 and "
              "Senator Bob sells 1-7 and buys 1-3 (0x415af6, 0x415b23)."),
    dict(key="skirineen_purchase_price", address=0x4781e8, element="int32", shape=[11],
         title="Skirineen black market: credits the colony pays per unit of a resource bought",
         index=["resource code 0-10"], names="res",
         readers=[("0x415b76", "0x415b4d Senator Bob's purchase (F33.16)",
                   "resource 1-3: amount capped at credits / price"),
                  ("0x417b8e", "0x417800 opening script operation 8 (F33.16)",
                   "resource byte 2 of the step: amount (byte 3) x price against the credits"),
                  ("0x42664f", "0x426620 command 41, resource trade (Skirineen prices)",
                   "resource of the command, when the amount is not negative"),
                  ("0x4266cd", "0x4266b9 Black Market Resources row text (UI U6.3)", "resource of the row"),
                  ("0x426880", "0x4267b6 amount cut of the trade dialog (Skirineen prices)",
                   "purchase: units beyond those sold earlier in the dialog, as far as the credits go"),
                  ("0x4268aa", "0x4267b6", "the same: cost of those units"),
                  ("0x426950", "0x4267b6", "sale: units bought earlier in the dialog are sold back at this price"),
                  ("0x426a9e", "0x42697a Black Market Resources commands (Skirineen prices)",
                   "buy button 0x35 + r - 1: refused when the price is above the credits left"),
                  ("0x426c57", "0x426c33 Trading Materials text (UI U6.3)", "resource 0x4bf754 when buying")],
         spec="Skirineen prices .79735, table .79900, F33.16 .347449",
         note="Entry 0 (money) is 0; 0x415b4d divides by the price, but is only called for "
              "resources 1-3. The table ends at the text 0x478214."),
    dict(key="unit_limit_land", address=0x498520, element="int32", shape=[4],
         title="Units of one category a colony may have in a land territory of its own",
         index=["land category 0-3 of the unit's class (0x430dea)"], names=LAND_CATEGORIES,
         category=dict(routine=0x430dea, bytes=0x430e06, jumps=0x430e11),
         readers=[("0x42263d", "0x422521 room for a unit in a territory (F12.2)",
                   "category of the unit; room while the count is below the limit"),
                  ("0x42386f", "0x42351d unit placement checks (F23.4)",
                   "each category 0-3: the owner's units over the limit are disbanded"),
                  ("0x4239ad", "0x42351d (F23.4)",
                   "each category 0-3, for each colony's invaders, in ocean territories too"),
                  ("0x41c772", "0x41c6c3 computer stack-limit production check (F33.15)",
                   "category of the queued unit's class; count at or above the limit"),
                  ("0x41c962", "0x41c894 computer stack-limit destination (F33.15)",
                   "category of the unit; a land neighbour with a count below the limit"),
                  ("0x41cb54", "0x41c995 computer units over the stack limit (F33.15)",
                   "each category 0-3: excess = count - limit")],
         spec="F12.2 .224424, F23.4 .201624, F33.15 .322256"),
    dict(key="unit_limit_ocean", address=0x498530, element="int32", shape=[4],
         title="Units of one category a colony may have in an ocean territory of its own",
         index=["ocean category 0-3 of the unit's class (0x430b7a)"], names=OCEAN_CATEGORIES,
         category=dict(routine=0x430b7a, bytes=0x430b96, jumps=0x430ba1),
         readers=[("0x4225df", "0x422521 room for a unit in a territory (F12.2)",
                   "category of the unit; room while the count is below the limit"),
                  ("0x4236cd", "0x42351d unit placement checks (F23.4)",
                   "each category 0-3: the owner's units over the limit are disbanded"),
                  ("0x41c947", "0x41c894 computer stack-limit destination (F33.15)",
                   "category of the unit; an ocean neighbour with a count below the limit"),
                  ("0x41ca22", "0x41c995 computer units over the stack limit (F33.15)",
                   "categories 0, 2 and 3 (never 1): excess = count - limit")],
         spec="F12.2 .224424, F23.4 .201624, F33.15 .322256",
         note="The table ends at the unit table 0x498540. Category 1 (9) is not reached by "
              "moving or making units: a ground unit boarding a ship is checked only for a free cargo slot (F12.2). The "
              "end-of-turn check reaches it, when 4 or more transports that carry more than 9 ground units between them enter an unowned ocean (0x42351d)."),
    # Session 138: the settlement square roll tables and the mountain spread chances.
    dict(key="square_kind_roll", address=0x47f338, element="int16", shape=[5, 10],
         title="Settlement square kind rolled for each square, by the territory's terrain (10 slots a terrain)",
         index=["terrain terr +0x21",
                "slot 0-9: a random number below 10 (roll 'SBld', 0x43c5ed)"],
         names=TERRAINS,
         readers=[("0x43c5f9", "0x43c563 TerritorySquareKindsAndBonusesRoll (square types .50092)",
                   "row the territory's terrain, slot the draw; the value goes to square +2")],
         spec="Square types .50092, square kinds .528486",
         note="Values are square kinds in the order of settlement_road_cost's names (0 Clear to 4 Rocky) or "
              "0xFFF (4095), an unusable square: the ocean row is all 0xFFF. Kind 5 (Worthless) is never "
              "rolled. The table is followed by the roll names' texts (0x47f39c)."),
    dict(key="square_bonus", address=0x47f2d8, element="int32", shape=[5],
         title="Bonus resource of a settlement square, by its kind (resource code)",
         index=["square kind 0-4 (square +2)"], names=SQUARE_KINDS[:5], value_names="res",
         readers=[("0x43c627", "0x43c563 TerritorySquareKindsAndBonusesRoll (square bonuses .50390)",
                   "kind of the square, when a random number below 16 (roll 'SBld2', 0x43c61a) is 0; "
                   "the low byte goes to square +4")],
         spec="Square bonuses .50390",
         note="The code reads only the low byte of each dword. A square of kind 0xFFF is not rolled and "
              "gets no bonus (square +4 = 0, 0x43c633). The dwords from 0x47f2ec on are another table."),
    dict(key="mountain_spread_chance", address=0x47f4bc, element="int32", shape=[3, 3],
         title="World map: chance % that a mountain cell (byte +5 = 5) around a land territory's marker cell "
               "becomes kind 4",
         index=["column offset dx + 1 (dx -1 to 1)", "row offset dy + 1 (dy -1 to 1)"],
         readers=[("0x43ed2d", "0x43eba3 WorldCellGroundKindsSet (W4 .153048)",
                   "d[(3 dx + dy) x 4 + 0x47f4cc], the centre entry; a cell whose byte +5 is 5 becomes 4 when "
                   "the draw (0x4636fc mod 100) is below the value")],
         spec="W4 .153048",
         note="The 3 x 3 is centred on the territory's marker cell (+0x74, block list +0x80), for every territory "
              "with a terrain (0x43eca4-0x43ecc0). Index 3 x dx + dy + 4 (0x43ed27). A draw is made for every "
              "cell of the 3 x 3 that lies on the map (0x43ed1a), the centre and cells of other kinds included, "
              "before the kind test (0x43ed47); the centre itself is then set to 3 (0x43ed6f). The table is "
              "followed by the world picture peak table 0x47f4e0 of ocean and swamp (its first 32 words are -1)."),
    # Session 177 (Steve's decision of 2026-12-16): the world picture height table and two of its peak tables.
    dict(key="world_picture_heights", address=0x47f6e0, element="int32", shape=[6, 8],
         title="World picture height map: base height and bumps of a cell, by its ground kind (32 bytes a kind)",
         index=["ground kind: world cell byte +5 (cells 0x4ee59e, 10 bytes, 400 a row)",
                "field 0-7 (dword +0 to +0x1c), as field_names"],
         names=WORLD_CELL_KINDS,
         field_names=["base height (+0)", "number of bumps (+4)", "never read (+8)", "never read (+0xc)",
                      "slope minimum (+0x10)", "slope maximum (+0x14)", "flat top (+0x18)",
                      "address of the 64-entry peak table (+0x1c)"],
         peak_tables=True,
         readers=[("0x43e2d0", "0x43e296 WorldPictureHeightMapMake, base fill (UI U4.6 .145445)",
                   "+0 of the cell's kind: the height given to every pixel of its 32 x 32 block"),
                  ("0x43e3b0", "0x43e296 bumps (UI U4.6 .145445)", "+4 of the cell's kind: its number of bumps"),
                  ("0x43e3be", "0x43e296 bumps", "+0x10: slope = a draw mod 16 + this minimum"),
                  ("0x43e3cc", "0x43e296 bumps", "+0x14: the slope held to at most this maximum"),
                  ("0x43e3da", "0x43e296 bumps", "+0x1c: the peak table of the kind"),
                  ("0x43e3e6", "0x43e296 bumps", "+0x18: a pixel is raised by |peak| - the larger of its "
                   "distance and this flat top")],
         spec="UI U4.6 .145445, table .149331",
         note="Dwords +8 and +0xc are never read: the only references into the table are the six readers. "
              "Each bump of a cell (four draws of 0x4636fc each, in the order x offset, y offset, peak entry, "
              "slope) has a peak of 8 x an entry of the kind's peak table (entry = a draw mod 64). Ocean and "
              "swamp share world_picture_peaks_ocean_and_swamp (0x47f4e0), forest and plains "
              "world_picture_peaks_forest_and_plains (0x47f560); kind 4 uses "
              "world_picture_peaks_kind_4 (0x47f5e0) and mountains world_picture_peaks_mountains (0x47f660). "
              "The four peak tables (64 words each) lie right before this table, which is followed by the "
              "ground patch colors world_picture_patch_colors (0x47f7a0)."),
    dict(key="world_picture_peaks_ocean_and_swamp", address=0x47f4e0, element="int16", shape=[64],
         title="World picture height map: peak table of ground kinds 0 and 1, ocean and swamp (a bump's peak is 8 x an entry)",
         index=["entry 0-63: a draw (0x4636fc) mod 64"],
         through=dict(pointers=[0x47f6fc, 0x47f71c], load=0x43e3da),
         readers=[("0x43e444", "0x43e296 WorldPictureHeightMapMake, bumps (UI U4.6 .145445)",
                   "entry = draw mod 64 (0x43e430-0x43e440), through the pointer world_picture_heights +0x1c of "
                   "kind 0 (0x47f6fc) or kind 1 (0x47f71c), loaded at 0x43e3da; peak = entry x 8")],
         spec="UI U4.6 .145445, table .149331 (rows 0 ocean and 1 swamp)",
         note="Reached only through the pointers 0x47f6fc and 0x47f71c (no instruction holds its address). "
              "Every entry is negative, so every bump of ocean and swamp makes a pit: the pixels are lowered "
              "instead of raised. The table follows mountain_spread_chance (0x47f4bc)."),
    dict(key="world_picture_peaks_forest_and_plains", address=0x47f560, element="int16", shape=[64],
         title="World picture height map: peak table of ground kinds 2 and 3, forest and plains (a bump's peak is 8 x an entry)",
         index=["entry 0-63: a draw (0x4636fc) mod 64"],
         through=dict(pointers=[0x47f73c, 0x47f75c], load=0x43e3da),
         readers=[("0x43e444", "0x43e296 WorldPictureHeightMapMake, bumps (UI U4.6 .145445)",
                   "entry = draw mod 64 (0x43e430-0x43e440), through the pointer world_picture_heights +0x1c of "
                   "kind 2 (0x47f73c) or kind 3 (0x47f75c), loaded at 0x43e3da; peak = entry x 8")],
         spec="UI U4.6 .145445, table .149331 (rows 2 forest and 3 plains)",
         note="Reached only through the pointers 0x47f73c and 0x47f75c (no instruction holds its address)."),
    dict(key="world_picture_peaks_kind_4", address=0x47f5e0, element="int16", shape=[64],
         title="World picture height map: peak table of ground kind 4 (a bump's peak is 8 x an entry)",
         index=["entry 0-63: a draw (0x4636fc) mod 64"],
         through=dict(pointer=0x47f77c, load=0x43e3da),
         readers=[("0x43e444", "0x43e296 WorldPictureHeightMapMake, bumps (UI U4.6 .145445)",
                   "entry = draw mod 64 (0x43e430-0x43e440), through the pointer world_picture_heights +0x1c of "
                   "kind 4 (0x47f77c), loaded at 0x43e3da; peak = entry x 8")],
         spec="UI U4.6 .145445, table .149331 (row 4)",
         note="Reached only through the pointer 0x47f77c (no instruction holds its address). A negative entry "
              "makes a pit: the pixels are lowered instead of raised."),
    dict(key="world_picture_peaks_mountains", address=0x47f660, element="int16", shape=[64],
         title="World picture height map: peak table of ground kind 5, mountains (a bump's peak is 8 x an entry)",
         index=["entry 0-63: a draw (0x4636fc) mod 64"],
         through=dict(pointer=0x47f79c, load=0x43e3da),
         readers=[("0x43e444", "0x43e296 WorldPictureHeightMapMake, bumps (UI U4.6 .145445)",
                   "entry = draw mod 64 (0x43e430-0x43e440), through the pointer world_picture_heights +0x1c of "
                   "kind 5 (0x47f79c), loaded at 0x43e3da; peak = entry x 8")],
         spec="UI U4.6 .145445, table .149331 (row 5 mountains)",
         note="Reached only through the pointer 0x47f79c (no instruction holds its address). A negative entry "
              "makes a pit: the pixels are lowered instead of raised. The table ends at world_picture_heights "
              "(0x47f6e0)."),
    # Session 180 (Steve's decision of 2026-12-17, REVIEW_QUEUE line 46): the world picture ground patch tables.
    dict(key="world_picture_patch_colors", address=0x47f7a0, element="int32", shape=[5],
         title="World picture ground patches: the color (palette index) painted by each of the five passes",
         index=["pass 0-4 (0x43e0b1 runs the passes in this order)"],
         readers=[("0x43e23e", "0x43e0b1 WorldPictureGroundPatchesMake (UI U4.6 .146559)",
                   "the pass: the color given to the patch routine 0x43dfe8")],
         spec="UI U4.6 .146559, table .149767 (column headers)",
         note="The table follows world_picture_heights (0x47f6e0) and is followed by world_picture_patch_counts. "
              "Pass 0 (color 0x20) has count, size and percent 0 for every kind, so it paints nothing."),
    dict(key="world_picture_patch_counts", address=0x47f7b4, element="int32", shape=[6, 5],
         title="World picture ground patches: number of patches a cell gets, by its ground kind and the pass",
         index=["ground kind: world cell byte +5 (cells 0x4ee59e, 10 bytes, 400 a row)",
                "pass 0-4, as world_picture_patch_colors"],
         names=WORLD_CELL_KINDS,
         readers=[("0x43e140", "0x43e0b1 WorldPictureGroundPatchesMake (UI U4.6 .146559)",
                   "entry 5 x kind + pass of the cell's kind: the count, halved (at least 1) up to twice on an even "
                   "draw, the size doubled each time")],
         spec="UI U4.6 .146559, table .149767",
         note="A count of 0 becomes 1 when the first halving draw is even, so about half of the cells whose "
              "entry is 0 get one patch of size 0, which visits no pixel (UI .146559)."),
    dict(key="world_picture_patch_sizes", address=0x47f82c, element="int32", shape=[6, 5],
         title="World picture ground patches: size of a patch in pixels, by ground kind and pass",
         index=["ground kind: world cell byte +5", "pass 0-4, as world_picture_patch_colors"],
         names=WORLD_CELL_KINDS,
         readers=[("0x43e150", "0x43e0b1 WorldPictureGroundPatchesMake (UI U4.6 .146559)",
                   "entry 5 x kind + pass: s; each patch has size s / 2 + a draw below s / 2")],
         spec="UI U4.6 .146559, table .149767"),
    dict(key="world_picture_patch_percents", address=0x47f8a4, element="int32", shape=[6, 5],
         title="World picture ground patches: chance in percent that a pixel of a patch takes its color, by ground "
               "kind and pass",
         index=["ground kind: world cell byte +5", "pass 0-4, as world_picture_patch_colors"],
         names=WORLD_CELL_KINDS,
         readers=[("0x43e160", "0x43e0b1 WorldPictureGroundPatchesMake (UI U4.6 .146559)",
                   "entry 5 x kind + pass: p; each patch has percent p / 2 + a draw below p / 2")],
         spec="UI U4.6 .146559, table .149767",
         note="The table is followed by the text 'Height Map' (0x47f91c)."),
    # Session 180 (Steve's decision of 2026-12-17, REVIEW_QUEUE line 47): the settlement view tables.
    dict(key="settlement_drawing_order", address=0x480b54, element="int32", shape=[36],
         title="Settlement view: the square drawn at each place of the drawing order (square = 6 x row + column)",
         index=["place 0-35 (0 is drawn first)"],
         readers=[("0x44a727", "0x44a66f SettlementViewDraw, ground pass (UI U5.2 .65542)", "place 0-35"),
                  ("0x44a84e", "0x44a66f SettlementViewDraw, square pass (UI U5.2 .207135)", "place 0-35"),
                  ("0x44acc4", "0x44ac60 SettlementViewSpritesCreate (UI U5.4)", "place 0-35"),
                  ("0x44aef8", "0x44aed7 SettlementPictureMake",
                   "place 0-35: the square's outline 0x449e73(x, y, 11) unless its kind is 0xFFF")],
         spec="UI U5.2 .65542",
         note="Back to front by diagonal: the diagonals row + column = 0 to 10 in turn, the higher row first within "
              "a diagonal. settlement_drawing_place is its inverse."),
    dict(key="settlement_drawing_place", address=0x480a80, element="int32", shape=[36],
         title="Settlement view: the place of each square in the drawing order (inverse of settlement_drawing_order)",
         index=["square 6 x row + column (0-35)"],
         readers=[("0x44a862", "0x44a66f SettlementViewDraw, square pass (UI U5.2 .207135)",
                   "the square: sprite depth D = 100 x place"),
                  ("0x44acd9", "0x44ac60 SettlementViewSpritesCreate (UI U5.4)", "the square: 100 x place"),
                  ("0x451e8d", "0x451e85 SettlementRoadTrafficDepthSet (UI .331380)",
                   "the walker's square: depth 100 x place + 1, one more for a walker going in direction 1 or 2 (0x451e96-0x451ea2)"),
                  ("0x4520ea", "0x45208e BattleViewWarriorDrawDepth (UI .212089)",
                   "entry 35 only (0x480b0c): depth (row third / 3 + 35) x 100 + 160 for column third 18 or more"),
                  ("0x452189", "0x45208e BattleViewWarriorDrawDepth (UI .212089)",
                   "square (row third / 3) x 6 + column third / 3, held to 0-35: depth 100 x place + 60")],
         spec="UI U5.2 .65542, .212089",
         note="0x4520ea reads entry 35 by its own address 0x480b0c. The table is followed by the Show Flat "
              "Buildings flag 0x480b10."),
    dict(key="settlement_road_frame", address=0x480b14, element="int32", shape=[16],
         title="Settlement view: frame of sprite group 012 drawn for a square's road links",
         index=["road links 0-15 (square +0x10, or its seen copy +0x1c)"],
         readers=[("0x449e21", "0x449e13 SettlementViewSquareRoadDraw (UI U5.2 .65791)",
                   "the road links: the frame record 0x49231c + 16 x frame")],
         spec="UI U5.2 .65791",
         note="Frame = (links & 7) x 2 + (links >> 3). Links 0 draw nothing (0x44a66f does not call the routine)."),
    dict(key="settlement_bonus_icon_frame", address=0x480be4, element="int32", shape=[11],
         title="Settlement view: frame of sprite group 008 shown for a bonus square, by the bonus resource",
         index=["resource code 0-10 (square byte +4)"], names="res",
         readers=[("0x44a345", "0x44a33f SettlementViewSquareBonusIconDraw (UI U5.2 .65996)",
                   "the bonus byte: the frame record 0x48276c + 16 x frame")],
         spec="UI U5.2 .65996",
         note="Codes 1 to 10 give the same frames as the stockpile icons. Only codes 1, 2, 3, 4 and 6 are rolled as "
              "bonuses (square_bonus)."),
    dict(key="terrain_color", address=0x480c50, element="int32", shape=[5],
         title="Color (palette ramp) of a terrain: the No Detail settlement view and the satellite map borders",
         index=["terrain terr +0x21"], names=TERRAINS,
         readers=[("0x449c0b", "0x449bd3 SettlementPictureGroundMake, No Detail (UI .83271)",
                   "the shown territory's terrain (0x577f7c +0x21): the whole picture in this color with its low "
                   "two bits set (shade 3)"),
                  ("0x44b49c", "0x44b434 WorldMapViewSatelliteTerritoryBordersDraw (UI .113424)",
                   "the territory's terrain 1-4 (ocean takes 0x40 without the table), when the Borders setting "
                   "0x47faf8 is 1 and no color is given")],
         spec="UI .83271, .113424"),
]

# The one instruction that reads an entry of a peak table (edx = the pointer from world_picture_heights +0x1c,
# loaded at 0x43e3da into [ebp-0x3c]): mov edx,[ebp-0x3c]; movsx eax,word [edx+eax*2].
PEAK_READER, PEAK_READER_BYTES = 0x43e441, bytes.fromhex("8b55c40fbf0442")
PEAK_LOAD_BYTES = bytes.fromhex("8b92fcf64700")      # 0x43e3da mov edx,[edx+0x47f6fc]
PEAK_INDEX, PEAK_INDEX_BYTES = 0x43e430, bytes.fromhex("e8c752020025" "3f000080")  # call 0x4636fc; and eax,0x8000003f


def category_by_class(exe, c):
    """Category of each unit class 0-10, from the routine's switch: cmp eax,0xa; a byte table of
    case numbers; a jump table; each case is xor eax,eax or mov eax,imm32, then a jump out."""
    r = c["routine"]
    want = (bytes.fromhex("558bec8b45080fbe400783f80a77") + exe.read(r + 0xe, 1) + b"\x8a\x80" +
            struct.pack("<I", c["bytes"]) + b"\xff\x24\x85" + struct.pack("<I", c["jumps"]))
    got = exe.read(r, len(want))
    if got != want or c["bytes"] != r + 0x1c or c["jumps"] != c["bytes"] + 11:
        raise ValueError("category routine 0x%x: bytes %s" % (r, got.hex()))
    out = []
    for cls in range(11):
        case = exe.read(c["bytes"] + cls, 1)[0]
        t = struct.unpack("<I", exe.read(c["jumps"] + 4 * case, 4))[0]
        b = exe.read(t, 7)
        if b[:2] == b"\x33\xc0" and b[2] == 0xEB:
            out.append(0)
        elif b[0] == 0xB8 and b[5] == 0xEB:
            out.append(struct.unpack("<I", b[1:5])[0])
        else:
            raise ValueError("category routine 0x%x: case at 0x%x is %s" % (r, t, b.hex()))
    return out


def verify_readers(exe):
    """Every relocated address inside a table belongs to a listed reader (the address is the
    last operand part or is followed by an immediate, so it starts 2 to 4 bytes after the
    instruction's first byte), no other holder exists, and nothing in data points into a table.
    A table read through a pointer (through: the peak tables) instead has exactly one holder, its
    pointer in world_picture_heights +0x1c, holding its first address, and its reader is checked
    by its bytes (no instruction holds the table's address)."""
    fx = fixups(exe)
    code_va, _, _, code_size = exe.secs[0]
    for t in TABLES:
        n = 1
        for d in t["shape"]:
            n *= d
        lo, hi = t["address"], t["address"] + n * struct.calcsize(FMT[t["element"]])
        held = [x for x in dword_hits(exe, lo, hi) if x in fx]
        listed = [int(r[0], 16) for r in t["readers"]]
        if t.get("through"):
            th = t["through"]
            ptrs = th.get("pointers") or [th["pointer"]]
            if sorted(held) != sorted(ptrs) or any(struct.unpack("<I", exe.read(p, 4))[0] != lo for p in ptrs):
                raise ValueError("%s: held at %s, expected only the pointers %s to 0x%x" % (
                    t["key"], ["0x%x" % x for x in held], ["0x%x" % p for p in ptrs], lo))
            heights = TABLES_BY_KEY["world_picture_heights"]["address"]
            if any((p - heights) % 32 != 0x1C for p in ptrs) or listed != [PEAK_READER + 3] or \
                    exe.read(PEAK_READER, len(PEAK_READER_BYTES)) != PEAK_READER_BYTES or \
                    exe.read(th["load"], len(PEAK_LOAD_BYTES)) != PEAK_LOAD_BYTES or \
                    exe.read(PEAK_INDEX, len(PEAK_INDEX_BYTES)) != PEAK_INDEX_BYTES:
                raise ValueError("%s: pointer or reader bytes differ" % t["key"])
            continue
        for x in held:
            if not code_va <= x < code_va + code_size:
                raise ValueError("%s: data at 0x%x points into the table" % (t["key"], x))
            if not any(2 <= x - r <= 4 for r in listed):
                raise ValueError("%s: 0x%x holds an address of the table, no listed reader" % (t["key"], x))
        for r in listed:
            if not any(2 <= x - r <= 4 for x in held):
                raise ValueError("%s: listed reader 0x%x holds no address of the table" % (t["key"], r))


TABLES_BY_KEY = {t["key"]: t for t in TABLES}


def build(exe, names):
    out = {
        "file": "formula_tables.json",
        "source": "DEADLOCK.exe v1.31 (GOG), SHA-256 %s..." % EXE_SHA,
        "made_by": "rewrite/tools/formula_tables.py",
        "notes": ["Values are as stored in the exe, in index order; addresses are virtual "
                  "addresses (image base 0x400000).",
                  "readers: [address of the instruction that reads the table, routine, how "
                  "it indexes]. The readers of each table are all the instructions that "
                  "the exe's base relocation table marks as holding an address inside it; a table "
                  "no instruction names (the world picture peak tables) gives instead its pointer, the "
                  "only relocated address into it, and the instruction that reads it through that pointer.",
                  "The wood stock of 10 below which a computer player builds a farm for wood "
                  "at once (F33.8 .301008) is not a table of its own: 0x413814 compares with "
                  "0x498bc4, the wood cost of the Colonizer in the unit cost table (units.csv, "
                  "index 24, cost_wood = 0x498798 + 24 x 44 + 12)."],
        "tables": {},
    }
    verify_readers(exe)
    for t in TABLES:
        d = {"address": "0x%x" % t["address"], "element": t["element"], "shape": t["shape"],
             "title": t["title"], "index": t["index"],
             "readers": [list(r) for r in t["readers"]], "spec": t["spec"]}
        if t.get("note"):
            d["note"] = t["note"]
        if isinstance(t.get("names"), str):   # index names from names.tsv
            d["names"] = [(names.get((t["names"], k)) or "").split(":")[0] or None
                          for k in range(t["shape"][0])]
        elif t.get("names"):
            d["names"] = t["names"]
        d["values"] = read_table(exe, t["address"], t["element"], t["shape"])
        if t.get("category"):      # unit class -> index of this table
            d["class_names"] = UNIT_CLASSES
            d["category_by_class"] = category_by_class(exe, t["category"])
        if t.get("value_names"):   # values are codes: their names from names.tsv
            d["value_names"] = [names.get((t["value_names"], v)) for v in d["values"]]
        if t.get("field_names"):   # a record table: what each column is
            d["field_names"] = t["field_names"]
        if t.get("peak_tables"):   # the last field is an address: as hex, with the key of the table there
            keys = {x["address"]: x["key"] for x in TABLES if x.get("through")}
            d["peak_table_by_kind"] = ["0x%x" % row[7] for row in d["values"]]
            d["peak_table_key_by_kind"] = [keys.get(row[7]) for row in d["values"]]
        if t.get("through"):
            ptrs = t["through"].get("pointers") or [t["through"]["pointer"]]
            d["pointer"] = " and ".join("0x%x (world_picture_heights +0x1c of kind %d)" % (
                p, (p - TABLES_BY_KEY["world_picture_heights"]["address"]) // 32) for p in ptrs)
        out["tables"][t["key"]] = d
    return out


def dumps(obj):
    """JSON with every list of numbers, and short lists of strings, on one line."""
    s = json.dumps(obj, indent=2, ensure_ascii=False)
    s = re.sub(r"\[\s+(-?\d+(?:,\s+-?\d+)*)\s+\]",
               lambda m: "[" + re.sub(r",\s+", ", ", m.group(1)) + "]", s)

    def short(m):   # a list of strings (or null) on one line when it fits
        one = "[" + ", ".join(x.strip() for x in re.split(r",\s*\n\s*", m.group(1))) + "]"
        return one if len(one) <= 240 else m.group(0)
    return re.sub(r'\[\s+((?:"|null)[^\[\]{}]*?(?:"|null))\s+\]', short, s)


def check(data, names, spec_path, ui_path=None):
    lines = open(spec_path, encoding="utf-8").read().splitlines()
    text = "\n".join(lines)
    bad, n = [], [0]
    T = data["tables"]

    def cmp(what, got, want):
        n[0] += 1
        if got != want:
            bad.append("%s: exe %r, spec %r" % (what, got, want))

    def para(bid):
        return next(l for l in lines if l.startswith("[%s]" % bid))

    def ints(s):
        return [int(x.replace(",", "").replace("−", "-")) for x in re.findall(r"[−-]?\d[\d,]*", s)]

    # A. efficiency table (.48406)
    p = para(".48406")
    eff = T["building_efficiency"]["values"]
    cmp("efficiency: no-worker entry (10%)", eff[0][0], int(re.search(r"(\d+)% with no workers", p).group(1)))
    lim = {int(w): ints(v) for w, v in re.findall(r"limit (\d+) gives ([\d, %]+?%)", p)}
    m = re.search(r"limit 9: ([\d, %]+%)", p)
    lim9 = ints(m.group(1))
    m = re.search(r"\(1, 2, 3 of 4 workers = ([\d%, ]+);", p)
    of4 = ints(m.group(1))
    lo, hi = map(int, re.search(r"For limits (\d+)\D(\d+) and", p).groups())
    lo2, hi2 = map(int, re.search(r"and (\d+)\D(\d+) it is w", p).groups())
    for W in range(11):
        for w in range(11):
            if w == 0:
                want = 10
            elif W == 0 or w > W:
                want = 0                      # "Limit 0 has only the 10% entry", "above the limit reads 0"
            elif W in lim:
                want = lim[W][w - 1]
            elif lo <= W <= hi or lo2 <= W <= hi2:
                want = w * 100 // W
            else:
                bad.append("efficiency row %d: no rule in .48406" % W)
                continue
            cmp("efficiency [%d][%d]" % (W, w), eff[W][w], want)
    for w, v in enumerate(lim9, 1):
        cmp("efficiency [9][%d] (listed)" % w, eff[9][w], v)
    for w, v in enumerate(of4, 1):
        cmp("efficiency [4][%d] (listed)" % w, eff[4][w], v)
    cmp("efficiency shape (11 x 11)", T["building_efficiency"]["shape"],
        [int(x) for x in re.search(r"\((\d+) × (\d+) dwords", p).groups()])

    # B. morale, growth and tax block 0x47f934-0x47f9ab
    m = re.search(r"\| 0x21 \| 1 \| Terrain \| ([^|]+) \|", text)
    terr = {int(k): v for k, v in re.findall(r"(\d+) (\w+)", m.group(1))}
    for k, nm in enumerate(TERRAINS):
        cmp("terrain code %d name (.513299)" % k, nm, terr.get(k))
    p = para(".52102")
    want = {nm: ints(v)[0] for nm, v in re.findall(r"(\w+) ([+−-]?\d+)", p.split("tax:")[1])}
    for k, nm in enumerate(TAX_LEVELS):
        cmp("tax_morale %s (.52102)" % nm, T["tax_morale"]["values"][k], want.get(nm))
    p = para(".51219")
    want = {nm: int(v) for v, nm in re.findall(r"(\d+)% (plains|forest|swamp|mountains)", p)}
    for k, nm in enumerate(TERRAINS[1:], 1):
        cmp("growth_by_terrain %s (.51219)" % nm, T["growth_by_terrain"]["values"][k], want.get(nm))
    cmp("growth_by_terrain ocean (no growth at sea)", T["growth_by_terrain"]["values"][0], 0)
    p = para(".52181")
    m = re.search(r"\(([\d,]+) plains, ([\d,]+) forest, ([\d,]+) swamp or mountains", p)
    a, b, c = ints(" ".join(m.groups()))
    for k, v in zip(range(5), [0, a, b, c, c]):
        cmp("overpopulation_limit %s (.52181)" % TERRAINS[k], T["overpopulation_limit"]["values"][k], v)
    p = para(".53032")
    want = {nm: int(v) for nm, v in re.findall(r"(\w+) (\d+)%", p)}
    p2 = para(".216044")
    m = re.search(r"the rates are ([\d, and]+)% \(table 0x([0-9a-f]+)\)", p2)
    f71 = ints(m.group(1))
    cmp("tax_rate address (F7.1)", T["tax_rate"]["address"], "0x" + m.group(2))
    for k, nm in enumerate(TAX_LEVELS):
        cmp("tax_rate %s (.53032)" % nm, T["tax_rate"]["values"][k], want.get(nm))
        cmp("tax_rate level %d (F7.1)" % k, T["tax_rate"]["values"][k], f71[k])
    p = para(".51624")
    want = ints(re.search(r"by counter: ([^.(]+)", p).group(1))
    cmp("starvation_morale length (max %s + 1)" % re.search(r"max (\d+)", p).group(1),
        len(T["starvation_morale"]["values"]), int(re.search(r"max (\d+)", p).group(1)) + 1)
    for k, v in enumerate(want):
        cmp("starvation_morale [%d] (.51624)" % k, T["starvation_morale"]["values"][k], v)

    # C. metal order and values (R1 .156939)
    p = para(".156939")
    m = re.search(r"order table 0x([0-9a-f]+) = codes ([\d, ]+), values 0x([0-9a-f]+) = ([\d, ]+)\)", p)
    cmp("metal_order address (R1)", T["metal_order"]["address"], "0x" + m.group(1))
    cmp("metal_value address (R1)", T["metal_value"]["address"], "0x" + m.group(3))
    for k, (c, v) in enumerate(zip(ints(m.group(2)), ints(m.group(4)))):
        cmp("metal_order [%d] (R1)" % k, T["metal_order"]["values"][k], c)
        cmp("metal_value [%d] (R1)" % k, T["metal_value"]["values"][k], v)
    val = {nm.lower(): int(v) for nm, v in re.findall(r"(iron|steel|endurium|triidium) (\d+)", p.split("metal value:")[1])}
    for k, code in enumerate(T["metal_order"]["values"]):
        nm = names[("res", code)].lower()
        cmp("metal_value of %s (R1 list)" % nm, T["metal_value"]["values"][k], val.get(nm))
    order = re.search(r"for ([a-z, ]+) in turn", p).group(1)
    cmp("metal_order names (R1 'in turn')", [names[("res", c)].lower() for c in T["metal_order"]["values"]],
        [x.strip() for x in order.split(",")])

    # D. bar code -> resource (F33.12 .306077); bar names (names.tsv) as the spec words them
    BAR_RES = {"electronic parts": "electronics", "anti-matter pods": "anti-matter"}
    p = para(".306077")
    cmp("bar_resource address (.306077)", T["bar_resource"]["address"],
        "0x" + re.search(r"bar code to resource table 0x([0-9a-f]+)", p).group(1))
    m = re.search(r"of ([a-z, -]+?) and ([a-z-]+); 2 turns of (\w+), with ([a-z, ]+?) and (\w+) output "
                  r"counted as \w+; 1 turn of (\w+)", p)
    four = [x.strip() for x in m.group(1).split(",")] + [m.group(2)]
    iron, metals, energy = m.group(3), [x.strip() for x in m.group(4).split(",")] + [m.group(5)], m.group(6)
    res = {names[("res", k)].lower(): k for k in range(11)}
    want = {}
    for k in range(18):
        bar = (names.get(("bar", k)) or "").split(":")[0]
        if bar in metals or bar == iron:
            want[k] = res[iron]
        elif bar == "trade" and "money" in four:      # trade output is money
            want[k] = res["money"]
        elif BAR_RES.get(bar, bar) in four + [energy]:
            want[k] = res[BAR_RES.get(bar, bar)]
        else:
            want[k] = -1
    for k in range(18):
        cmp("bar_resource [%d] %s (.306077)" % (k, names.get(("bar", k))), T["bar_resource"]["values"][k], want[k])
    cmp("bar_resource: resources reached (.306077)",
        sorted(set(v for v in T["bar_resource"]["values"] if v >= 0)),
        sorted(res[x] for x in four + [iron, energy]))

    # E. placement order: the Formulas 35 grid gives the rank of each square (.91799)
    i = next(k for k, l in enumerate(lines) if l.startswith("[.91800] |"))
    order = T["placement_order"]["values"]
    rank_of = {sq: r for r, sq in enumerate(order)}
    cmp("placement_order is a permutation of 0-35", sorted(order), list(range(36)))
    for y, l in enumerate(lines[i + 1:i + 7]):
        c = [x.strip() for x in l.split("|")[1:-1]]
        cmp("placement grid row label %d" % (y + 1), c[0], "Row %d" % (y + 1))
        for x, cell in enumerate(c[1:]):
            cmp("placement_order rank of square row %d col %d (.91799)" % (y + 1, x + 1),
                rank_of.get(6 * y + x), int(cell))
    cmp("placement_order address (.120596)", T["placement_order"]["address"],
        re.search(r"\| (0x[0-9a-f]+) \| Automatic placement preference order", text).group(1))

    # F. settlement road cost (W4 .153048) and the kind order (Formulas 1 .47822, .528486)
    rows = [l.split("|")[1].strip() for l in lines[next(k for k, l in enumerate(lines)
            if l.startswith("[.47822] |")) + 1:][:6]]
    for k, nm in enumerate(SQUARE_KINDS):
        cmp("square kind %d name (Formulas 1 table row)" % k, rows[k].split(" (")[0], nm)
    m = re.search(r"Low 12 bits the square's kind, in the order of the Formulas 1 table: ([^(]+)\(", text)
    kinds = {int(a): b.strip() for a, b in re.findall(r"(\d) ([A-Za-z ]+?)(?:,|$)", m.group(1))}
    for k, nm in enumerate(SQUARE_KINDS):
        cmp("square kind %d name (.528486)" % k, kinds.get(k), nm)
    p = para(".153048")
    m = re.search(r"table 0x([0-9a-f]+): a step into a square costs (\d+) if it already has road links, "
                  r"else by its kind: ([^;]+?), and (\d+) into an unusable square", p)
    cmp("settlement_road_cost address (W4)", T["settlement_road_cost"]["address"], "0x" + m.group(1))
    cost = {nm.strip(): int(v) for nm, v in re.findall(r"([A-Za-z ]+?) (\d+)(?:,|$)", m.group(3))}
    for k, nm in enumerate(SQUARE_KINDS):
        cmp("settlement_road_cost %s (W4)" % nm, T["settlement_road_cost"]["values"][k], cost.get(nm))
    # G. world road cost (W4): "cost per cell by its byte +5: 10, 4, 3, 2, 3, 5, table 0x480a5c"
    m = re.search(r"cost per cell by its byte \+5: ([\d, ]+), table 0x([0-9a-f]+)", p)
    cmp("world_road_cost address (W4)", T["world_road_cost"]["address"], "0x" + m.group(2))
    for k, v in enumerate(ints(m.group(1))):
        cmp("world_road_cost [%d] (W4)" % k, T["world_road_cost"]["values"][k], v)
    m = re.search(r"0 ocean, 1 swamp, 2 forest \(4 [^)]*\), 3 plains \(4 [^)]*\), 5 mountains", p)
    cmp("world cell byte +5 codes 0, 1, 2, 3, 5 (W4)", bool(m), True)

    # H. Skirineen prices: table .79900 (rows by resource name) and the addresses in .79735
    p = para(".79735")
    m = re.search(r"\(sales 0x([0-9a-f]+), purchases 0x([0-9a-f]+)\)", p)
    cmp("skirineen_sale_price address (.79735)", T["skirineen_sale_price"]["address"], "0x" + m.group(1))
    cmp("skirineen_purchase_price address (.79735)", T["skirineen_purchase_price"]["address"], "0x" + m.group(2))
    i = next(k for k, l in enumerate(lines) if l.startswith("[.79901] |"))
    cmp("Skirineen table header (.79901)", [x.strip() for x in lines[i].split("|")[1:-1]],
        ["Resource", "Skirineen pay you", "You pay the Skirineen"])
    SK_RES = {"electronic parts": "electronics", "anti-matter pods": "anti-matter", "art objects": "art"}
    want = {}
    for l in lines[i + 1:]:
        if not re.match(r"\[\.\d+\] \|", l):
            break
        c = [x.strip() for x in l.split("|")[1:-1]]
        for nm in c[0].lower().split(", "):
            want[res[SK_RES.get(nm, nm)]] = (int(c[1]), int(c[2]))
    cmp("Skirineen table: resources listed (.79900)", sorted(want), list(range(1, 11)))
    for k in range(1, 11):
        cmp("skirineen_sale_price %s (.79900)" % names[("res", k)], T["skirineen_sale_price"]["values"][k], want[k][0])
        cmp("skirineen_purchase_price %s (.79900)" % names[("res", k)],
            T["skirineen_purchase_price"]["values"][k], want[k][1])
    cmp("skirineen_sale_price money (not traded)", T["skirineen_sale_price"]["values"][0], 0)
    cmp("skirineen_purchase_price money (not traded)", T["skirineen_purchase_price"]["values"][0], 0)

    # I. unit limits: F23.4 .201624 (by category, with addresses) and F12.2 .224424
    land, sea = T["unit_limit_land"], T["unit_limit_ocean"]
    p = para(".201624")
    m = re.search(r"on land by 0x([0-9a-f]+) \(infantry \(Militia included\), Command Corps, Scouts and "
                  r"fortifications (\d+), artillery and Colonizers "
                  r"(\d+), aircraft (\d+), warheads (\d+); table 0x([0-9a-f]+)\) and at sea by 0x([0-9a-f]+) "
                  r"\(ships (\d+), other non-air units (\d+), aircraft (\d+), warheads (\d+); table 0x([0-9a-f]+)\)", p)
    g = m.groups()
    cmp("unit_limit_land address (.201624)", land["address"], "0x" + g[5])
    cmp("unit_limit_ocean address (.201624)", sea["address"], "0x" + g[11])
    cmp("land category routine (.201624)", "0x%x" % TABLES_BY_KEY["unit_limit_land"]["category"]["routine"], "0x" + g[0])
    cmp("ocean category routine (.201624)", "0x%x" % TABLES_BY_KEY["unit_limit_ocean"]["category"]["routine"], "0x" + g[6])
    for k in range(4):
        cmp("unit_limit_land [%d] (.201624)" % k, land["values"][k], int(g[1 + k]))
        cmp("unit_limit_ocean [%d] (.201624)" % k, sea["values"][k], int(g[7 + k]))
    cls = {nm: k for k, nm in enumerate(UNIT_CLASSES)}
    for nm, k in [("infantry", 0), ("Command Corps", 0), ("Scout", 0), ("fortification", 0), ("artillery", 1),
                  ("Colonizer", 1), ("aircraft", 2), ("warhead", 3)]:
        cmp("land category of %s (.201624, .224424)" % nm, land["category_by_class"][cls[nm]], k)
    for nm, k in [("Sea Transport", 0), ("warship", 0), ("aircraft", 2), ("warhead", 3)] + \
                 [(nm, 1) for nm in UNIT_CLASSES if nm not in ("Sea Transport", "warship", "aircraft", "warhead")]:
        cmp("ocean category of %s (.201624)" % nm, sea["category_by_class"][cls[nm]], k)
    p = para(".224424")
    m = re.search(r"tables 0x([0-9a-f]+) and 0x([0-9a-f]+)[^()]*\([^()]*\)[^()]*\): on land (\d+) of infantry, Militia, Scouts, Command "
                  r"Corps and fortifications together, (\d+) of artillery and Colonizers, (\d+) aircraft, (\d+) "
                  r"warheads; at sea (\d+) ships \(Sea Transports and warships together\), (\d+) aircraft, (\d+) "
                  r"warheads, and (\d+) other units", p)
    g = m.groups()
    cmp("unit limit addresses (.224424)", [land["address"], sea["address"]], ["0x" + g[0], "0x" + g[1]])
    cmp("unit_limit_land (.224424)", land["values"], [int(x) for x in g[2:6]])
    cmp("unit_limit_ocean (.224424)", sea["values"], [int(g[6]), int(g[9]), int(g[7]), int(g[8])])
    p = para(".340062")
    m = re.search(r"below the limit \(sea 0x([0-9a-f]+)\[k\], land 0x([0-9a-f]+)\[k\]\)", p)
    cmp("unit limit addresses (F33.15 .340062)", [sea["address"], land["address"]], ["0x" + m.group(1), "0x" + m.group(2)])

    # J. square kind roll (.50092): kinds counted per terrain row; the ocean row unusable (0xFFF)
    SR = T["square_kind_roll"]
    p = para(".50092")
    cmp("square_kind_roll address (.50092)", SR["address"], "0x" + re.search(r"table 0x([0-9a-f]+)", p).group(1))
    cmp("square_kind_roll slots per terrain (.50092)", SR["shape"][1], int(re.search(r"from (\d+) slots per", p).group(1)))
    cmp("square_kind_roll ocean row (all 0xFFF)", SR["values"][0], [0xFFF] * 10)
    kind_of = {nm.lower(): k for k, nm in enumerate(SQUARE_KINDS)}
    for t, nm in enumerate(TERRAINS[1:], 1):
        seg = re.search(r"%s ([^.]+)\." % nm.capitalize(), p).group(1)
        want = {kind_of[k]: int(c) for c, k in re.findall(r"(\d+) ([a-z ]+?)(?:,|$)", seg)}
        got = {k: SR["values"][t].count(k) for k in sorted(set(SR["values"][t]))}
        cmp("square_kind_roll %s kind counts (.50092)" % nm, got, want)

    # K. square bonus (.50390): kind -> resource
    SB = T["square_bonus"]
    p = para(".50390")
    cmp("square_bonus address (.50390)", SB["address"], "0x" + re.search(r"table 0x([0-9a-f]+)", p).group(1))
    pairs = re.findall(r"(clear|rough|lightly wooded|densely wooded|rocky) → (\w+)", p)
    cmp("square_bonus kinds listed (.50390)", sorted(kind_of[k] for k, _ in pairs), list(range(5)))
    for k, r in pairs:
        cmp("square_bonus %s (.50390)" % k, (names.get(("res", SB["values"][kind_of[k]])) or "").lower(), r)

    # L. mountain spread chances (W4 .153048): by position around the marker cell
    MS = T["mountain_spread_chance"]
    p = para(".153048")
    m = re.search(r"position's chance \(table 0x([0-9a-f]+): ([^;]+);", p)
    cmp("mountain_spread_chance address (.153048)", MS["address"], "0x" + m.group(1))
    DXY = {"up-left": (-1, -1), "up": (0, -1), "up-right": (1, -1), "left": (-1, 0), "right": (1, 0),
           "down-left": (-1, 1), "down": (0, 1), "down-right": (1, 1)}
    pos = re.findall(r"(up-left|up-right|down-left|down-right|up|down|left|right) (\d+)", m.group(2))
    cmp("mountain_spread_chance positions listed (.153048)", sorted(w for w, _ in pos), sorted(DXY))
    for w, v in pos:
        dx, dy = DXY[w]
        cmp("mountain_spread_chance %s (.153048)" % w, MS["values"][dx + 1][dy + 1], int(v))

    # M. world picture heights and peak tables: UI doc U4.6, paragraph .145445 and table .149331
    if ui_path:
        check_world_picture(T, ui_path, cmp, bad)
        # N. world picture ground patches: UI paragraph .146559 and table .149767
        check_ground_patches(T, ui_path, cmp, bad)
        # O. settlement view tables and the terrain colors: UI U5.2 .65542, .65791, .65996, .90541, .113424,
        #    .83271, .212089
        check_settlement_view(T, names, ui_path, cmp, bad)

    for b in bad:
        print("DIFF " + b)
    print("checked %d values against %s%s: %d difference(s)" % (
        n[0], os.path.normpath(spec_path), " and " + os.path.normpath(ui_path) if ui_path else "", len(bad)))
    return not bad


UI_HEIGHT_TABLE = "mghqw6rscwp.149331"
UI_HEIGHT_HEAD = ["Kind (cell +5)", "Base height", "Bumps", "Slope min", "Slope max", "Flat top", "Peak table (entries)"]
UI_HEIGHT_FIELDS = [0, 1, 4, 5, 6]      # dword fields of world_picture_heights in UI columns 2-6


def check_world_picture(T, ui_path, cmp, bad):
    """world_picture_heights and the two peak tables against UI table .149331 (one row per kind: base height,
    bumps, slope minimum and maximum, flat top, peak table address, its 64 entries in order where listed)
    and paragraph .145445 (table address, 32 bytes a kind, the unread dwords +8 and +0xc)."""
    lines = open(ui_path, encoding="utf-8").read().split("\n")
    H = T["world_picture_heights"]
    peaks = {t["address"]: t for t in T.values() if t.get("pointer")}
    i = next((k for k, l in enumerate(lines) if l.strip() == "{table %s}" % UI_HEIGHT_TABLE), None)
    if i is None:
        bad.append("UI table %s not found in %s" % (UI_HEIGHT_TABLE, ui_path))
        return
    rows = []
    for l in lines[i + 1:]:
        if not re.match(r"\[[^\]]*\] \|", l):
            break
        rows.append([c.strip() for c in re.sub(r"^\[[^\]]*\] ", "", l).strip()[1:-1].split(" | ")])
    cmp("UI .149331 header", rows[0] if rows else None, UI_HEIGHT_HEAD)
    num = lambda s: int(s.replace("−", "-"))
    cmp("UI .149331 kinds listed", [num(r[0].split()[0]) for r in rows[1:]], list(range(len(H["values"]))))
    for r in rows[1:]:
        k = num(r[0].split()[0])
        if k >= len(H["values"]):
            continue
        rec = H["values"][k]
        nm = r[0].split(" ", 1)[1] if " " in r[0] else None
        if nm is not None:
            cmp("world_picture_heights kind %d name (UI .149331)" % k, H["names"][k], nm)
        for col, f in enumerate(UI_HEIGHT_FIELDS, 1):
            cmp("world_picture_heights kind %d %s (UI .149331)" % (k, H["field_names"][f]), rec[f], num(r[col]))
        m = re.match(r"(0x[0-9a-f]+)(?:(, in order)?: (.*))?$", r[6])
        if not m:
            bad.append("UI .149331 kind %d: peak cell %r" % (k, r[6]))
            continue
        cmp("world_picture_heights kind %d peak table address (UI .149331)" % k, H["peak_table_by_kind"][k], m.group(1))
        if m.group(3):                  # listed in full, in order, or as runs 'value ×count' in order
            P = peaks.get(m.group(1))
            cmp("UI .149331 kind %d: peak table %s is in formula_tables.json" % (k, m.group(1)), P is not None, True)
            if P:
                want = []
                for x in m.group(3).split(", "):
                    v, _, c = x.partition(" ×")
                    want += [num(v)] * (int(c) if c else 1)
                cmp("%s length (UI .149331)" % H["peak_table_key_by_kind"][k], len(P["values"]), len(want))
                for e, (g, w) in enumerate(zip(P["values"], want)):
                    cmp("%s [%d] (UI .149331)" % (H["peak_table_key_by_kind"][k], e), g, w)
    cmp("peak tables listed in full in UI .149331", sorted(
        re.match(r"0x[0-9a-f]+", r[6]).group(0) for r in rows[1:] if re.match(r"0x[0-9a-f]+(, in order)?: ", r[6])),
        sorted(peaks))
    p = next((l for l in lines if l.startswith("[mghqw6rscwp.145445]")), "")
    m = re.search(r"Table (0x[0-9a-f]+), (\d+) bytes per kind \(dwords \+8 and \+0xC, kinds 0–5: ([\d/, ]+), "
                  r"are never read", p)
    if not m:
        bad.append("UI .145445: table sentence not found")
        return
    cmp("world_picture_heights address (UI .145445)", H["address"], m.group(1))
    cmp("world_picture_heights bytes per kind (UI .145445)", H["shape"][1] * 4, int(m.group(2)))
    for k, pair in enumerate(m.group(3).split(", ")):
        cmp("world_picture_heights kind %d dwords +8/+0xc (UI .145445)" % k,
            "%d/%d" % (H["values"][k][2], H["values"][k][3]), pair)
    cmp("peak table entries (UI .145445 '64-entry table')", sorted({len(P["values"]) for P in peaks.values()}),
        [int(re.search(r"kind's (\d+)-entry table", p).group(1))])


UI_PATCH_TABLE = "mghqw6rscwp.149767"
NUMBER_WORDS = {"three": 3, "four": 4, "five": 5, "six": 6}


def ui_paragraph(lines, bid, bad):
    """The UI doc paragraph with the given block id (without the doc prefix), or '' with a difference."""
    p = next((l for l in lines if re.match(r"\[[a-z0-9]+\.%s\] " % bid.lstrip("."), l)), None)
    if p is None:
        bad.append("UI paragraph %s not found" % bid)
        return ""
    return p


def ui_table(lines, tid):
    """The rows of a UI doc table (header first), each a list of its cells."""
    i = next((k for k, l in enumerate(lines) if l.strip() == "{table %s}" % tid), None)
    if i is None:
        return None
    rows = []
    for l in lines[i + 1:]:
        if not re.match(r"\[[^\]]*\] \|", l):
            break
        rows.append([c.strip() for c in re.sub(r"^\[[^\]]*\] ", "", l).strip()[1:-1].split(" | ")])
    return rows


def check_ground_patches(T, ui_path, cmp, bad):
    """The four ground patch tables against UI paragraph .146559 (pass colors, table addresses, five entries a
    kind, the zero entries) and table .149767 (count, size and percent of every kind under each color)."""
    lines = open(ui_path, encoding="utf-8").read().split("\n")
    C, N, S, P = (T["world_picture_patch_%s" % k] for k in ("colors", "counts", "sizes", "percents"))
    p = ui_paragraph(lines, ".146559", bad)
    m = re.search(r"(\w+) passes with colou?rs ([0-9a-fx, ]+) \((0x[0-9a-f]+)\)", p)
    if not m:
        bad.append("UI .146559: pass color sentence not found")
        return
    cmp("world_picture_patch_colors passes (UI .146559)", len(C["values"]), NUMBER_WORDS.get(m.group(1).lower()))
    cmp("world_picture_patch_colors (UI .146559)", ["0x%x" % v for v in C["values"]],
        [x.strip() for x in m.group(2).split(",")])
    cmp("world_picture_patch_colors address (UI .146559)", C["address"], m.group(3))
    m = re.search(r"tables (0x[0-9a-f]+), (0x[0-9a-f]+), (0x[0-9a-f]+), (\w+) dwords per kind", p)
    if not m:
        bad.append("UI .146559: count, size and percent table sentence not found")
        return
    for t, a in zip((N, S, P), m.groups()[:3]):
        cmp("ground patch table address (UI .146559)", t["address"], a)
        cmp("ground patch table entries per kind (UI .146559)", t["shape"][1], NUMBER_WORDS.get(m.group(4).lower()))
    m = re.search(r"Colou?r (0x[0-9a-f]+) \(every kind\), kind (\d+) (\w+) \(every colou?r\)", p)
    if not m:
        bad.append("UI .146559: zero entries sentence not found")
        return
    zero_pass = ["0x%x" % v for v in C["values"]].index(m.group(1)) if m.group(1) in ["0x%x" % v for v in
                                                                                      C["values"]] else None
    cmp("ground patch color with no patches is a pass color (UI .146559)", zero_pass is not None, True)
    cmp("ground patch kind with no patches: name (UI .146559)", N["names"][int(m.group(2))], m.group(3))
    for t in (N, S, P):
        for k, row in enumerate(t["values"]):
            if zero_pass is not None:
                cmp("%s kind %d pass %d (color %s: 0, UI .146559)" % (t is N and "counts" or t is S and "sizes" or
                                                                       "percents", k, zero_pass, m.group(1)),
                    row[zero_pass], 0)
        cmp("ground patch kind %d row all 0 (UI .146559)" % int(m.group(2)), t["values"][int(m.group(2))],
            [0] * t["shape"][1])
    rows = ui_table(lines, UI_PATCH_TABLE)
    if not rows:
        bad.append("UI table %s not found" % UI_PATCH_TABLE)
        return
    head = rows[0]
    cmp("UI .149767 first header", head[0], "Kind (cell +5)")
    cols = []
    for h_ in head[1:]:
        m = re.match(r"Colou?r (0x[0-9a-f]+)$", h_)
        got = m and ["0x%x" % v for v in C["values"]].count(m.group(1)) == 1
        cmp("UI .149767 header %r names a pass color" % h_, bool(got), True)
        cols.append(["0x%x" % v for v in C["values"]].index(m.group(1)) if got else None)
    cmp("UI .149767 columns: every pass but the zero pass", sorted(c for c in cols if c is not None),
        [k for k in range(len(C["values"])) if k != zero_pass])
    num = lambda s: int(s.replace("−", "-"))
    cmp("UI .149767 kinds listed", [num(r[0].split()[0]) for r in rows[1:]], list(range(len(N["values"]))))
    for r in rows[1:]:
        k = num(r[0].split()[0])
        if k >= len(N["values"]):
            continue
        if " " in r[0]:
            cmp("ground patch kind %d name (UI .149767)" % k, N["names"][k], r[0].split(" ", 1)[1])
        for cell, c in zip(r[1:], cols):
            if c is None:
                continue
            if cell == "—":
                want = (0, 0, 0)
            else:
                m = re.match(r"(\d+) × (?:size )?(\d+), (\d+)%$", cell)
                if not m:
                    bad.append("UI .149767 kind %d: cell %r" % (k, cell))
                    continue
                want = tuple(int(x) for x in m.groups())
            cmp("ground patch kind %d pass %d count, size, percent (UI .149767)" % (k, c),
                (N["values"][k][c], S["values"][k][c], P["values"][k][c]), want)


def check_settlement_view(T, names, ui_path, cmp, bad):
    """The settlement view tables and the terrain colors against the UI doc: U5.2 .65542 (drawing order, its
    inverse), .65791 (road frames), .65996 and the sprite table row .90541 (bonus icon frames), .113424 and
    .83271 (terrain colors, No Detail shade 3) and .212089 (entry 35 of the place table read by its address)."""
    lines = open(ui_path, encoding="utf-8").read().split("\n")
    O, PL, RF, BF, TC = (T[k] for k in ("settlement_drawing_order", "settlement_drawing_place",
                                        "settlement_road_frame", "settlement_bonus_icon_frame", "terrain_color"))
    p = ui_paragraph(lines, ".65542", bad)
    m = re.search(r"table (0x[0-9a-f]+): ([\d, ]+) \(diagonals", p)
    if m:
        cmp("settlement_drawing_order address (UI .65542)", O["address"], m.group(1))
        cmp("settlement_drawing_order (UI .65542)", O["values"], [int(x) for x in m.group(2).split(",")])
    else:
        bad.append("UI .65542: drawing order list not found")
    m = re.search(r"\(table (0x[0-9a-f]+) holds each square's place in that order\)", p)
    if m:
        cmp("settlement_drawing_place address (UI .65542)", PL["address"], m.group(1))
        for place, sq in enumerate(O["values"]):
            cmp("settlement_drawing_place of square %d is its place (UI .65542)" % sq, PL["values"][sq], place)
        cmp("settlement_drawing_order is a permutation of 0-35", sorted(O["values"]), list(range(36)))
    else:
        bad.append("UI .65542: place table sentence not found")
    p = ui_paragraph(lines, ".65791", bad)
    m = re.search(r"frame \(links & (\d+)\) times (\d+) \+ \(links >> (\d+)\) from table (0x[0-9a-f]+)", p)
    if m:
        a, b, c = (int(x) for x in m.groups()[:3])
        cmp("settlement_road_frame address (UI .65791)", RF["address"], m.group(4))
        for links, v in enumerate(RF["values"]):
            cmp("settlement_road_frame links %d (UI .65791)" % links, v, (links & a) * b + (links >> c))
    else:
        bad.append("UI .65791: road frame formula not found")
    p = ui_paragraph(lines, ".65996", bad)
    m = re.search(r"Table (0x[0-9a-f]+) holds (\d+) entries, ([\d, ]+), one for each resource code (\d+) to (\d+)", p)
    if m:
        cmp("settlement_bonus_icon_frame address (UI .65996)", BF["address"], m.group(1))
        cmp("settlement_bonus_icon_frame entries (UI .65996)", len(BF["values"]), int(m.group(2)))
        cmp("settlement_bonus_icon_frame (UI .65996)", BF["values"], [int(x) for x in m.group(3).split(",")])
        cmp("settlement_bonus_icon_frame resource codes (UI .65996)", [0, len(BF["values"]) - 1],
            [int(m.group(4)), int(m.group(5))])
    else:
        bad.append("UI .65996: bonus icon table sentence not found")
    for nm, code, frame in re.findall(r"(\w+) \((\d+)\) frame (\d+)", p):
        cmp("settlement_bonus_icon_frame %s (UI .65996)" % nm, (BF["names"][int(code)] or "").lower(), nm.lower())
        cmp("settlement_bonus_icon_frame [%s] (UI .65996)" % code, BF["values"][int(code)], int(frame))
    p = ui_paragraph(lines, ".90541", bad)
    m = re.search(r"through table (0x[0-9a-f]+) \| ([^|]+) \|", p)
    if m:
        cmp("settlement_bonus_icon_frame address (UI .90541)", BF["address"], m.group(1))
        code = {(n or "").lower(): k for k, n in enumerate(BF["names"])}
        for nm, frame in re.findall(r"(\w+) (\d+)", m.group(2)):
            cmp("settlement_bonus_icon_frame %s (UI .90541)" % nm, BF["values"][code[nm]] if nm in code else None,
                int(frame))
    else:
        bad.append("UI .90541: bonus square icon row not found")
    p = ui_paragraph(lines, ".113424", bad)
    m = re.search(r"\(table (0x[0-9a-f]+): ([^)]+)\)", p)
    if m:
        cmp("terrain_color address (UI .113424)", TC["address"], m.group(1))
        pairs = re.findall(r"(\w+) (0x[0-9a-f]+)", m.group(2))
        cmp("terrain_color terrains listed (UI .113424)", sorted(n for n, _ in pairs), sorted(TC["names"]))
        for nm, v in pairs:
            if nm in TC["names"]:
                cmp("terrain_color %s (UI .113424)" % nm, "0x%x" % TC["values"][TC["names"].index(nm)], v)
    else:
        bad.append("UI .113424: terrain color table not found")
    p = ui_paragraph(lines, ".83271", bad)
    m = re.search(r"table (0x[0-9a-f]+) with its low two bits set, shade 3 \([^)]*\): ([^)]+)\)", p)
    if m:
        cmp("terrain_color address (UI .83271)", TC["address"], m.group(1))
        pairs = re.findall(r"(\w+) (\d+)", m.group(2))
        cmp("terrain_color terrains listed (UI .83271)", sorted(n for n, _ in pairs), sorted(TC["names"]))
        for nm, v in pairs:
            if nm in TC["names"]:
                cmp("terrain_color %s with shade 3 (UI .83271)" % nm, TC["values"][TC["names"].index(nm)] | 3, int(v))
    else:
        bad.append("UI .83271: No Detail colors not found")
    p = ui_paragraph(lines, ".212089", bad)
    m = re.search(r"\((\d+) is the constant (0x[0-9a-f]+)\)", p)
    if m:
        k = (int(m.group(2), 16) - int(PL["address"], 16)) // 4
        cmp("0x480b0c is settlement_drawing_place entry 35 (UI .212089)", k, 35)
        cmp("settlement_drawing_place [35] (UI .212089)", PL["values"][k] if 0 <= k < 36 else None, int(m.group(1)))
    else:
        bad.append("UI .212089: constant sentence not found")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--names", default=os.path.join(TOOLS, "names.tsv"))
    ap.add_argument("--spec", default=os.path.join(TOOLS, "spec.txt"))
    ap.add_argument("--ui", default=os.path.join(TOOLS, "ui.txt"),
                    help="UI doc as text (spec_text.py), for the world picture tables (table .149331)")
    ap.add_argument("--out", default=os.path.join(HERE, "..", "data", "formula_tables.json"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    names = load_names(a.names)
    data = build(Exe(a.exe), names)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(data) + "\n")
    print("wrote %d tables to %s" % (len(data["tables"]), os.path.normpath(a.out)))
    if a.check and not check(data, names, a.spec, a.ui):
        sys.exit(1)


if __name__ == "__main__":
    main()
