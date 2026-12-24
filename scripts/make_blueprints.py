"""Draw the engineering diagrams used in docs/ (light and dark).

Every diagram ends in diagram(), which adds the key. When the code changes, change the matching function here.
Run: python scripts/make_blueprints.py
"""

from brand import CROW, OUT, THEMES, W, arrow, box, diagram, dot, label, relation, sub, text, zone


def context(name: str) -> str:
    """Who and what AETHER exchanges data with."""
    ink, accent = THEMES[name]["ink"], THEMES[name]["accent"]
    out = [
        box(
            44,
            90,
            260,
            170,
            "API client",
            ("Holds the readings.", "Later, the Aether agent"),
            name,
            kind="Person or software",
        ),
        box(
            510,
            60,
            260,
            230,
            "AETHER",
            (
                "Forward model",
                "Source inference",
                "Investigation record",
                "Measurement planning",
                "(planned)",
            ),
            name,
            kind="Software system",
        ),
        box(
            976,
            90,
            260,
            170,
            "Sensing platform",
            ("Simulated today. Recorded", "data or a vehicle can", "implement the interface"),
            name,
            kind="External system",
        ),
        arrow([(312, 140), (502, 140)], ink, True),
        label(407, 126, "wind, readings", name),
        arrow([(502, 210), (312, 210)], accent, True),
        label(407, 236, "estimate, intervals,", name),
        label(407, 258, "evidence", name),
        arrow([(968, 140), (778, 140)], ink, True),
        label(873, 126, "gas, mast wind", name),
        arrow([(778, 210), (968, 210)], accent, False),
        label(873, 236, "next position", name),
    ]
    return diagram(
        name,
        290,
        "System context: an API client sends wind and readings and receives an estimate with evidence; a sensing platform supplies gas and wind measurements and, once planning is built, receives the next position",
        out,
        "Data flow",
    )


def components(name: str) -> str:
    """Modules in src/aether, grouped by what they are allowed to see."""
    ink, accent = THEMES[name]["ink"], THEMES[name]["accent"]
    a, b, c, w, h = 68, 478, 888, 324, 122
    top, middle, low = 110, 270, 430
    zone_end, base = 576, 634

    def module(x: int, y: int, title: str, lines: tuple[str, ...]) -> str:
        return box(x, y, w, h, title, lines, name, kind="Component: Python module")

    out = [
        zone(44, 60, 372, zone_end - 60, "Evaluation domain: holds ground truth", name),
        zone(454, 60, 372, zone_end - 60, "Inference domain: observations only", name),
        zone(864, 60, 372, zone_end - 60, "Service domain: requests and records", name),
        module(a, top, "scenarios.py", ("make_scenario, simulate", "Seeded ground-truth worlds")),
        module(
            a,
            middle,
            "sensors.py",
            ("Sensors protocol, SimSensors", "Noise, dropout, mast wind error"),
        ),
        module(
            a, low, "evaluate.py, sweep.py", ("find_leak, score", "Localisation error and coverage")
        ),
        box(
            b,
            top,
            w,
            h,
            "Measurement planning",
            ("Position of the next reading",),
            name,
            False,
            kind="Component",
        ),
        module(
            b, middle, "finder.py", ("BayesFinder, Estimate", "Posterior over 9,216 hypotheses")
        ),
        module(c, top, "service.py", ("FastAPI routes, map cache", "Request validation, warnings")),
        module(
            c, middle, "store.py", ("Store: save, load, evidence", "One transaction per record")
        ),
        module(c, low, "ontology.py", ("check_link, VERSION", "Record types and allowed links")),
        box(
            44,
            base,
            782,
            100,
            "solver.py",
            (
                "run, step, wind_rate, diffusion_rate, leak_source, read_at. Shared numerical kernel, no state",
            ),
            name,
            kind="Component: Python module",
        ),
        box(
            864,
            base,
            372,
            100,
            "data/aether.db",
            ("Never holds ground truth",),
            name,
            kind="Container: SQLite file",
        ),
        arrow([(230, top + h), (230, middle)], ink, True),
        label(242, top + h + 25, "true field", name, "start"),
        arrow([(a, top + 55), (56, top + 55), (56, low + 55), (a, low + 55)], ink, True),
        arrow([(392, middle + 75), (478, middle + 75)], ink, True),
        label(435, middle + 99, "readings", name),
        arrow([(640, middle), (640, top + h)], accent, False),
        arrow(
            [(478, top + 55), (435, top + 55), (435, middle + 35), (392, middle + 35)],
            accent,
            False,
        ),
        arrow([(560, middle + h), (560, low + 55), (392, low + 55)], accent, True),
        label(480, low + 80, "estimate", name),
        arrow(
            [(802, middle + 55), (845, middle + 55), (845, top + 55), (888, top + 55)], accent, True
        ),
        arrow([(1050, top + h), (1050, middle)], ink, True),
        label(1062, top + h + 25, "save", name, "start"),
        arrow([(1050, middle + h), (1050, low)], ink, True),
        label(1062, middle + h + 25, "check link", name, "start"),
        arrow([(1212, middle + 55), (1224, middle + 55), (1224, base)], ink, True),
        arrow([(230, zone_end), (230, base)], ink, True),
        label(242, zone_end + 34, "simulate", name, "start"),
        arrow([(720, middle + h), (720, base)], ink, True),
        label(732, zone_end + 34, "solve maps", name, "start"),
    ]
    return diagram(
        name,
        base + 100,
        "Component diagram. The evaluation domain holds ground truth: scenarios, sensors, scoring. The inference domain receives readings only: finder, and planned measurement planning. The service domain: service, store, ontology and a SQLite file. All numerical work uses solver.py",
        out,
        "Data flow or call",
    )


