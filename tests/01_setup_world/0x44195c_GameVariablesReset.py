# Formula of 0x44195c GameVariablesReset, from rewrite\pseudocode\01_setup_world\0x44195c_GameVariablesReset.md
# Every callee runs as its own formula file: RandomShort 0x44066c (SecondGeneratorNextShort 0x4636e0), the memory
# fill 0x45f34c, 0x44bcbc, 0x42212f, 0x4289b2, 0x448525, 0x41214f (with 0x4120a4 and 0x412dc2 and its six minister
# steps), 0x42fb6c, 0x44dfdc (with 0x44dd0e) and 0x42b526 (with 0x42b445, mode 1).
# The four calls through the network library pointers (0x574934 ComInitVarPtrs, 0x574910 NetInitDLLPtrs,
# 0x574914 NetInitDispatcherFunc, 0x574940 ComGetComData) go to a DLL the harness does not load. Each case sets
# the four pointers to four game routines the reset never reaches, with the same argument count and ret, and
# those are stubbed, so both sides log the calls and their arguments:
#   ComInitVarPtrs        -> 0x4129a9 (stdcall ret 0x10, 4 arguments), answer 0
#   NetInitDLLPtrs        -> 0x413583 (stdcall ret 0x28, 10 arguments), answer 0
#   NetInitDispatcherFunc -> 0x410565 (stdcall ret 4, 1 argument), answer 0
#   ComGetComData         -> 0x4155a0 (cdecl, no arguments), answer MODEM_RECORDS (stored at 0x57ebd8)
# The five personality setup routines 0x4120a4 may call are stubbed as in 0x41214f's file (never reached here:
# the player records are cleared before 0x41214f runs).
# Each run writes about 620,000 bytes (the cleared records), so the cases are few and KEEP is small.
ADDRESS = 0x44195c
KEEP = 4
COM_INIT_VAR_POINTERS, NET_INIT_DLL_POINTERS = 0x4129a9, 0x413583
NET_INIT_DISPATCHER, COM_GET_COM_DATA = 0x410565, 0x4155a0
MODEM_RECORDS = 0x2030abc0
STUBS = {COM_INIT_VAR_POINTERS: 0, NET_INIT_DLL_POINTERS: 0, NET_INIT_DISPATCHER: 0, COM_GET_COM_DATA: MODEM_RECORDS,
         0x4115ba: 0, 0x4117b0: 0, 0x411c9d: 0, 0x411ea8: 0, 0x411ce8: 0}
FRAME = 0x0FEFF000 - 4                  # ebp of the routine: the harness's entry esp less the pushed ebp
POINTERS = {0x574934: COM_INIT_VAR_POINTERS, 0x574910: NET_INIT_DLL_POINTERS,
            0x574914: NET_INIT_DISPATCHER, 0x574940: COM_GET_COM_DATA}
WRITTEN_GLOBALS = [0x4ed504, 0x47fab0, 0x4dd920, 0x47fab8, 0x4dd928, 0x4dd92c, 0x47fab4, 0x4dd934, 0x4ed500,
                   0x4dd918, 0x47fa7c, 0x499c20, 0x47fa9c, 0x48012c, 0x480130, 0x47faa8, 0x57ebd8, 0x4816dc,
                   0x4816d8, 0x477944, 0x4bf914, 0x4bf918, 0x478eb4]


