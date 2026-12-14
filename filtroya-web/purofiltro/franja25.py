import sys, pathlib
R = pathlib.Path(sys.argv[1]); n = 0
for m in ("samsung", "lg", "whirlpool", "ge"):
    for e in ("html", "php"):
        f = R / "purofiltro-marca" / m / f"index.{e}"
        t = f.read_text(encoding="utf-8")
        assert t.count('<section class="franja">') == 1 and t.count("</style>") >= 1
        if "/* franja: debajo de los productos */" in t: continue
        i = t.index("</style>")
        t = t[:i] + "/* franja: debajo de los productos */\n.franja{margin-top:26px}\n" + t[i:]
        f.write_text(t, encoding="utf-8"); n += 1
print("portadas ajustadas:", n)