def sequence(name: str) -> str:
    """POST /investigations, call by call."""
    th = THEMES[name]
    ink, muted, accent = th["ink"], th["muted"], th["accent"]
    cols = {
        "client": 120,
        "service": 340,
        "cache": 560,
        "finder": 770,
        "solver": 970,
        "store": 1160,
    }
    heads = ("API client", "service.py", "Map cache", "finder.py", "solver.py", "store.py")
    end = 936
    out = []
    for x, head in zip(cols.values(), heads, strict=True):
        out.append(f'<path d="M{x} 86V{end}" stroke="{muted}" stroke-width="1"/>')
        out.append(
            f'<rect x="{x - 76}" y="40" width="152" height="46" fill="{th["bg"]}" stroke="{ink}" stroke-width="1.5"/>'
        )
        out.append(text(x, 69, head, ink, 18, 'text-anchor="middle" font-weight="500"'))

    def message(y: int, a: str, b: str, s: str, colour: str = ink) -> None:
        out.append(arrow([(cols[a], y), (cols[b], y)], colour, True))
        left = min(cols[a], cols[b])
        out.append(label(left + 14, y - 9, s, name, "start"))

    def own(y: int, at: str, s: str, side: str = "start") -> None:
        x = cols[at]
        out.append(arrow([(x, y), (x + 26, y), (x + 26, y + 20), (x, y + 20)], ink, True))
        out.append(label(x + (38 if side == "start" else -12), y + 16, s, name, side))

    def block(y: int, h: int, x: int, right: int, s: str) -> None:
        out.append(
            f'<rect x="{x}" y="{y}" width="{right - x}" height="{h}" fill="{th["rule"]}" fill-opacity="0.35" stroke="{muted}"/>'
        )
        out.append(label(x + 12, y + 24, s, name, "start"))

    block(262, 186, 480, 1050, "alt: wind not in cache")
    block(530, 82, 250, 850, "loop: each reading")
    message(126, "client", "service", "POST /investigations")
    own(150, "service", "validate schema and ranges; 422 on failure")
    message(230, "service", "cache", "maps_for(wind), under lock")
    message(320, "cache", "finder", "BayesFinder(wind)")
    message(358, "finder", "solver", "run(576 sources)")
    message(394, "solver", "finder", "unit maps", muted)
    message(430, "finder", "cache", "instance", muted)
    message(484, "service", "finder", "fresh(): shared maps, uniform prior")
    message(590, "service", "finder", "update(x, y, gas)")
    message(654, "service", "finder", "estimate()")
    message(692, "finder", "service", "posterior mean, 90% intervals", accent)
    message(752, "service", "store", "save(request, answer, used)")
    own(776, "store", "commit", "end")
    message(836, "store", "service", "record with id and timestamp", muted)
    message(896, "service", "client", "201 Investigation", accent)
    return diagram(
        name,
        end,
        "Sequence diagram for POST /investigations: validate, fetch or build the gas maps for the wind, update the posterior for each reading, estimate, save in one transaction, respond 201",
        out,
        "Call",
        returns=True,
    )


