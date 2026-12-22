# Sorts routines into "can run on its own in the emulator" classes from routines.tsv's Calls column.
#   python -I -X utf8 runnable.py [risk.tsv]      -> runnable.tsv beside this script, summary on screen
#
# The rule (static; the harness run has the last word, it stops at the first Windows function that has no fake):
#   An import is harmless when harness.FAKE_IMPORTS has a fake for it (text copies, wsprintfA, memory blocks).
#   A routine "reaches Windows" when it is the stub of an import that is not harmless, or calls a routine that does.
#   whole      : nothing the routine can reach by direct calls reaches Windows. Runs with the exe's real code throughout.
#   with stubs : the routine's own instructions call no Windows stub, but some routines it can reach do reach Windows.
#                The real code runs down to the boundary routines, which are stubbed (the call and its arguments are
#                logged and compared, it answers a fixed value). A boundary routine is a reached routine that reaches
#                Windows and is either outside the rule systems 1 to 12 (program, interface, graphics, sound, files:
#                message posting, debug log, network send, redraw, sound) or is a rules routine whose own instructions
#                call a Windows stub (marked "rules, own Windows call": what lies behind it needs another test).
#   not runnable: its own instructions call a Windows stub that has no fake (window, drawing, file, clock, sound).
#   A routine with a call through a pointer (indirect@) is marked: the static list may be short, the run decides.
import sys
sys.dont_write_bytecode = True
import os, re, csv

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import emulator as H
P = H.P

RISK = os.path.join(os.path.dirname(HERE), 'review', 'risk.tsv')


def main():
    risk = sys.argv[1] if len(sys.argv) > 1 else RISK
    rows = P.read_tsv(os.path.join(H.REWRITE, 'pseudocode', 'routines.tsv'))
    calls, imports, indirect = {}, {}, {}
    for address, row in rows.items():
        targets, names = [], []
        for token in row['Calls'].split('; '):
            m = re.match(r'(?:jmp )?0x([0-9a-f]+)', token)
            if m:
                targets.append(int(m.group(1), 16))
            elif re.match(r'[A-Z0-9]+\.\S+$', token):
                names.append(token)
        calls[address] = [t for t in targets if t in rows]
        imports[address] = names
        indirect[address] = 'indirect@' in row['Calls']

    def stops(address):
        return [n for n in imports[address] if n not in H.FAKE_IMPORTS]

    # which routines reach Windows: grow from the stubs of imports with no fake
    reaches = {a: stops(a)[0] for a in rows if stops(a)}
    changed = True
    while changed:
        changed = False
        for a in rows:
            if a not in reaches:
                for t in calls[a]:
                    if t in reaches:
                        reaches[a] = reaches[t]
                        changed = True
                        break

    def closure(address):
        seen, todo = set(), [address]
        while todo:
            a = todo.pop()
            for t in calls[a]:
                if t not in seen:
                    seen.add(t)
                    todo.append(t)
        return seen

    out, counts = [], {}
    with open(risk, encoding='utf8', newline='') as f:
        high = [r for r in csv.DictReader(f, delimiter='\t') if r['class'] == 'high']
    for r in high:
        address = int(r['address'], 16)
        row = rows[address]
        own = [t for t in calls[address] if stops(t)]          # Windows stubs its own instructions call
        own += [address] if stops(address) else []
        reach = closure(address)
        pointer = False
        if own:
            kind = 'not runnable'
            detail = 'its own code calls ' + ', '.join(sorted({stops(t)[0] for t in own}))
        else:
            stubbed, seen, todo = set(), set(), [address]
            while todo:                         # walk down, stopping at the boundary routines
                for t in calls[todo.pop()]:
                    if t in seen or t == address:
                        continue
                    seen.add(t)
                    rules = 1 <= int(rows[t]['System']) <= 12
                    if t in reaches and (not rules or any(stops(c) for c in calls[t])):
                        stubbed.add(t)
                    else:
                        todo.append(t)
            pointer = indirect[address] or any(indirect[a] for a in seen - stubbed)
            if stubbed:
                kind = 'with stubs'
                detail = '%d routines run, stub ' % len(seen - stubbed) + ', '.join(
                    '0x%x %s%s' % (t, rows[t]['Name'] or '(import stub)',
                                   ' (rules, own Windows call)' if 1 <= int(rows[t]['System']) <= 12 else '')
                    for t in sorted(stubbed))
            else:
                kind, detail = 'whole', '%d routines reached' % len(reach)
        if pointer and kind != 'not runnable':
            detail += '; has a call through a pointer'
        counts[kind] = counts.get(kind, 0) + 1
        out.append((r['address'], row['Name'], row['System'], kind, detail))
    path = os.path.join(os.path.dirname(HERE), 'review', 'runnable.tsv')
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write('address\tname\tsystem\tclass\tdetail\n')
        for line in sorted(out, key=lambda x: (['whole', 'with stubs', 'not runnable'].index(x[3]), x[0])):
            f.write('\t'.join(line) + '\n')
    print('%d high routines: %s; wrote %s' % (len(out), ', '.join('%s %d' % kv for kv in sorted(counts.items())), path))


if __name__ == '__main__':
    main()
