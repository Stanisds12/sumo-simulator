"""Create the closure file for scenario A (Rua da Sofia closed to private traffic).

Usage: python scripts/make_closure.py scenario/coimbra.net.xml scenario/sofia_fechada.add.xml
"""
import re
import sys

net_path, out_path = sys.argv[1], sys.argv[2]
net = open(net_path, encoding="utf-8").read()
edges = re.findall(r'<edge id="([^"]*)"[^>]*name="Rua da Sofia"', net)
lanes = []
for e in edges:
    block = re.search(r'<edge id="%s"[^>]*>(.*?)</edge>' % re.escape(e), net, re.S).group(1)
    lanes += re.findall(r'<lane id="([^"]*)"', block)

lines = ["<additional>",
         '    <rerouter id="sofia_fechada" edges="%s">' % " ".join(edges),
         '        <interval begin="0" end="3600">']
lines += ['            <closingLaneReroute id="%s" allow="bus bicycle pedestrian"/>' % l for l in lanes]
lines += ["        </interval>", "    </rerouter>", "</additional>"]
open(out_path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(f"{len(edges)} edges, {len(lanes)} lanes -> {out_path}")
