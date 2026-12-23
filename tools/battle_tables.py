"""battle_tables.py - write rewrite/data/battle_tables.json from DEADLOCK.exe v1.31 (GOG).

Rewrite plan data file 7. Reads the battle tables straight from the exe, each at the
address its reader in the code uses (checked in session 73): field cell costs and the
move countdown change, the approach strip shape, the start cells, the path-flood steps,
the aircraft and ship steering tables, the special unit names, the replay animation
steps, and the battle values the code holds as instruction constants (read from the
instruction bytes after checking each byte pattern). Uses the exe reader of buildings.py.

Usage (any Python 3.8+, no packages):
  python -I battle_tables.py [--exe PATH] [--names PATH] [--out PATH]
  python -I battle_tables.py --check [--spec PATH]   also compares with the rules spec
Defaults as in buildings.py; out = ../data/battle_tables.json.
--check compares every value the spec gives and prints each difference; exit code 1 if any.
"""
import argparse, json, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True   # no __pycache__ beside the scripts
sys.path.insert(0, HERE)         # -I leaves the script folder off the path
from buildings import Exe, load_names, TOOLS, DEF_EXE  # noqa: E402

CELL_TYPES = ["Clear", "Rough", "Lightly wooded", "Densely wooded", "Rocky", "Worthless", "Water"]
HEADINGS = {1: "N", 2: "E", 3: "NE", 4: "S", 6: "SE", 8: "W", 9: "NW", 12: "SW"}
HEADING_VEC = {1: (0, -1), 3: (1, -1), 2: (1, 0), 6: (1, 1), 4: (0, 1), 12: (-1, 1), 8: (-1, 0), 9: (-1, -1)}
CLOCKWISE = [1, 3, 2, 6, 4, 12, 8, 9]          # N NE E SE S SW W NW
FACING = [1, 3, 2, 6, 4, 12, 8, 9]             # 0x451cfc: heading mask -> facing 0-7


def u(exe, addr, fmt):
    return struct.unpack(fmt, exe.read(addr, struct.calcsize(fmt)))[0]


def sbytes(exe, addr, n):
    return list(struct.unpack("<%db" % n, exe.read(addr, n)))


def ubytes(exe, addr, n):
    return list(exe.read(addr, n))


def dwords(exe, addr, n):
    return list(struct.unpack("<%di" % n, exe.read(addr, 4 * n)))


def check_bytes(exe, addr, expect, what):
    got = exe.read(addr, len(expect))
    if got != expect:
        raise ValueError("%s at 0x%x: bytes %s, expected %s" % (what, addr, got.hex(), expect.hex()))


def imm(exe, addr, prefix, size, what, signed=True, neg=False):
    """Check the opcode bytes at addr, then read the immediate after them."""
    pre = bytes.fromhex(prefix)
    check_bytes(exe, addr, pre, what)
    fmt = {1: "b", 2: "h", 4: "i"}[size]
    v = struct.unpack("<" + (fmt if signed else fmt.upper()), exe.read(addr + len(pre), size))[0]
    return -v if neg else v