def formula(m, reset_network):
    m.set_u32(0x4ed504, m.call(0x44066c, 0x47fe05, site=0x441965))  # 0x441960-0x44196a game seed
    if reset_network != 0:                                           # 0x44196f-0x441973
        m.set_u32(0x47fab0, 0xffffffff)                              # 0x441975 connection kind: none
        m.set_u32(0x4dd920, 0)                                       # 0x44197f-0x441981 local player
        m.set_u32(0x47fab8, 0)                                       # 0x441986-0x441988 host player
        m.set_u32(0x4dd928, 0)                                       # 0x44198d-0x44198f network game flag
        m.set_u32(0x4dd92c, 0)                                       # 0x441994-0x441996 next free slot
        m.set_u32(0x47fab4, 0)                                       # 0x44199b-0x44199d session of this game
        m.set_u32(0x4dd934, 0)                                       # 0x4419a2-0x4419a4 network sync-done marker
    m.set_u32(0x4ed500, 0)                                           # 0x4419a9-0x4419ab turn number
    m.set_u32(0x4dd918, 0)                                           # 0x4419b0-0x4419b2 quit flag
    m.set_u32(0x47fa7c, 0)                                           # 0x4419b7-0x4419b9 loaded-game flag
    m.set_u32(0x499c20, 0)                                           # 0x4419be-0x4419c0 tutorial flag
    m.set_u32(0x47fa9c, 0)                                           # 0x4419c5-0x4419c7 view: world
    m.set_u32(0x48012c, 0)                                           # 0x4419cc-0x4419ce
    m.set_u32(0x480130, 0)                                           # 0x4419d3-0x4419d5
    m.set_u32(0x47faa8, 0)                                           # 0x4419da-0x4419dc
    m.call(0x45f34c, 0x4ed50c, 0, 0x1092, site=0x4419ed)             # 0x4419e1-0x4419f2 player records
    m.call(0x45f34c, 0x4ee59e, 0, 0x3e80, site=0x441a01)             # 0x4419f5-0x441a06 world cell records
    m.call(0x45f34c, 0x4f241e, 0, 0x2fa20, site=0x441a15)            # 0x441a09-0x441a1a territory records
    m.call(0x45f34c, 0x521e3e, 0, 0x43620, site=0x441a29)            # 0x441a1d-0x441a2e building records
    m.call(0x44bcbc, site=0x441a31)                                  # 0x441a31 ToolbarCountdownAndPressedButtonReset
    m.call(0x42212f, site=0x441a36)                                  # 0x441a36 UnitRecordsClearAndChainFreeList
    m.call(0x4289b2, site=0x441a3b)                                  # 0x441a3b BuildingRecordsClearAndChain
    m.call(0x448525, site=0x441a40)                                  # 0x441a40 SkirineenDealLogClear
    m.call(0x41214f, site=0x441a45)                                  # 0x441a45 ComputerPlayerGameVariablesReset
    m.call(0x42fb6c, site=0x441a4a)                                  # 0x441a4a BattleRecordsAndPoolsClear
    m.call(0x44dfdc, site=0x441a4f)                                  # 0x441a4f TechnologyTableReset
    first_number = 0x2000                                            # 0x441a54
    slot = 0                                                         # 0x441a59
    while True:
        m.set_u16(0x571da4 + slot * 2, first_number & 0xffff)        # 0x441a5b
        first_number = first_number + 0x800                          # 0x441a63
        slot = slot + 1                                              # 0x441a69
        if not slot < 8:                                             # 0x441a6a-0x441a6d
            break
    m.set_u8(0x4ed50d, 1)                                            # 0x441a6f player 0 type 1
    m.call(0x42b526, site=0x441a76)                                  # 0x441a76 SkirineenVisitScheduleForNewGame
    m.call(m.u32(0x574934), 0x4ed50c, 0x4af0c0, 0x47faac, 0x4dd92c, site=0x441a8f)   # 0x441a7b-0x441a8f ComInitVarPtrs
    m.call(m.u32(0x574910), FRAME - 4, 0x47fab4, 0x4d1c7c, 0x4dd928, 0x4dd920, m.u32(0x4dd8c4), m.u32(0x4dd8c0),
           m.u32(0x47fb44), 0x47fb60, 0x47fab8, site=0x441ac9)        # 0x441a95-0x441ac9 NetInitDLLPtrs
    m.call(m.u32(0x574914), 0x447134, site=0x441ad4)                 # 0x441acf-0x441ad4 NetInitDispatcherFunc
    m.set_u32(0x57ebd8, m.call(m.u32(0x574940), site=0x441ada))      # 0x441ada-0x441ae0 ComGetComData
    return None                                                      # 0x441ae5-0x441ae7


def case(random, reset_network, junk=0, window=None):
    g = [[address, 'u32', routine] for address, routine in POINTERS.items()]
    if window is not None:
        g += [[0x4dd8c4, 'u32', window], [0x4dd8c0, 'u32', random.getrandbits(32)], [0x47fb44, 'u32', random.getrandbits(32)]]
    if junk:
        g += [[a, 'u32', random.getrandbits(32)] for a in WRITTEN_GLOBALS]
        g += [[0x571da4 + 2 * k, 'u16', random.getrandbits(16)] for k in range(8)]
        for _ in range(junk):
            g.append([0x4ed50c + 4 * random.randrange((0x571d9e - 0x4ed50c) // 4), 'u32', random.getrandbits(32)])
    return {'arguments': {'reset_network': reset_network}, 'globals': g,
            'first_seed': random.getrandbits(32), 'second_seed': random.getrandbits(64)}


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    yield noted(case(random, 1), 'reset_network 1 (main routine, Load Game), the exe image')
    yield noted(case(random, 0, 40, 0x1234), 'reset_network 0 (network rejoin): the network state is kept; junk everywhere')
    yield noted(case(random, 1, 40, 0x5678), 'reset_network 1, junk in every place it writes and in the records')
    yield noted(case(random, 0xffffffff, 10), 'reset_network 0xffffffff (not 0)')
    yield noted(case(random, 0x80000000, 0), 'reset_network 0x80000000 (not 0)')
    for _ in range(min(runs, 7)):
        yield case(random, random.choice([0, 1, random.getrandbits(32)]), random.randrange(0, 40),
                   random.choice([None, random.getrandbits(32)]))