def data_model(name: str) -> str:
    """Tables in store.SCHEMA and the four links ontology v1 allows."""
    th = THEMES[name]
    ink = th["ink"]
    out = []

    def table(x: int, y: int, title: str, columns: tuple[tuple[str, str], ...]) -> None:
        h = 46 + 27 * len(columns) + 8
        out.append(
            f'<rect x="{x}" y="{y}" width="290" height="{h}" fill="{th["bg"]}" stroke="{ink}" stroke-width="1.5"/>'
        )
        out.append(f'<path d="M{x} {y + 42}h290" stroke="{ink}"/>')
        out.append(text(x + 16, y + 28, title, ink, 19, 'font-weight="500"'))
        for k, (column, kind) in enumerate(columns):
            out.append(text(x + 16, y + 67 + 27 * k, column, ink, 16))
            out.append(text(x + 274, y + 67 + 27 * k, kind, ink, 16, 'text-anchor="end"'))

    key = (("num", "INTEGER PK"), ("id", "derived"))
    table(
        44,
        50,
        "investigations",
        (
            *key,
            ("created_at", "TEXT"),
            ("ontology_version", "INTEGER"),
            ("wind_speed", "REAL"),
            ("wind_direction", "REAL"),
        ),
    )
    table(44, 370, "readings", (*key, ("x, y", "REAL"), ("gas", "REAL, nullable")))
    table(
        495,
        50,
        "estimates",
        (
            *key,
            ("x, y", "REAL"),
            ("strength", "REAL"),
            ("spread_x, spread_y", "REAL"),
            ("x_low, x_high", "REAL"),
            ("y_low, y_high", "REAL"),
            ("warnings", "TEXT, JSON"),
        ),
    )
    table(946, 50, "models", (("name", "TEXT PK"), ("id", "derived")))
    table(946, 370, "links", (("from_id", "TEXT PK"), ("link", "TEXT PK"), ("to_id", "TEXT PK")))
    out += [
        relation([(495, 150), (334, 150)], "one", "one", ink),
        label(414, 138, "part_of", name),
        relation([(189, 370), (189, 266)], "one+", "one", ink),
        label(204, 324, "part_of", name, "start"),
        relation([(640, 320), (640, 440), (334, 440)], "0/1", "one+", ink),
        label(486, 428, "uses", name),
        relation([(785, 100), (946, 100)], "one+", "one", ink),
        label(865, 88, "made_by", name),
    ]
    return diagram(
        name,
        532,
        "Data model: investigations, readings, estimates and models, joined by typed rows in a links table: part_of, uses and made_by",
        out,
        crows=tuple(CROW),
    )