# Instruction constants: name -> (address, opcode bytes before the immediate, size, routine, meaning, spec)
CONSTANTS = [
    ("base_hit_chance", 0x424022, "83c0", 1, "0x423fdc base hit chance", "50 + 15 x rank + race row 39", "F11.1 .254287"),
    ("juggernaut_hit_chance", 0x423fed, "b8", 4, "0x423fdc", "base hit chance under Juggernaut", "F11.1 .254287"),
    ("veteran_from", 0x4239df, "83f8", 1, "0x4239d9 rank", "experience below this is rank 0 (green)", ".57878"),
    ("elite_above", 0x4239e8, "3d", 4, "0x4239d9 rank", "experience above this is rank 2 (elite)", ".57878"),
    ("same_cell_bonus", 0x42e9a5, "83c6", 1, "0x42e982 hit roll", "distance squared 0", "F11.2 .255196"),
    ("near_distance_sq", 0x42e9aa, "833d6818 4d00".replace(" ", ""), 1, "0x42e982", "near: distance squared at most this", "F11.2 .255196"),
    ("near_min_range", 0x42e9b3, "83f8", 1, "0x42e982", "near bonus needs range above this", "F11.2 .255196"),
    ("near_bonus", 0x42e9b8, "83c6", 1, "0x42e982", "near bonus", "F11.2 .255196"),
    ("command_corps_bonus", 0x42e9f4, "83c6", 1, "0x42e982", "own side has a Command Corps (attackers +0xd)", "F11.2 .255389"),
    ("command_corps_bonus_defenders", 0x42ea04, "83c6", 1, "0x42e982", "defenders +0xc", "F11.2 .255389"),
    ("mind_blast_penalty", 0x42ea11, "83ee", 1, "0x42e982", "subtracted while Mind Blast applies", "F11.2 .255492", True),
    ("road_bonus", 0x42ea30, "83c6", 1, "0x42e982", "target cell has road bit 0x4", "F11.2 .255523"),
    ("cover_penalty", 0x42ea4e, "83ee", 1, "0x42e982", "target cell type not 0 (clear)", "F11.2 .255523", True),
    ("anti_air_unit_type", 0x42ea6d, "837b04", 1, "0x42e982", "unit type exempt from the aircraft penalty (SAM Trooper)", "F11.2 .255613"),
    ("air_penalty", 0x42ea86, "83ee", 1, "0x42e982", "target movement type 3, shooter neither SAM Trooper nor class 3", "F11.2 .255613", True),
    ("air_penalty_extra", 0x42eaa1, "83ee", 1, "0x42e982", "shooter type 1, 22, 23 or 24", "F11.2 .255613", True),
    ("sure_hit_from", 0x42eaac, "83fe", 1, "0x42e982", "chance at or above this always hits", "F11.2 .255800"),
    ("lcg_multiplier", 0x42eab8, "69056418 4d00".replace(" ", ""), 4, "0x42e982", "battle generator 0x4d1864: s = s x a + c", "Formulas 30", False),
    ("lcg_increment", 0x42eac2, "05", 4, "0x42e982", "battle generator increment", "Formulas 30"),
    ("hit_roll_modulus", 0x42ead4, "b9", 4, "0x42e982", "hit when (s >> 16) mod this < chance", "F11.2 .255800"),
    ("fire_jitter_modulus", 0x42eb56, "be", 4, "0x42eaec fire", "fire countdown = fire delay + (s >> 16) mod this", ".57057"),
    ("battle_tick_limit", 0x42f9ef, "813dc0fd 4b00".replace(" ", ""), 4, "0x42f9eb end check", "at this tick count the attackers leave", ".65365"),
    ("ticks_after_one_side_gone", 0x42fa7d, "83c0", 1, "0x42f9eb", "the battle runs this many more ticks", ".65365"),
    ("failed_moves_limit", 0x42e969, "807e22", 1, "0x42e5ab move", "a unit leaves when its failed-move count passes this", ".238982"),
    ("order_score_experience", 0x42ed9b, "83c6", 1, "0x42ed4e acting order", "experience higher than any so far", ".235037"),
    ("order_score_damage", 0x42edab, "83c6", 1, "0x42ed4e", "damage lower than any so far", ".235091"),
    ("order_score_defender", 0x42edd0, "83c6", 1, "0x42ed4e", "a defender", ".235140"),
    ("order_score_fire_delay", 0x42edde, "83c6", 1, "0x42ed4e", "fire delay longer than any so far", ".235164"),
    ("order_score_attack", 0x42edf5, "83c6", 1, "0x42ed4e", "attack higher than any so far (cannot apply)", ".235217"),
    ("target_score_adjacent", 0x42dbe3, "81c7", 4, "0x42da92 target", "adjacent", ".236866"),
    ("target_score_targets_me", 0x42dbee, "81c7", 4, "0x42da92", "is targeting this unit", ".236866"),
    ("target_score_nearest", 0x42dbfc, "83c7", 1, "0x42da92", "no farther than the nearest so far", ".236866"),
    ("target_score_killable", 0x42dc29, "83c7", 1, "0x42da92", "defense - damage <= attack", ".236866"),
    ("target_score_has_building", 0x42dc32, "83c7", 1, "0x42da92", "has picked a building", ".236866"),
    ("target_score_damaged", 0x42dc3c, "83c7", 1, "0x42da92", "is damaged", ".236866"),
    ("target_score_fusion_cannon", 0x42dc45, "83c7", 1, "0x42da92", "is a Fusion Cannon", ".236866"),
    ("target_score_experience", 0x42dc51, "83c7", 1, "0x42da92", "experience at least the highest so far", ".236866"),
    ("cost_blocked", 0x42dd68, "b8", 4, "0x42dd0c cell cost", "off the field, or a building cell (bit 0x2) for ground units", ".238600"),
    ("cost_occupied", 0x42dd95, "b8", 4, "0x42dd0c", "cell bit 0x1 (another unit), ground units and ships: replaces the terrain cost", ".238600"),
    ("cost_aircraft", 0x42ddb2, "b8", 4, "0x42dd0c", "movement type 3, every cell", ".56846"),
    ("cost_ship_water", 0x42ddbc, "b9", 4, "0x42dd0c", "movement type 2 on a water cell (type 6)", ".56846"),
    ("cost_ship_land_add", 0x42dde1, "83c1", 1, "0x42dd0c", "added to cost_ship_water off water", ".56846"),
    ("cost_road", 0x42de02, "b9", 4, "0x42dd0c", "movement type 1 on a road cell (bit 0x4)", ".56846"),
    ("fort_cover_add", 0x42b95c, "800401", 1, "0x42b876 fort cover", "per enemy fortification covering the cell (layer 0x4d12b2; attackers only, 0x478f48)", ".238600"),
    ("start_cell_cost_limit", 0x42bace, "83f8", 1, "0x42b985 start cell", "a start cell with this cost or more is skipped", "F20.1 .232483"),
    ("warhead_start_column", 0x42b9ac, "c6460c", 1, "0x42b985", "class 9 units start here", "F20.1 .233781", False),
    ("warhead_start_row", 0x42b9b0, "c6460d", 1, "0x42b985", "", "F20.1 .233781"),
    ("attacking_aircraft_column_add", 0x42bb5a, "80460c", 1, "0x42b985", "class 3 attackers, land battles only", "F20.1 .232868"),
    ("warhead_entry_column", 0x42d828, "c64619", 1, "0x42d7ae warheads", "a warhead at column 127 enters here", ".237837"),
    ("special_experience", 0x42bf4f, "66c7430a", 2, "0x42bcbc add unit", "experience of a special-name unit (warhead name)", ".239172", False),
    ("special_experience_cc", 0x42bfa5, "66c7430a", 2, "0x42bcbc", "the same for the Command Corps name", ".239172", False),
    ("special_damage", 0x42cfa6, "83fb", 1, "0x42cf85 damage", "the only damage a special unit takes", ".239172"),
    ("mind_control_damage", 0x42ed04, "6a", 1, "0x42eaec fire", "damage of a Mind Control hit", "F11.2 .256059"),
    ("mind_control_delay_sub", 0x42ecd2, "83c0", 1, "0x42eaec", "the target's fire countdown += fire delay of the unit using Mind Control + this, held at 0 or more (0x42eccc-0x42eced)", "F11.2 .256059"),
    ("juggernaut_self_damage", 0x42d6a1, "6a", 1, "0x42d619 Juggernaut", "damage to itself per shot at an adjacent building", ".235546"),
    ("experience_gain_cap", 0x45106e, "66817b28", 2, "0x451067 experience", "gain only while experience is below this", ".259385"),
    ("experience_gain_random", 0x45107b, "6a", 1, "0x451067", "random(n) 0x440678, second generator", ".259385"),
    ("experience_gain_add", 0x451082, "6683c0", 1, "0x451067", "added to the random part", ".259385"),
    ("militia_colonists", 0x42caf0, "83c0", 1, "0x42c88a after battle", "colonists removed per Militia killed (added as a negative)", ".259385", True),
]


