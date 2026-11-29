"""Run the base and closure scenarios with seeds 1-10 and store all outputs.

Usage (from the repository root): python scripts/run_experiments.py
Requires SUMO 1.28.0 on the PATH (the `sumo` command).
"""
import os
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCN = os.path.join(ROOT, "scenario")
RAW = os.path.join(ROOT, "results", "raw")
os.makedirs(RAW, exist_ok=True)

# closure file (scenario A)
subprocess.run(["python3", os.path.join(ROOT, "scripts", "make_closure.py"),
                os.path.join(SCN, "coimbra.net.xml"), os.path.join(SCN, "sofia_fechada.add.xml")], check=True)

BASE_ADD = "metrobus.add.xml,smtuc.add.xml,coimbra.poly.xml"
CONFIGS = {
    "base": BASE_ADD,
    "cenA": BASE_ADD + ",sofia_fechada.add.xml",
}
for scen, adds in CONFIGS.items():
    cfg = os.path.join(RAW, f"{scen}.sumocfg")
    with open(cfg, "w", encoding="utf-8") as f:
        f.write(f"""<configuration>
  <input>
    <net-file value="{SCN}/coimbra.net.xml"/>
    <route-files value="{SCN}/metrobus.rou.xml,{SCN}/smtuc.rou.xml,{SCN}/passageiros.rou.xml,{SCN}/carros.rou.xml,{SCN}/bicicletas.rou.xml,{SCN}/peoes.rou.xml"/>
    <additional-files value="{','.join(os.path.join(SCN, a) for a in adds.split(','))}"/>
  </input>
  <time><begin value="0"/><end value="1800"/></time>
  <processing>
    <ignore-route-errors value="true"/>
    <time-to-teleport value="300"/>
    <ignore-junction-blocker value="10"/>
    <time-to-impatience value="30"/>
    <collision.action value="warn"/>
  </processing>
  <report><no-step-log value="true"/><no-warnings value="true"/></report>
</configuration>
""")
    for seed in range(1, 11):
        p = lambda kind: os.path.join(RAW, f"{scen}_s{seed}_{kind}.xml")
        subprocess.run(["sumo", "-c", cfg, "--seed", str(seed),
                        "--stop-output", p("stop"),
                        "--tripinfo-output", p("trip"), "--tripinfo-output.write-unfinished", "true",
                        "--personinfo-output", p("person"),
                        "--vehroute-output", p("vr"), "--vehroute-output.exit-times", "true"],
                       check=True, capture_output=True)
        print("done", scen, seed)