def inference(name: str) -> str:
    """Tensor shapes through BayesFinder."""
    ink, accent = THEMES[name]["ink"], THEMES[name]["accent"]
    x, w, h = (68, 368, 668, 968), 244, 104
    rows = (92, 288, 484)
    out = [
        zone(44, 40, 1192, 176, "Precompute: once per wind", name),
        zone(44, 236, 1192, 176, "Update: once per reading", name),
        zone(44, 432, 1192, 176, "Estimate: on request", name),
    ]
    steps = (
        (
            ("Mast wind", ("speed, direction",)),
            ("leak_source", ("unit strength", "(576, 64, 64)")),
            ("run", ("integrate to t = 5", "(576, 64, 64)")),
            ("Unit maps", ("response to q = 1", "(576, 64, 64)")),
        ),
        (
            ("Reading", ("x, y, gas",)),
            ("read_at", ("bilinear sample", "(576,)")),
            ("predict", ("scale by 16 strengths", "(576, 16)")),
            ("update_log_trust", ("Gaussian log-likelihood", "(576, 16)")),
        ),
        (
            ("softmax", ("normalise", "(576, 16)")),
            ("Marginals", ("sum over strength", "(24, 24)")),
            ("Estimate", ("posterior mean,", "90% intervals")),
        ),
    )
    for row, y in zip(steps, rows, strict=True):
        for k, (title, lines) in enumerate(row):
            out.append(
                box(
                    x[k],
                    y,
                    w,
                    h,
                    title,
                    lines,
                    name,
                    colour="accent" if title == "Estimate" else "ink",
                )
            )
            if k:
                out.append(
                    arrow(
                        [(x[k - 1] + w, y + h / 2), (x[k], y + h / 2)],
                        accent if title == "Estimate" else ink,
                        True,
                    )
                )
    for (k0, y0), (k1, y1) in (((3, rows[0]), (1, rows[1])), ((3, rows[1]), (0, rows[2]))):
        turn, start, stop = y0 + h + 30, x[k0] + w / 2, x[k1] + 200  # clear of the zone names
        out.append(arrow([(start, y0 + h), (start, turn), (stop, turn), (stop, y1)], ink, True))
    return diagram(
        name,
        608,
        "Inference data flow with tensor shapes: 576 unit-strength maps are precomputed per wind; each reading updates a 576 by 16 log posterior; the estimate is its mean and 90% intervals",
        out,
        "Data flow",
    )


def discretisation(name: str) -> str:
    """The staggered cell, and the three passes of one time step."""
    th = THEMES[name]
    ink, muted = th["ink"], th["muted"]
    left, top, s = 64, 70, 150
    out = [
        f'<path d="M{left + k * s} {top}v{3 * s}M{left} {top + k * s}h{3 * s}" stroke="{muted}" stroke-width="1"/>'
        for k in range(4)
    ]
    x0, y0 = left + s, top + s
    out.append(
        f'<rect x="{x0}" y="{y0}" width="{s}" height="{s}" fill="{th["rule"]}" fill-opacity="0.35" stroke="{ink}" stroke-width="2"/>'
    )
    middle = left + 1.5 * s, top + 1.5 * s
    for i, j, index in (
        (0, 0, "j, i"),
        (-1, 0, "j, i−1"),
        (1, 0, "j, i+1"),
        (0, -1, "j−1, i"),
        (0, 1, "j+1, i"),
    ):
        x, y = middle[0] + i * s, middle[1] + j * s
        shift = 14 * i  # clear of the flux arrows
        out.append(dot(x + shift, y - 8 * (j == 0) + 14 * j, 4, ink))
        out.append(label(x + shift, y + 18 - 8 * (j == 0) + 14 * j, sub("c", index), name))
    out += [
        arrow([(x0 - 22, middle[1] + 40), (x0 + 22, middle[1] + 40)], ink, True),
        label(x0 - 10, middle[1] + 60, sub("F", "i−½"), name, "end"),
        arrow([(x0 + s - 22, middle[1] + 40), (x0 + s + 22, middle[1] + 40)], ink, True),
        label(x0 + s + 10, middle[1] + 60, sub("F", "i+½"), name, "start"),
        arrow([(middle[0] + 46, y0 - 22), (middle[0] + 46, y0 + 22)], ink, True),
        label(middle[0] + 38, y0 - 14, sub("G", "j−½"), name, "end"),
        arrow([(middle[0] + 46, y0 + s - 22), (middle[0] + 46, y0 + s + 22)], ink, True),
        label(middle[0] + 38, y0 + s + 20, sub("G", "j+½"), name, "end"),
    ]
    x, w, h = 640, 480, 92
    passes = (
        ("safe_dt", "80% of the tightest stability limit"),
        ("Pass 1: advection in x", "van Leer flux with Courant correction"),
        ("Pass 2: advection in y", "same flux, on the updated field"),
        ("Pass 3: diffusion and source", "central flux, plus S from leak_source"),
    )
    ys = [50 + 120 * k for k in range(4)]
    for y, (title, line) in zip(ys, passes, strict=True):
        out.append(box(x, y, w, h, title, (line,), name))
    for y in ys[1:]:
        out.append(arrow([(x + w / 2, y - 28), (x + w / 2, y)], ink, True))
    loop = x + w + 50
    out.append(
        arrow(
            [
                (x + w, ys[3] + h / 2),
                (loop, ys[3] + h / 2),
                (loop, ys[1] + h / 2),
                (x + w, ys[1] + h / 2),
            ],
            ink,
            True,
        )
    )
    out.append(label(loop, ys[2] + 34, "until t = 5,", name))
    out.append(label(loop, ys[2] + 58, "swapping", name))
    out.append(label(loop, ys[2] + 82, "1 and 2", name))
    return diagram(
        name,
        520,
        "Discretisation: concentration at cell centres, fluxes on cell faces. One time step is advection in x, advection in y, then diffusion and source; the two advection passes swap order each step",
        out,
        "Flux or next step",
    )