def build(exe, names):
    T = {}
    unit = lambda t: names.get(("unit", t), "?")
    # 1. Field cell cost by cell type (high nibble of the field byte).
    check_bytes(exe, 0x42de1c, bytes.fromhex("8b0c8d") + struct.pack("<I", 0x478f0c), "cell cost read")
    T["cell_cost"] = dict(
        title="Ground move cost per field cell by cell type", address="0x478f0c",
        element="int32 x 7", index=["cell type = field byte >> 4 (0x42c2bd: square type & 0xf; a water square 0xfff gives 6)"],
        names=CELL_TYPES,
        readers=[["0x42de1c", "0x42dd0c cell cost(x, y), movement type 1 (0x4d186c = unit table byte 17)", "[cell byte >> 4]"]],
        rules=["off the field (row >= 18, column >= 27, or strip byte 0): 0x8000",
               "movement type 1 on a building cell (bit 0x2): 0x8000",
               "ground units and ships on an occupied cell (bit 0x1): 50 instead of any other cost (no fort cover)",
               "movement type 1: road cell (bit 0x4) 1, else this table, plus layer 0x4d12b2 (fort cover) when 0x478f48 = 1 (attacker moving)",
               "movement type 2: 1 on water (type 6), else 1 + 0x31 = 50; movement type 3: 1; any other type: 50"],
        spec="Formulas 11 .56846, F20.2 .238600", values=dwords(exe, 0x478f0c, 7))
    # 2. Move countdown change by the type of the cell left.
    check_bytes(exe, 0x42e90a, bytes.fromhex("8a0485") + struct.pack("<I", 0x478f28), "countdown change read")
    T["move_delay_change"] = dict(
        title="Added to the move countdown after a ground move, by the type of the cell left", address="0x478f28",
        element="int32 x 7, read as the low byte (unsigned)", index=["cell type of the cell left"], names=CELL_TYPES,
        readers=[["0x42e90a", "0x42e5ab move", "b[type x 4] added to unit +0x20; a road cell left gives -1 instead (before the table)"]],
        spec="F20.2 .238795", values=[v & 0xff for v in dwords(exe, 0x478f28, 7)])
    # 3. Approach strip shape.
    for a, op in ((0x42dd36, "81c1"), (0x42df3d, "05"), (0x42dfc4, "05"), (0x42e2b0, "81c3"),
                  (0x42e332, "81c3"), (0x42e66b, "05")):
        check_bytes(exe, a, bytes.fromhex(op) + struct.pack("<I", 0x478f4c), "strip shape base")
    rows = [ubytes(exe, 0x478f4c + 9 * y, 9) for y in range(18)]
    T["field_shape"] = dict(
        title="Which cells of the approach strip (columns 18-26) exist", address="0x478f4c",
        element="uint8, 18 rows x 9", index=["row 0-17", "column - 18"],
        readers=[["0x42dd36", "0x42dd0c cell cost", "b[9 x row + column - 18] for column 18-26; columns 0-17 always exist"],
                 ["0x42df3d", "0x42ded8 path flood", "the same"], ["0x42dfc4", "0x42ded8", "the same"],
                 ["0x42e2b0", "0x42e239 step", "the same"], ["0x42e332", "0x42e239", "the same"], ["0x42e66b", "0x42e5ab move", "the same"]],
        field="27 columns x 18 rows; the field byte array 0x4d10cc and the second layer 0x4d12b2 are 27 x 18",
        spec="F20.1 .232031", rows=rows)
    # 4. Start cells.
    check_bytes(exe, 0x42b9df, bytes.fromhex("c745fc") + struct.pack("<I", 0x47914c), "start x land attackers")
    check_bytes(exe, 0x42b9e6, bytes.fromhex("c745f8") + struct.pack("<I", 0x479182), "start y land attackers")
    check_bytes(exe, 0x42b9f4, bytes.fromhex("c745fc") + struct.pack("<I", 0x4791b8), "start x land defenders")
    check_bytes(exe, 0x42ba24, bytes.fromhex("c745fc") + struct.pack("<I", 0x479248), "start x sea attackers")
    check_bytes(exe, 0x42ba39, bytes.fromhex("c745fc") + struct.pack("<I", 0x479290), "start x sea defenders")
    for a in (0x42b9fb, 0x42ba2b, 0x42ba40):
        check_bytes(exe, a, bytes.fromhex("c745f8") + struct.pack("<I", 0x479200), "start y 0x479200")
    n_att = imm(exe, 0x42b9ed, "bf", 4, "land attacker count")
    n_def = imm(exe, 0x42ba02, "bf", 4, "land defender count")

    def cells(xa, ya, n):
        return [list(p) for p in zip(ubytes(exe, xa, n), ubytes(exe, ya, n))]
    T["start_cells"] = dict(
        title="Start cells (column, row), used in order", addresses={
            "land_attackers": "0x47914c (columns) / 0x479182 (rows)", "land_defenders": "0x4791b8 / 0x479200",
            "sea_attackers": "0x479248 / 0x479200", "sea_defenders": "0x479290 / 0x479200"},
        element="uint8 columns and rows, separate tables", readers=[[
            "0x42b9df-0x42ba40", "0x42b985 start cell",
            "battle record +0xb (land flag) and unit +0x18 == record +8 (attacker side) pick the pair; the sea tables share the land defenders' rows"]],
        placing=["place = count of that side's units already placed (0x4bfdcc attackers, 0x4bfdd0 defenders) + (unit number word & 3)",
                 "while place < length and cell cost(column, row) >= 19 (0x13, ground cost: aircraft counted as movement type 1): place += 1",
                 "if place reaches the length: place = count placed mod length, no check",
                 "class 9 (warheads): (127, 9) instead; class 3 attackers in a land battle: column + 5"],
        spec="F20.1 .232483-.233781",
        land_attackers=cells(0x47914c, 0x479182, n_att), land_defenders=cells(0x4791b8, 0x479200, n_def),
        sea_attackers=cells(0x479248, 0x479200, n_def), sea_defenders=cells(0x479290, 0x479200, n_def))
    # 5. Path flood steps.
    check_bytes(exe, 0x42df92, bytes.fromhex("8b1cbd") + struct.pack("<I", 0x478ff0), "flood dx")
    check_bytes(exe, 0x42df9c, bytes.fromhex("8b34bd") + struct.pack("<I", 0x479000), "flood dy")
    T["path_flood_steps"] = dict(
        title="Neighbour steps of the path-cost flood (4 directions)", addresses={"dx": "0x478ff0", "dy": "0x479000"},
        element="int32 x 4 each", readers=[["0x42df92", "0x42ded8 path flood", "cost of a neighbour = its cell cost + this cell's cost; kept when lower"]],
        note="The flood keeps the lowest cost found for each cell, but once it reaches the moving unit's own cell it stops lowering costs at or above that cell's cost (0x42dfdb-0x42dff2, spec .263904), and its queue is a ring of 512 entries with no overflow test (0x42de4b), so the order of the steps can change the costs (into 0x4d1498, 27 words a row).",
        spec="F20.2 .238600", dx=dwords(exe, 0x478ff0, 4), dy=dwords(exe, 0x479000, 4))
    # 6. Aircraft steering.
    check_bytes(exe, 0x42e0ef, bytes.fromhex("05") + struct.pack("<I", 0x47901d), "turn table base")
    check_bytes(exe, 0x42e141, bytes.fromhex("8a80") + struct.pack("<I", 0x479010), "veer table")
    veer = ubytes(exe, 0x479010, 13)
    turn = [ubytes(exe, 0x47901d + 13 * h, 13) for h in range(13)]
    T["aircraft_turn"] = dict(
        title="Aircraft heading after one turn step: [heading][direction of the target]", address="0x47901d",
        element="uint8, 13 x 13", index=["heading (unit +0x1d: 1 N, 2 E, 4 S, 8 W, 3 NE, 6 SE, 9 NW, 12 SW)",
                                          "target direction mask: 2 if dx > 0, 8 if dx < 0, | 1 if dy < 0, | 4 if dy > 0"],
        readers=[["0x42e0ef", "0x42e049 aircraft flight", "b[13 x heading + mask], only when |dx| + |dy| >= 2; target column > 21 or row > 18 counts as 9"]],
        heading_names={str(k): v for k, v in HEADINGS.items()}, spec="F20.2 .264187", rows=turn)
    T["aircraft_veer"] = dict(
        title="Aircraft heading after a veer (another living unit of the same type, earlier in the battle list, just left this cell with the same heading, 0x42e110-0x42e153)",
        address="0x479010", element="uint8 x 13", index=["heading"],
        readers=[["0x42e141", "0x42e049", "b[heading], movement type 3 only, after the turn step"]],
        spec="F20.2 .264187", values=veer)
    # 7. Ship step.
    check_bytes(exe, 0x42e261, bytes.fromhex("8d0445") + struct.pack("<I", 0x4790c6), "ship step dx")
    check_bytes(exe, 0x42e27a, bytes.fromhex("8d1c5d") + struct.pack("<I", 0x4790c7), "ship step dy")
    T["ship_step"] = dict(
        title="Ship moves: 3 (dx, dy) per heading - 45 degrees left, straight on, 45 degrees right", address="0x4790c6",
        element="int8, 13 headings x 3 x (dx, dy)", index=["heading", "choice 0-2"],
        readers=[["0x42e261", "0x42e239 step (movement type 2)", "b[6 x heading + 2k] dx, b[6 x heading + 2k + 1] dy; lowest path cost wins, strict <"]],
        spec="F20.2 .263904",
        rows=[[sbytes(exe, 0x4790c6 + 6 * h + 2 * k, 2) for k in range(3)] for h in range(13)])
    # 8. Special unit names (compared with lstrcmpA to the unit name at unit +0xb).
    check_bytes(exe, 0x42bf3d, b"\x68" + struct.pack("<I", 0x4792f7), "warhead name push")
    check_bytes(exe, 0x42bf93, b"\x68" + struct.pack("<I", 0x4792d8), "Command Corps name push")
    check_bytes(exe, 0x42ccbc, b"\x68" + struct.pack("<I", 0x4792e7), "respawn name push")

    def raw(a):
        b = exe.read(a, 40)
        b = b[:b.index(b"\0", 2)]
        return dict(address="0x%x" % a, bytes="%02x %02x" % (b[0], b[1]), text_after=b[2:].decode("latin-1"),
                    compared_as="the one-character string 0x%02x (lstrcmpA stops at the 00 byte)" % b[0])
    T["special_unit_names"] = dict(
        title="Unit names the battle code tests (lstrcmpA, import 0x580124, with unit +0xb)",
        readers=[["0x42bf3d", "0x42bcbc add unit", "class 9 (warhead), single player only (0x47fab0 = -1): experience 22222"],
                 ["0x42bf93", "0x42bcbc", "type 15 (Command Corps), single player only: experience 22222"],
                 ["0x42ccbc", "0x42c88a after battle", "destroyed type 1 or 5 whose +0x40 territory is its side's: moved there as type + 3"]],
        note="No pointer to these strings exists besides the three pushes, so nothing rewrites them; a typed name would have to be that single control character.",
        spec="F20.2 .239172, F20.4 .260836",
        names={"warhead": raw(0x4792f7), "command_corps": raw(0x4792d8), "respawn": raw(0x4792e7)},
        respawn_types={"1": [4, unit(1), unit(4)], "5": [8, unit(5), unit(8)]})
    # 9. Replay animation steps.
    check_bytes(exe, 0x45229b, bytes.fromhex("8b04bd") + struct.pack("<I", 0x4a74a4), "replay dx")
    check_bytes(exe, 0x4522a5, bytes.fromhex("8b3cbd") + struct.pack("<I", 0x4a74c4), "replay dy")
    check_bytes(exe, 0x452fbd, bytes.fromhex("3b05") + struct.pack("<I", 0x4a74e4), "frames per tick read")
    T["replay_steps"] = dict(
        title="Screen offset of one cell step by facing, in 1/256 pixel (sprite +6/+0xa hold x << 8, y << 8)",
        addresses={"dx": "0x4a74a4", "dy": "0x4a74c4", "frames_per_tick": "0x4a74e4"},
        element="int32 x 8 each; frames_per_tick int32",
        index=["facing 0-7 = N, NE, E, SE, S, SW, W, NW (0x451cfc maps heading masks 1, 3, 2, 6, 4, 12, 8, 9)"],
        readers=[["0x45229b", "0x4521dc battle sprite", "velocity +0x22 = dx / (ticks x frames_per_tick), +0x24 = dy / (...), idiv"],
                 ["0x451f7a", "0x451f44 traffic sprite", "the same steps over ticks x 0x4a7320"],
                 ["0x452fbd", "0x452f95 replay frame", "one simulated tick every frames_per_tick frames (never written)"]],
        spec="Formulas 21 .65958; UI U9.3",
        dx=dwords(exe, 0x4a74a4, 8), dy=dwords(exe, 0x4a74c4, 8), frames_per_tick=u(exe, 0x4a74e4, "<i"))
    # 10. Instruction constants.
    check_bytes(exe, 0x424000, bytes.fromhex("c1e0042bc2"), "15 x rank (shl 4; sub)")
    C = {}
    for row in CONSTANTS:
        name, a, pre, size, routine, meaning, spec = row[:7]
        extra = row[7] if len(row) > 7 else None
        neg = extra is True
        signed = extra is not False
        v = imm(exe, a, pre, size, name, signed=signed, neg=neg)
        C[name] = dict(value=v if name != "lcg_multiplier" else "0x%x" % v, at="0x%x" % a, routine=routine, meaning=meaning, spec=spec)
    C["rank_multiplier"] = dict(value=15, at="0x424000", routine="0x423fdc", meaning="shl eax,4; sub eax,edx", spec="F11.1 .254287")
    C["air_penalty_extra"]["types"] = [[t, unit(t)] for t in
                                       (imm(exe, 0x42ea89, "837b04", 1, "t1"), imm(exe, 0x42ea8f, "837b04", 1, "t22"),
                                        imm(exe, 0x42ea95, "837b04", 1, "t23"), imm(exe, 0x42ea9b, "837b04", 1, "t24"))]
    C["anti_air_unit_type"]["name"] = unit(C["anti_air_unit_type"]["value"])
    T["constants"] = dict(title="Battle values held as instruction constants (opcode bytes checked before each read)",
                          note="Militia and the removal of colonists: added as -100 at 0x42caf0, not below 0.",
                          values=C)
    return dict(file="battle_tables.json", source="DEADLOCK.exe v1.31 (GOG), SHA-256 c60867df...",
                made_by="rewrite/tools/battle_tables.py",
                notes=["Values as stored in the exe; addresses are virtual addresses (image base 0x400000).",
                       "readers: [address of the instruction that reads the table, routine, how it indexes].",
                       "Field cell byte (0x4d10cc, 27 x 18): high nibble cell type (0-5 square kinds, 6 water), bit 0x4 road, bit 0x2 building, bit 0x1 occupied.",
                       "Unit battle values (unit table bytes 19-23) are in units.csv, race rows 23-40 in races.csv (F11.1)."],
                tables=T)


