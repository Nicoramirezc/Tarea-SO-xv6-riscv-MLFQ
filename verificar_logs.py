#!/usr/bin/env python3
"""Verifica en un log de XV6 los puntos observables de la seccion 5.4.

Uso: python3 verificar_logs.py evidencias/evidencia_mlfq.log
"""
import re
import sys
from collections import Counter

EVENT_RE = re.compile(
    r"tick=(\d+) policy=(\w+) pid=(\d+) event=(\w+) "
    r"from=(\S+) to=(\S+) used=(\S+) reason=(\S+)")
MEAS_RE = re.compile(
    r"medicion policy=(\w+) pid=(\d+) name=(\S+) "
    r"t_creacion=(\d+) t_terminacion=(\d+) tiempo_sistema=(\d+)")
WORK_RE = re.compile(r"trabajo=(\d+) pid=(\d+) unidades=(\d+)")


def parse(path):
    events, measures, works, jobs = [], [], {}, {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            m = EVENT_RE.search(raw)
            if m:
                tick, policy, pid, event, src, dst, used, reason = m.groups()
                events.append({
                    "tick": int(tick), "policy": policy, "pid": int(pid),
                    "event": event, "from": src, "to": dst,
                    "used": used, "reason": reason,
                })
            m = MEAS_RE.search(raw)
            if m:
                policy, pid, name, tc, tt, ts = m.groups()
                measures.append({
                    "policy": policy, "pid": int(pid), "name": name,
                    "tc": int(tc), "tt": int(tt), "ts": int(ts),
                })
            m = WORK_RE.search(raw)
            if m:
                job, pid, units = map(int, m.groups())
                works[pid] = (job, units)
    return events, measures, works


def main():
    if len(sys.argv) != 2:
        print("uso: python3 verificar_logs.py <log>")
        sys.exit(2)
    events, measures, works = parse(sys.argv[1])
    if not measures:
        print("No se encontraron resumenes de medicion en el log.")
        sys.exit(1)

    policy = measures[0]["policy"]
    test = [m for m in measures if m["name"] == "mlfqtest"]
    if not test:
        print("No se encontraron mediciones de procesos mlfqtest.")
        sys.exit(1)
    parent = min(test, key=lambda m: m["pid"])
    children = sorted((m for m in test if m["pid"] != parent["pid"]),
                      key=lambda m: m["pid"])
    child_pids = [m["pid"] for m in children]
    for pid in child_pids:
        if pid not in works:
            works[pid] = (child_pids.index(pid) + 1, None)
    print(f"Log: {sys.argv[1]}")
    print(f"Politica: {policy}; hijos de mlfqtest: {child_pids}; "
          f"padre: {parent['pid']}")
    for m in children:
        job, units = works[m["pid"]]
        units_txt = "n/d" if units is None else str(units)
        print(f"  trabajo={job} pid={m['pid']} unidades={units_txt} "
              f"t_creacion={m['tc']} t_terminacion={m['tt']} "
              f"tiempo_sistema={m['ts']}")

    counts = Counter(e["event"] for e in events)
    print("Conteo de eventos:", dict(sorted(counts.items())))
    if policy == "RR":
        mlfq_events = ("DEMOTE", "ROTATE", "BOOST", "PREEMPT")
        bad = [e for e in events if e["event"] in mlfq_events]
        exits = [e for e in events if e["pid"] in child_pids
                 and e["event"] == "EXIT"]
        ok = (len(children) == 3 and not bad and
              all(any(e["pid"] == pid for e in exits) for pid in child_pids)
              and all(m["ts"] == m["tt"] - m["tc"] for m in children))
        print("Punto 5 (terminacion):",
              "CUMPLE" if ok else "NO CUMPLE")
        print("Eventos MLFQ bajo RR:", "ninguno" if not bad else bad[:3])
        print("RESULTADO RR:", "OK" if ok else "FALLA")
        sys.exit(0 if ok else 1)

    child_events = [e for e in events if e["pid"] in child_pids]

    # 1. Alternancia entre hijos de igual prioridad (despachos desde la misma cola).
    alternances = []
    last_at_level = {}
    for e in child_events:
        if e["event"] != "DISPATCH" or e["from"] not in ("Q0", "Q1", "Q2"):
            continue
        lvl = e["from"]
        if lvl in last_at_level and last_at_level[lvl]["pid"] != e["pid"]:
            alternances.append((last_at_level[lvl], e))
        last_at_level[lvl] = e
    print("\n1. Alternancia en una misma cola:",
          "CUMPLE" if alternances else "NO CUMPLE")
    for a, b in alternances[:3]:
        print(f"   tick={a['tick']} pid={a['pid']} {a['from']} -> "
              f"tick={b['tick']} pid={b['pid']} {b['from']}")

    # 2. Descensos Q0->Q1 y Q1->Q2 para cada hijo.
    demotes = [e for e in child_events if e["event"] == "DEMOTE"]
    ok_demote = True
    print("\n2. Descensos por hijo:",
          "CUMPLE" if demotes else "NO CUMPLE")
    for pid in child_pids:
        e01 = [e for e in demotes if e["pid"] == pid and e["from"] == "Q0"
               and e["to"] == "Q1" and e["used"] == "5"]
        e12 = [e for e in demotes if e["pid"] == pid and e["from"] == "Q1"
               and e["to"] == "Q2" and e["used"] == "10"]
        if e01 and e12:
            print(f"   pid={pid}: Q0->Q1 tick={e01[0]['tick']} used=5; "
                  f"Q1->Q2 tick={e12[0]['tick']} used=10")
        else:
            ok_demote = False
            print(f"   pid={pid}: FALTA descenso Q0->Q1 o Q1->Q2")
    if not demotes:
        ok_demote = False
    ok_demote = ok_demote and all(
        any(e["pid"] == pid for e in demotes) for pid in child_pids)

    # 3. Rotacion en Q2 por agotar el quantum de 15 ticks.
    rot = [e for e in child_events if e["event"] == "ROTATE"
           and e["from"] == "Q2" and e["to"] == "Q2" and e["used"] == "15"]
    print("\n3. Rotacion en Q2 por quantum de 15:",
          "CUMPLE" if rot else "NO CUMPLE")
    for e in rot[:4]:
        print(f"   tick={e['tick']} pid={e['pid']} {e['from']}->{e['to']} "
              f"used={e['used']} reason={e['reason']}")

    # 4. Boost que afecte al menos a un hijo activo (termina despues del boost).
    term_by_pid = {m["pid"]: m["tt"] for m in children}
    boosts = [e for e in child_events if e["event"] == "BOOST"]
    active_boosts = [e for e in boosts
                     if e["tick"] % 100 == 0 and
                     term_by_pid.get(e["pid"], -1) > e["tick"]]
    print("\n4. Recuperacion de prioridad sobre hijo activo:",
          "CUMPLE" if active_boosts else "NO CUMPLE")
    for e in active_boosts[:4]:
        print(f"   tick={e['tick']} pid={e['pid']} {e['from']}->{e['to']} "
              f"used={e['used']} reason={e['reason']} "
              f"(termina en tick={term_by_pid[e['pid']]})")

    # 5. Terminacion de los tres hijos y coherencia del tiempo_sistema.
    exits = [e for e in child_events if e["event"] == "EXIT"]
    ok_term = (len(children) == 3 and
               all(any(e["pid"] == m["pid"] for e in exits) for m in children)
               and all(m["ts"] == m["tt"] - m["tc"] for m in children))
    print("\n5. Terminacion de los tres hijos:",
          "CUMPLE" if ok_term else "NO CUMPLE")
    for m in children:
        print(f"   pid={m['pid']} t_creacion={m['tc']} "
              f"t_terminacion={m['tt']} tiempo_sistema={m['ts']}")

    ok = (alternances and ok_demote and rot and active_boosts and ok_term)
    print("\nRESULTADO MLFQ:", "OK" if ok else "FALLA")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