def deployment(name: str) -> str:
    """Where each part runs today."""
    ink = THEMES[name]["ink"]
    top, low, h = 140, 302, 126
    out = [
        zone(44, 40, 1192, 438, "Host: one Mac, no external network exposure", name),
        zone(400, 90, 480, 364, "Process: python -m aether.service", name),
        box(
            68,
            top,
            230,
            h,
            "API client",
            ("Browser, curl or script", "on the same host"),
            name,
            kind="Person or software",
        ),
        box(
            424,
            top,
            432,
            h,
            "service.py",
            ("Bound to 127.0.0.1:8000", "OpenAPI schema at /docs"),
            name,
            kind="Component: FastAPI on Uvicorn",
        ),
        box(
            424,
            low,
            186,
            h,
            "Map cache",
            ("LRU, 8 winds", "about 19 MB each"),
            name,
            kind="Component: memory",
        ),
        box(
            630,
            low,
            226,
            h,
            "finder.py",
            ("CPU, float64", "posterior update"),
            name,
            kind="Component: Python module",
        ),
        box(
            982,
            top,
            230,
            h,
            "data/aether.db",
            ("One file, not in Git",),
            name,
            kind="Container: SQLite file",
        ),
        box(
            982,
            low,
            230,
            h,
            "GPU (Metal)",
            ("float32 map solves;", "CPU float64 fallback"),
            name,
            kind="Hardware",
        ),
        arrow([(298, 203), (424, 203)], ink, True, both=True),
        label(349, 189, "HTTP", name),
        arrow([(856, 203), (982, 203)], ink, True, both=True),
        label(930, 189, "sqlite3", name),
        arrow([(526, top + h), (526, low)], ink, True),
        arrow([(754, top + h), (754, low)], ink, True),
        arrow([(610, 365), (630, 365)], ink, True),
        arrow([(982, 400), (940, 400), (940, 441), (526, 441), (526, low + h)], ink, True),
        label(930, 388, "gas maps", name),
    ]
    return diagram(
        name,
        478,
        "Deployment: one local process serves HTTP on 127.0.0.1:8000, solves gas maps on the Mac GPU, keeps eight winds in memory and writes a single SQLite file",
        out,
        "Data flow or call",
    )


