"""Vergelijkt de netlijst van het schema met de netten op de gerouteerde print."""
import sys, re, collections
import pcbnew
name = sys.argv[1]
t = open(f"uit/{name}.net").read()
sch = {}
for m in re.finditer(r'\(net \(code "\d+"\) \(name "([^"]*)"\)(.*?)(?=\n    \(net |\Z)', t, re.S):
    for r, p in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"', m.group(2)):
        sch[(r, p)] = "" if m.group(1).startswith("unconnected") else m.group(1).lstrip("/")
bd = pcbnew.LoadBoard(sys.argv[2])
pcb = {(f.GetReference(), p.GetNumber()): p.GetNetname() for f in bd.GetFootprints() for p in f.Pads() if p.GetNumber()}
fout = [(k, sch.get(k), v) for k, v in pcb.items() if (sch.get(k) or "") != v] + [(k, v, "ontbreekt op print") for k, v in sch.items() if k not in pcb]
print(name, "pinnen schema", len(sch), "print", len(pcb), "verschillen", len(fout), fout[:6])
sys.exit(bool(fout))
