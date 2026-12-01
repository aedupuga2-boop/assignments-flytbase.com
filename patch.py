p = "src/drone_analyst/index.py"
s = open(p, encoding="utf-8").read()
if "def close" not in s:
    marker = "    # ---- writes"
    add = (
        "    def close(self) -> None:\n"
        "        self.conn.close()\n\n"
        "    def __enter__(self) -> \"FrameIndex\":\n"
        "        return self\n\n"
        "    def __exit__(self, *exc) -> None:\n"
        "        self.close()\n\n"
    )
    s = s.replace(marker, add + marker, 1)
    open(p, "w", encoding="utf-8").write(s)

p = "src/drone_analyst/cli.py"
s = open(p, encoding="utf-8").read()
if "with _run(" not in s:
    a = s.index('    if a.cmd == "run":')
    b = s.index("\n\nif __name__")
    new = (
        '    if a.cmd == "run":\n'
        '        with _run(a.db, a.scenario, a.quiet) as idx:\n'
        '            print(f"\\nIndexed {idx.stats()[\'frames\']} frames -> {a.db}")\n'
        '        return\n'
        '    if a.cmd == "ask":\n'
        '        with FrameIndex(a.db) as idx:\n'
        '            print(SecurityAnalystAgent(idx).ask(a.question))\n'
        '        return\n'
        '    with _run(a.db, a.scenario, quiet=a.cmd == "demo") as idx:\n'
        '        agent = SecurityAnalystAgent(idx)\n'
        '        if a.cmd == "demo":\n'
        '            for q in DEMO_QUESTIONS:\n'
        '                print(f"\\n> {q}\\n{agent.ask(q)}")\n'
        '        else:\n'
        '            print("\\nAsk about the footage (blank line to quit).")\n'
        '            while (q := input("> ").strip()):\n'
        '                print(agent.ask(q))\n'
    )
    open(p, "w", encoding="utf-8").write(s[:a] + new + s[b:])
print("patched OK")