def lifecycle(name: str) -> str:
    """One investigation, from request to report."""
    th = THEMES[name]
    ink, muted, accent = th["ink"], th["muted"], th["accent"]
    y, w, h = 80, 200, 104
    x = (44, 292, 540, 1036)
    cx, cy, r = 888, y + h / 2, 82
    out = [
        box(x[0], y, w, h, "Request", ("mast wind, and later", "a reading budget"), name),
        box(x[1], y, w, h, "Measure", ("gas at one", "position"), name),
        box(x[2], y, w, h, "Infer", ("posterior over", "the source"), name),
        f'<path d="M{cx - r} {cy}L{cx} {cy - r}L{cx + r} {cy}L{cx} {cy + r}Z" fill="{th["bg"]}" stroke="{muted}" stroke-width="1.5" stroke-dasharray="5 5"/>',
        text(cx, cy - 4, "Certain, or", ink, 16, 'text-anchor="middle"'),
        text(cx, cy + 18, "budget spent?", ink, 16, 'text-anchor="middle"'),
        box(
            x[3], y, w, h, "Report", ("estimate, intervals", "and evidence"), name, colour="accent"
        ),
        box(x[2], 290, w, h, "Plan", ("most informative", "next position"), name, False),
        arrow([(244, cy), (292, cy)], ink, True),
        arrow([(492, cy), (540, cy)], ink, True),
        arrow([(740, cy), (cx - r, cy)], ink, False),
        arrow([(cx + r, cy), (1036, cy)], ink, False),
        label(1002, cy - 12, "yes", name),
        arrow([(cx, cy + r), (cx, 342), (740, 342)], ink, False),
        label(cx + 14, 262, "no", name, "start"),
        arrow([(540, 342), (392, 342), (392, y + h)], accent, False),
        label(466, 328, "next position", name),
    ]
    return diagram(
        name,
        394,
        "Investigation lifecycle: request, measure, infer, then report if certain or out of budget, otherwise plan the next position and measure again. The stopping rule and planning are not built yet",
        out,
        "Next step",
    )


def protocol(name: str) -> str:
    """How a method is scored without seeing the answer."""
    ink, accent = THEMES[name]["ink"], THEMES[name]["accent"]
    y, w, h = 150, 204, 126
    x = (44, 291, 538, 785, 1032)
    parts = (
        ("Seed", ("one integer", "per scenario")),
        ("Scenario", ("source position,", "strength and wind")),
        ("SimSensors", ("noise, dropout,", "mast wind error")),
        ("Method under test", ("sees observations", "only")),
        ("Score", ("error, interval", "coverage")),
    )
    out = [box(a, y, w, h, title, lines, name) for a, (title, lines) in zip(x, parts, strict=True)]
    for k in range(4):
        out.append(
            arrow([(x[k] + w, y + h / 2), (x[k + 1], y + h / 2)], accent if k == 3 else ink, True)
        )
    out += [
        arrow(
            [(x[1] + w / 2, y), (x[1] + w / 2, 80), (x[4] + w / 2, 80), (x[4] + w / 2, y)],
            ink,
            True,
        ),
        label((x[1] + x[4] + w) / 2, 66, "ground truth, never passed to the method", name),
        label(x[3] + w / 2, y + h + 30, "swap one method at a time;", name),
        label(x[3] + w / 2, y + h + 53, "scenarios stay the same", name),
    ]
    return diagram(
        name,
        329,
        "Evaluation protocol: a seed defines a scenario; simulated sensors pass noisy observations to the method under test; the score compares its estimate with ground truth, which the method never receives",
        out,
        "Data flow",
    )