def dumps(obj):
    s = json.dumps(obj, indent=2, ensure_ascii=False)
    return re.sub(r"\[\s+(-?\d+(?:,\s+-?\d+)*)\s+\]",
                  lambda m: "[" + re.sub(r",\s+", ", ", m.group(1)) + "]", s)


def check(data, spec_path):
    lines = open(spec_path, encoding="utf-8").read().splitlines()
    bad, n = [], [0]
    T = data["tables"]
    C = {k: v["value"] for k, v in T["constants"]["values"].items()}

    def cmp(what, got, want):
        n[0] += 1
        if got != want:
            bad.append("%s: exe %r, spec %r" % (what, got, want))

    def para(bid):
        return next(l for l in lines if l.startswith("[%s]" % bid)).replace("−", "-")

    def num(p, pat, what):
        m = re.search(pat, p)
        if not m:
            bad.append("%s: pattern %r not found" % (what, pat))
            return None
        return int(m.group(1))

    # A. Cell costs (.56846)
    p = para(".56846")
    cost = T["cell_cost"]["values"]
    for k, nm in enumerate(["clear", "rough", "lightly wooded", "densely wooded", "rocky", "worthless", "water"]):
        pat = r"%s (\d+)" % nm if nm != "rocky" else r"rocky or worthless (\d+)"
        if nm == "worthless":
            pat = r"rocky or worthless (\d+)"
        cmp("cost %s (.56846)" % nm, cost[k], num(p, pat, nm))
    cmp("cost road (.56846)", C["cost_road"], num(p, r"road (\d+)", "road"))
    cmp("ship on water (.56846)", C["cost_ship_water"], num(p, r"Ships pay (\d+) on water", "ship water"))
    cmp("ship on land (.56846)", C["cost_ship_water"] + C["cost_ship_land_add"], num(p, r"and (\d+) on land", "ship land"))
    cmp("aircraft (.56846)", C["cost_aircraft"], num(p, r"aircraft pay (\d+)", "aircraft"))
    p = para(".238600")
    cmp("occupied cell (.238600)", C["cost_occupied"], num(p, r"occupies costs (\d+) for ground units and ships", "occupied"))
    cmp("fort cover (.238600)", C["fort_cover_add"], num(p, r"pay \+(\d+) for each enemy fortification", "fort"))
    # B. Move countdown change (.238795)
    p = para(".238795")
    ch = T["move_delay_change"]["values"]
    for k, pat in ((3, r"\+(\d+) for densely wooded"), (4, r"\+(\d+) for rocky or worthless"),
                   (5, r"\+(\d+) for rocky or worthless"), (6, r"\+(\d+) for water")):
        cmp("countdown change %s (.238795)" % CELL_TYPES[k], ch[k], num(p, pat, CELL_TYPES[k]))
    cmp("countdown change clear/rough/light (.238795)", ch[:3], [0, 0, 0])
    # C. Field shape (.232031)
    p = para(".232031")
    want = [[0] * 9 for _ in range(18)]
    for r0, r1, c1 in [(int(a), int(b), int(c)) for a, b, c in
                       re.findall(r"rows? (\d+)[–-](\d+)(?: and \d+[–-]\d+)? \(columns 18[–-](\d+)\)", p)]:
        for r in range(r0, r1 + 1):
            want[r][:c1 - 17] = [1] * (c1 - 17)
    m = re.search(r"rows 6[–-]8 and (\d+)[–-](\d+) \(columns 18[–-](\d+)\)", p)
    if m:
        for r in range(int(m.group(1)), int(m.group(2)) + 1):
            want[r][:int(m.group(3)) - 17] = [1] * (int(m.group(3)) - 17)
    cmp("approach strip shape (.232031)", T["field_shape"]["rows"], want)
    # D. Start cells (.232868, .233238, .233563)
    S = T["start_cells"]
    p = para(".232868")
    exp = []
    body = p.split("0x479182):", 1)[1].split(". Attacking", 1)[0]
    for part in re.split(r";\s*", body):
        part = part.strip()
        m = re.match(r"columns? ([\d and]+?) rows ([\d, ]+)$", part)
        if m:
            cols = [int(x) for x in re.findall(r"\d+", m.group(1))]
            rows = [int(x) for x in m.group(2).split(",")]
            last = rows
            for c in cols:
                exp += [[c, r] for r in rows]
        elif re.match(r"columns? ([\d and]+?) the same rows$", part):
            for c in [int(x) for x in re.findall(r"\d+", part)]:
                exp += [[c, r] for r in last]
        else:
            exp += [[int(a), int(b)] for a, b in re.findall(r"\((\d+), (\d+)\)", part)]
    cmp("land attacker start cells (.232868)", S["land_attackers"], exp)
    cmp("attacking aircraft +5 columns (.232868)", C["attacking_aircraft_column_add"], num(p, r"start (\d+) columns further east", "aircraft"))
    p = para(".233238")
    A = [int(x) for x in re.search(r"order A = rows ([\d, ]+) and", p).group(1).split(",")]
    B = [int(x) for x in re.search(r"order B = rows ([\d, ]+):", p).group(1).split(",")]
    seq = re.findall(r"column (\d+) ([AB])", p)
    exp = [[int(c), r] for c, o in seq for r in (A if o == "A" else B)]
    cmp("land defender start cells (.233238)", S["land_defenders"], exp)
    p = para(".233563")
    att = [int(x) for x in re.search(r"attackers ([\d, ]+);", p).group(1).split(",")]
    dfn = [int(x) for x in re.search(r"defenders ([\d, ]+)\)", p).group(1).split(",")]
    orders = [o for c, o in seq]
    cmp("sea attacker start cells (.233563)", S["sea_attackers"],
        [[c, r] for c, o in zip(att, orders) for r in (A if o == "A" else B)])
    cmp("sea defender start cells (.233563)", S["sea_defenders"],
        [[c, r] for c, o in zip(dfn, orders) for r in (A if o == "A" else B)])
    p = para(".233781")
    m = re.search(r"column (\d+), row (\d+)", p)
    cmp("warhead start (.233781)", [C["warhead_start_column"], C["warhead_start_row"]], [int(m.group(1)), int(m.group(2))])
    p = para(".232483")
    cmp("start cell cost limit (.232483)", C["start_cell_cost_limit"], num(p, r"cost (\d+) or more", "limit"))
    # E. Steering (.264187, .263904)
    p = para(".264187")
    names = {v: k for k, v in HEADINGS.items()}
    veer = T["aircraft_veer"]["values"]
    pairs = re.findall(r"\b([NESW]{1,2})→([NESW]{1,2})\b", p)
    cmp("veer pairs listed (.264187)", len(pairs), 8)
    for a, b in pairs:
        cmp("veer %s (.264187)" % a, HEADINGS.get(veer[names[a]]), b)
    turn = T["aircraft_turn"]["rows"]
    for h in CLOCKWISE:
        for t in CLOCKWISE:
            i, j = CLOCKWISE.index(h), CLOCKWISE.index(t)
            d = (j - i) % 8
            want = h if d == 0 else CLOCKWISE[(i + (1 if d <= 4 else -1)) % 8]   # one eighth; behind: clockwise
            cmp("turn %s toward %s (.264187)" % (HEADINGS[h], HEADINGS[t]), turn[h][t], want)
    p = para(".263904")
    if "45° left, straight on, 45° right" not in p:
        bad.append("ship step order: not in .263904")
    for h in CLOCKWISE:
        i = CLOCKWISE.index(h)
        want = [list(HEADING_VEC[CLOCKWISE[(i + k) % 8]]) for k in (-1, 0, 1)]
        cmp("ship step %s (.263904)" % HEADINGS[h], T["ship_step"]["rows"][h], want)
    # F. Special names (.260836, .239172)
    p = para(".260836")
    r = T["special_unit_names"]["names"]["respawn"]
    m = re.search(r"starts with the bytes ([0-9a-f]{2} [0-9a-f]{2}), then \"([^\"]+)\"", p)
    cmp("respawn bytes (.260836)", r["bytes"], m.group(1) if m else None)
    cmp("respawn text (.260836)", r["text_after"], m.group(2) if m else None)
    cmp("respawn types (.260836)", [[1, 4], [5, 8]],
        [[int(a), int(b)] for a, b in re.findall(r"(\d+) → (\d+)", p)])
    p = para(".239172")
    cmp("special experience (.239172)", C["special_experience"], num(p, r"Experience (\d+)", "22222"))
    cmp("special experience CC", C["special_experience_cc"], C["special_experience"])
    cmp("special damage (.239172)", C["special_damage"], num(p, r"except exactly (\d+)", "42"))
    # G. Hit chance table (.57219-.57620) and F11
    tab = {l.split("|")[1].strip(): l.split("|")[2].strip().replace("−", "-") for l in lines
           if re.match(r"\[\.57(2[2-9]|[3-6]\d)\d\] \|", l)}
    tab = {k: re.sub(r" \(0x[^()]*\)$", "", v) for k, v in tab.items()}   # without the code addresses
    cmp("base (.57236)", C["base_hit_chance"], int(tab["Base"]))
    m = re.match(r"\+(\d+) veteran, \+(\d+) elite", tab["Experience"])
    cmp("veteran (.57247)", C["rank_multiplier"], int(m.group(1)))
    cmp("elite (.57247)", 2 * C["rank_multiplier"], int(m.group(2)))
    cmp("Juggernaut (.57284)", C["juggernaut_hit_chance"], num(tab["Juggernaut order"], r"Base (\d+)", "jugg"))
    cmp("same cell (.57316)", C["same_cell_bonus"], int(tab["Target in the same cell"]))
    k = next(x for x in tab if x.startswith("Target within 2 cells"))
    cmp("near bonus (.57347)", C["near_bonus"], int(tab[k]))
    cmp("near distance (.57347)", C["near_distance_sq"], num(k, r"≤ (\d+)", "near"))
    cmp("Command Corps (.57407)", C["command_corps_bonus"], int(tab["Command Corps on your side"]))
    cmp("Command Corps defenders", C["command_corps_bonus_defenders"], C["command_corps_bonus"])
    cmp("Mind Blast (.57441)", C["mind_blast_penalty"], int(tab["Firing a Mind Blast"]))
    cmp("road (.57468)", C["road_bonus"], int(tab["Target standing on a road"]))
    cmp("cover (.57501)", C["cover_penalty"], num(tab["Target on any terrain other than clear, unless the cell has a road"], r"(-\d+)", "cover"))
    k = next(x for x in tab if x.startswith("Any shooter other than an aircraft"))
    cmp("air (.57555)", C["air_penalty"], int(tab[k]))
    k = next(x for x in tab if x.startswith("… and the shooter"))
    cmp("air extra (.57620)", C["air_penalty_extra"], num(tab[k], r"another (-\d+)", "air extra"))
    p = para(".255613")
    cmp("anti-air type (.255613)", C["anti_air_unit_type"], num(p, r"SAM Trooper \(type (\d+)\)", "SAM"))
    cmp("air extra types (.255613)", [t[1] for t in T["constants"]["values"]["air_penalty_extra"]["types"]],
        ["Laser Squad", "Militia", "Scout", "Colonizer"])
    p = para(".255196")
    cmp("near min range (.255196)", C["near_min_range"], num(p, r"range above (\d+)", "range"))
    p = para(".255800")
    cmp("sure hit (.255800)", C["sure_hit_from"], num(p, r"at (\d+) or more it hits", "100"))
    cmp("hit modulus (.255800)", C["hit_roll_modulus"], num(p, r"mod (\d+) is below", "mod"))
    p = para(".57878")
    cmp("veteran from (.57878)", C["veteran_from"], num(p, r"Veteran from (\d+)", "vet"))
    cmp("elite above (.57878)", C["elite_above"], num(p, r"elite above (\d+)", "elite"))
    p = para(".57057")
    cmp("fire jitter (.57057)", C["fire_jitter_modulus"] - 1, num(p, r"plus 0[–-](\d+) random", "jitter"))
    p = para(".65365")
    cmp("ticks after (.65365)", C["ticks_after_one_side_gone"], num(p, r"runs (\d+) more ticks", "20"))
    cmp("tick limit (.65365)", C["battle_tick_limit"], num(p, r"reaches (\d+) ticks", "750"))
    p = para(".238982")
    cmp("failed moves (.238982)", C["failed_moves_limit"] + 1, num(p, r"fails to move (\d+) times", "101"))
    for bid, key in ((".235037", "order_score_experience"), (".235091", "order_score_damage"),
                     (".235140", "order_score_defender"), (".235164", "order_score_fire_delay")):
        cmp("%s (%s)" % (key, bid), C[key], num(para(bid), r"\+(\d+)", key))
    cmp("order_score_attack (.235217)", C["order_score_attack"], num(para(".235217"), r"A \+(\d+) for attack", "+2"))
    p = para(".236866")
    for key, pat in (("adjacent", r"\+(\d+) if adjacent"), ("targets_me", r"\+(\d+) if it is targeting"),
                     ("nearest", r"\+(\d+) if no farther"), ("killable", r"\+(\d+) if this unit's attack"),
                     ("has_building", r"\+(\d+) if it has picked"), ("damaged", r"\+(\d+) if it is damaged"),
                     ("fusion_cannon", r"\+(\d+) if it is a Fusion Cannon"), ("experience", r"\+(\d+) if its experience")):
        cmp("target_score_%s (.236866)" % key, C["target_score_" + key], num(p, pat, key))
    p = para(".237837")
    cmp("warhead entry column (.237837)", C["warhead_entry_column"], num(p, r"flies in from column (\d+)", "32"))
    p = para(".235546")
    cmp("Juggernaut self damage (.235546)", C["juggernaut_self_damage"], num(p, r"and (\d+) damage to itself", "2"))
    p = para(".256059")
    cmp("Mind Control damage (.256059)", C["mind_control_damage"], num(p, r"changes sides at once \([^)]*\) and takes (\d+) damage", "2"))
    cmp("Mind Control delay (.256059)", -C["mind_control_delay_sub"], num(p, r"fire delay minus (\d+)", "2"))
    p = para(".259385")
    cmp("experience gain add (.259385)", C["experience_gain_add"], num(p, r"The gain is (\d+) \+", "30"))
    cmp("experience gain random (.259385)", C["experience_gain_random"], num(p, r"random\((\d+)\)", "70"))
    cmp("experience cap (.259385)", C["experience_gain_cap"], num(p, r"while experience is below (\d+)", "500"))
    cmp("militia colonists (.259385)", C["militia_colonists"], num(p, r"Each Militia killed[^.]*?removes (\d+) colonists", "100"))
    # H. Replay speed (.65958)
    p = para(".65958")
    cmp("frames per tick (.65958)", T["replay_steps"]["frames_per_tick"], num(p, r"0x4a74e4 = (\d+)", "2"))

    for b in bad:
        print("DIFF " + b)
    print("checked %d values against %s: %d difference(s)" % (n[0], os.path.normpath(spec_path), len(bad)))
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--names", default=os.path.join(TOOLS, "names.tsv"))
    ap.add_argument("--spec", default=os.path.join(TOOLS, "spec.txt"))
    ap.add_argument("--out", default=os.path.join(HERE, "..", "data", "battle_tables.json"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    names = load_names(a.names)
    data = build(Exe(a.exe), names)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(data) + "\n")
    print("wrote %d tables to %s" % (len(data["tables"]), os.path.normpath(a.out)))
    if a.check and not check(data, a.spec):
        sys.exit(1)


if __name__ == "__main__":
    main()