def agent(name: str) -> str:
    """The planned Aether agent and the only paths it has to data."""
    ink = THEMES[name]["ink"]
    out = [
        zone(330, 40, 340, 470, "Agent: at most 8 tool calls", name),
        box(44, 212, 200, 104, "Operator", ("asks, and confirms", "every action"), name, False),
        box(
            354,
            92,
            292,
            126,
            "Language model",
            ("selects a tool, or writes", "the answer from results.", "Produces no quantities"),
            name,
            False,
        ),
        box(
            354,
            312,
            292,
            172,
            "Dispatcher",
            ("typed arguments", "record IDs must exist", "budget enforced", "every call traced"),
            name,
            False,
        ),
        box(
            760, 60, 210, 104, "Read tools", ("estimates, evidence,", "run comparison"), name, False
        ),
        box(
            760,
            212,
            210,
            104,
            "Document search",
            ("cited passages,", "treated as data"),
            name,
            False,
        ),
        box(
            760,
            364,
            210,
            104,
            "Action tools",
            ("start or continue", "an investigation"),
            name,
            False,
        ),
        box(
            1036, 60, 200, 104, "Investigation record", ("investigations and", "their links"), name
        ),
        box(1036, 364, 200, 104, "Workflow", ("fixed steps, no", "language model"), name, False),
        arrow([(244, 264), (330, 264)], ink, False, both=True),
        arrow([(450, 218), (450, 312)], ink, False),
        label(438, 270, "call", name, "end"),
        arrow([(550, 312), (550, 218)], ink, False),
        label(562, 270, "result", name, "start"),
        arrow([(646, 398), (715, 398), (715, 112), (760, 112)], ink, False),
        arrow([(646, 398), (715, 398), (715, 264), (760, 264)], ink, False),
        arrow([(646, 398), (760, 398)], ink, False),
        arrow([(970, 112), (1036, 112)], ink, False),
        arrow([(970, 416), (1036, 416)], ink, False),
        arrow([(1136, 364), (1136, 164)], ink, False),
    ]
    return diagram(
        name,
        510,
        "Aether agent, planned: the language model asks a dispatcher for tools; the dispatcher checks arguments, records and budget; tools read the investigation record, search documents or start the fixed workflow. No path leads to ground truth",
        out,
        "Data flow or call",
    )


def ontology(name: str) -> str:
    """Record types and links: version 1 solid, later versions dashed."""
    ink = THEMES[name]["ink"]
    w, h = 210, 56

    def node(x: int, y: int, title: str, built: bool) -> str:
        return box(x, y, w, h, title, (), name, built)

    x = (44, 371, 698, 1026)
    y = (50, 230, 410)
    out = [
        node(x[0], y[0], "Sensor", False),
        node(x[1], y[0], "Investigation", True),
        node(x[0], y[1], "Reading", True),
        node(x[1], y[1], "Estimate", True),
        node(x[2], y[1], "Model", True),
        node(x[3], y[1], "Document", False),
        node(x[1], y[2], "Decision", False),
        arrow([(149, 230), (149, 106)], ink, False),
        label(161, 174, "taken_by", name, "start"),
        arrow([(220, 230), (220, 190), (420, 190), (420, 106)], ink, True),
        label(320, 178, "part_of", name),
        arrow([(500, 230), (500, 106)], ink, True),
        label(512, 174, "part_of", name, "start"),
        arrow([(371, 258), (254, 258)], ink, True),
        label(312, 246, "uses", name),
        arrow([(581, 258), (698, 258)], ink, True),
        label(640, 246, "made_by", name),
        arrow([(1026, 258), (908, 258)], ink, False),
        label(967, 246, "describes", name),
        arrow([(476, 410), (476, 286)], ink, False),
        label(488, 354, "based_on", name, "start"),
        arrow([(540, 286), (540, 318), (612, 318), (612, 274), (581, 274)], ink, False),
        label(624, 318, "replaces", name, "start"),
        arrow([(371, 438), (149, 438), (149, 286)], ink, False),
        label(260, 426, "led_to", name),
    ]
    return diagram(
        name,
        466,
        "Ontology: readings and estimates are part of an investigation; an estimate uses readings and is made by a model. Planned: sensors, decisions and documents",
        out,
        "Link",
    )


BLUEPRINTS = {
    "context": context,
    "components": components,
    "sequence": sequence,
    "data-model": data_model,
    "inference": inference,
    "discretisation": discretisation,
    "deployment": deployment,
    "lifecycle": lifecycle,
    "protocol": protocol,
    "agent": agent,
    "ontology": ontology,
}

if __name__ == "__main__":
    for key, draw in BLUEPRINTS.items():
        for name in THEMES:
            (OUT / f"{key}-{name}.svg").write_text(draw(name))
    print(f"wrote {len(BLUEPRINTS)} blueprints, {W} wide, light and dark, to {OUT}")
