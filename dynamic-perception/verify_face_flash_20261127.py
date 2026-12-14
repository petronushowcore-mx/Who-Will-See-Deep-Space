"""Verify finite face-flash, pulse and slide models with Python, Z3 and cvc5."""

import argparse
from collections import deque
from itertools import product
import shutil
import subprocess
import sys


BOARDS = {
    "square": ((0, 0), (1, 0), (0, 1), (1, 1)),
    "T": ((0, 0), (1, 0), (2, 0), (1, 1)),
    "line": ((0, 0), (1, 0), (2, 0), (3, 0)),
}
SLOTS = ("L", "X", "Y")
SCHEDULES = tuple(product(range(4), repeat=2))


def execute(command, stdin=None):
    result = subprocess.run(command, input=stdin, capture_output=True, text=True, errors="backslashreplace", timeout=150)
    if result.returncode:
        raise RuntimeError(f"{command[0]} rc={result.returncode}: {result.stdout[-400:]} {result.stderr[-900:]}")
    return result.stdout


def trace(masks, *, start="L", forwarding=True, hold=True, delay=0):
    """Return reachable position alternatives at tick 0 and after each physical tick.

    Each row is a set of positions reachable by one pulse under the fixed
    contact schedule, not the simultaneous positions of several copies.
    With hold=True the pulse may stay in place instead of transmitting;
    hold=False removes that alternative, so an untransmitted pulse is lost.
    Earliest arrival times suffice under retention: an earlier arrival can
    wait to match any later arrival before forwarding.

    delay is the minimum extra waiting time at X before X->Y forwarding
    is enabled; traversing the contact still takes one physical tick.
    It does not model delivery delay from a sensor to the observer.
    """
    masks = tuple(masks)
    if any(type(mask) is not int or not 0 <= mask <= 3 for mask in masks):
        raise ValueError("contact masks must be built-in integers from 0 to 3")
    if type(start) is not str or start not in SLOTS:
        raise ValueError("start must be L, X or Y")
    if type(forwarding) is not bool or type(hold) is not bool:
        raise ValueError("forwarding and hold must be bools")
    if type(delay) is not int or delay < 0:
        raise ValueError("delay must be a nonnegative built-in integer")
    seen = {start: 0}
    rows = [set(seen)]
    for tick, mask in enumerate(masks):
        next_seen = dict(seen) if hold else {}
        for left, right, bit in (("L", "X", 1), ("X", "Y", 2)):
            if left not in seen or not mask & bit:
                continue
            if left == "X" and (not forwarding or tick - seen[left] < delay):
                continue
            next_seen.setdefault(right, tick + 1)
        seen = next_seen
        rows.append(set(seen))
    return rows


def first_reachability_difference(left, right, sensor):
    """Find the first difference in sensor reachability of equal-length finite traces."""
    left, right = tuple(left), tuple(right)
    if any(not isinstance(row, (set, frozenset)) for row in left + right):
        raise ValueError("rows must be given as sets")
    if len(left) != len(right):
        raise ValueError("traces must have equal lengths")
    return next((i for i, (a, b) in enumerate(zip(left, right))
                 if (sensor in a) != (sensor in b)), None)


def first_difference(left, right, sensor):
    """Compatibility name for first_reachability_difference()."""
    return first_reachability_difference(left, right, sensor)


def observation_histories(masks, *, start="L", forwarding=True, policy="forced"):
    """Return all exact Y-bit histories of one initially located pulse.

    Masks and the X rule stay as declared throughout this finite experiment.
    Initial X/Y memory is empty except for the injected pulse at start.
    Every bit is read exactly and is available at its indexed tick.
    An open permitted contact is crossed in one tick, without X processing delay.
    Forced transmission has one deterministic outcome whenever it is enabled.
    may_wait and may_refuse add unobserved execution outcomes, not chosen
    operator actions. Refusal loses the pulse and is absorbing. Reaching Y
    retains the pulse there. These policies are separate execution contracts.
    """
    masks = tuple(masks)
    if type(start) is not str or start not in SLOTS:
        raise ValueError("start must be L, X or Y")
    if type(forwarding) is not bool:
        raise ValueError("forwarding must be a bool")
    if type(policy) is not str or policy not in ("forced", "may_wait", "may_refuse"):
        raise ValueError("unknown transmission policy")
    if any(type(mask) is not int or not 0 <= mask <= 3 for mask in masks):
        raise ValueError("contact masks must be built-in integers from 0 to 3")
    states = {(start, (int(start == "Y"),))}
    for mask in masks:
        following = set()
        for position, record in states:
            target = None
            if position == "L" and mask & 1:
                target = "X"
            elif position == "X" and forwarding and mask & 2:
                target = "Y"
            destinations = {position} if target is None else {target}
            if target is not None and policy == "may_wait":
                destinations.add(position)
            if target is not None and policy == "may_refuse":
                destinations.add(None)
            for destination in destinations:
                following.add((destination, record + (int(destination == "Y"),)))
        states = following
    return frozenset(record for position, record in states)


def first_diagnostic_tick(left, right):
    """Find the first tick at which two nonempty languages of observed histories have disjoint prefixes.

    All histories must have one common length; None means the prefixes never separate.
    """
    left, right = tuple(map(tuple, left)), tuple(map(tuple, right))
    if not left or not right:
        raise ValueError("diagnosis requires two nonempty history languages")
    lengths = {len(record) for record in left + right}
    if len(lengths) != 1:
        raise ValueError("observed histories must have equal lengths")
    for tick in range(next(iter(lengths))):
        left_prefixes = {record[:tick + 1] for record in left}
        right_prefixes = {record[:tick + 1] for record in right}
        if not left_prefixes & right_prefixes:
            return tick
    return None


def slide_search(cells):
    physical = {(a, b) for a, b in product(range(len(cells)), repeat=2)
                if sum(abs(x-y) for x, y in zip(cells[a], cells[b])) == 1}
    initial = (0, 1)
    queue, previous = deque([initial]), {initial: None}
    while queue:
        here = queue.popleft()
        for side, (src, blocked) in enumerate((here, here[::-1])):
            for begin, end in sorted(physical):
                if begin != src or end == blocked:
                    continue
                nxt = (end, blocked) if side == 0 else (blocked, end)
                if nxt not in previous:
                    previous[nxt] = here
                    queue.append(nxt)
    here = (1, 0)
    if here not in previous:
        return None, len(previous)
    path = [here]
    while previous[here] is not None:
        here = previous[here]
        path.append(here)
    return list(reversed(path)), len(previous)


def smt_slide(cells, horizon):
    """Independent constraint encoding with idle padding, so horizon means at most."""
    allowed = [(i, j) for i, j in product(range(len(cells)), repeat=2)
               if abs(cells[i][0]-cells[j][0]) + abs(cells[i][1]-cells[j][1]) == 1]
    lines = ["(set-logic QF_LIA)"]
    for t in range(horizon+1):
        for label in ("a", "b"):
            lines.append(f"(declare-const {label}{t} Int)")
            lines.append(f"(assert (and (<= 0 {label}{t}) (< {label}{t} {len(cells)})))")
        lines.append(f"(assert (distinct a{t} b{t}))")
    lines += ["(assert (= a0 0))", "(assert (= b0 1))",
              f"(assert (= a{horizon} 1))", f"(assert (= b{horizon} 0))"]
    for t in range(horizon):
        choices = [f"(and (= a{t} a{t+1}) (= b{t} b{t+1}))"]
        for v, w in allowed:
            choices += [
                f"(and (= a{t} {v}) (= a{t+1} {w}) (= b{t} b{t+1}))",
                f"(and (= b{t} {v}) (= b{t+1} {w}) (= a{t} a{t+1}))",
            ]
        lines.append("(assert (or " + " ".join(choices) + "))")
    return "\n".join(lines + ["(check-sat)", ""])


def smt_queries():
    lines = ["(set-logic QF_UF)"]
    for atom in ("l0", "r0", "l1", "r1", "x0", "x1", "y0", "y1", "y2"):
        lines.append(f"(declare-const {atom} Bool)")
    lines += ["(assert (not x0))", "(assert (not y0))", "(assert (= x1 (or x0 l0)))",
              "(assert (= y1 (or y0 (and x0 r0))))",
              "(assert (= y2 (or y1 (and x1 r1))))"]
    expected = []
    for first, second in SCHEDULES:
        lines.append("(push 1)")
        for atom, on in (("l0", first & 1), ("r0", first & 2),
                         ("l1", second & 1), ("r1", second & 2)):
            lines.append(f"(assert {atom})" if on else f"(assert (not {atom}))")
        lines += ["(assert y2)", "(check-sat)", "(pop 1)"]
        expected.append("sat" if "Y" in trace((first, second))[-1] else "unsat")
    return "\n".join(lines) + "\n", expected


def reachable(edges, source):
    """Find the vertices reachable from source. The finite edge iterable is read once."""
    adjacency = {}
    for start, end in edges:
        adjacency.setdefault(start, set()).add(end)
    reached = {source}
    frontier = {source}
    while frontier:
        frontier = {end for start in frontier for end in adjacency.get(start, ())} - reached
        reached.update(frontier)
    return reached


def port_edges(contacts, forwarding):
    """Expand typed contacts and explicit inlet-to-outlet forwarding.

    A contact (a, b, family) links a departure at a to an arrival at b.
    Forwarding (cell, inlet, outlet) is a separate internal edge. Equal
    family names never identify arrival and departure vertices.
    """
    edges = [((a, family, "out"), (b, family, "in"))
             for a, b, family in contacts]
    edges.extend(((cell, inlet, "in"), (cell, outlet, "out"))
                 for cell, inlet, outlet in forwarding)
    return edges


def reachability_onsets(rows, sensor="Y"):
    """Count absent-to-present changes of possible membership, not executed crossings."""
    rows = tuple(rows)
    if any(not isinstance(row, (set, frozenset)) for row in rows):
        raise ValueError("rows must be given as sets")
    return sum(sensor not in old and sensor in new for old, new in zip(rows, rows[1:]))


def graph_controls(compare):
    # Contact families and mode union: "Flash of Complementary Faces" in the companion paper.
    blue = list(zip(("s", "blue.in", "blue.out"), ("blue.in", "blue.out", "z")))
    amber = list(zip(("s", "amber.in", "amber.out"), ("amber.in", "amber.out", "z")))
    open_blue = set(blue)
    cut_blue = open_blue - {blue[-1]}
    open_amber = set(amber)
    blocked_amber = open_amber - {amber[1]}
    compare(
        "family_restriction_and_bypass",
        ["z" in reachable(edges, "s") for edges in (
            open_blue, cut_blue, cut_blue | open_amber, cut_blue | blocked_amber,
        )],
        [True, False, True, False],
    )
    chain = (("a", "b"), ("b", "c"), ("c", "a"), ("other", "z"))
    compare("reachable_one_pass_edges",
            [sorted(reachable(edges, "a")) for edges in (list(chain), iter(chain))],
            [["a", "b", "c"], ["a", "b", "c"]])
    first_mode, second_mode = {("u", "v")}, {("v", "w")}
    compare(
        "persistent_modes_and_their_union",
        ["w" in reachable(edges, "u") for edges in (
            first_mode, second_mode, first_mode | second_mode,
        )],
        [False, False, True],
    )

    # A,B are the bottom row; C,D are the top row. Contacts are directed.
    square = (("A", "B", "h"), ("A", "C", "v"),
              ("B", "D", "v"), ("C", "D", "h"))
    terminals = (("A", "source", "h"), ("A", "source", "v"),
                 ("D", "h", "target"), ("D", "v", "target"))
    source, target = ("A", "source", "in"), ("D", "target", "out")
    turn_c, turn_b = (("C", "v", "h"),), (("B", "h", "v"),)

    def square_reaches(contacts, turns, families=("h", "v")):
        selected = set(families) | {"source", "target"}
        contacts = (edge for edge in contacts if edge[2] in families)
        forwarding = (link for link in terminals + tuple(turns)
                      if link[1] in selected and link[2] in selected)
        return target in reachable(port_edges(contacts, forwarding), source)

    compare("typed_square_complementary_route",
            [square_reaches(square, turn_c, families) for families in
             (("h", "v"), ("h",), ("v",))], [True, False, False])
    compare("typed_square_C_route_requires_C_forwarding",
            [square_reaches(square, turns) for turns in
             (turn_c, (), (("C", "h", "v"),), (("C", "v", "v"),))],
            [True, False, False, False])
    without_ac = tuple(edge for edge in square if edge != ("A", "C", "v"))
    without_cd = tuple(edge for edge in square if edge != ("C", "D", "h"))
    wrong_cd = without_cd + (("C", "D", "v"),)
    compare("typed_square_C_route_requires_both_contacts",
            [square_reaches(contacts, turn_c) for contacts in
             (without_ac, without_cd, wrong_cd)], [False, False, False])
    without_bd = tuple(edge for edge in square if edge != ("B", "D", "v"))
    compare("typed_square_direct_route_and_block",
            [square_reaches(contacts, turn_b) for contacts in (square, without_bd)],
            [True, False])


def diagnostic_controls(compare):
    # The readings here are actual bit histories under specified execution contracts.
    force_l = [observation_histories((3, 3), forwarding=rule) for rule in (True, False)]
    force_x = [observation_histories((3,), start="X", forwarding=rule) for rule in (True, False)]
    wait = [observation_histories((3, 3), forwarding=rule, policy="may_wait") for rule in (True, False)]
    refusal = [observation_histories((3, 3), forwarding=rule, policy="may_refuse") for rule in (True, False)]
    compare("forced_L_observed_histories", [sorted(rows) for rows in force_l],
            [[(0, 0, 1)], [(0, 0, 0)]])
    compare("forced_X_observed_histories", [sorted(rows) for rows in force_x],
            [[(0, 1)], [(0, 0)]])
    compare("forced_first_diagnostic_ticks",
            [first_diagnostic_tick(*pair) for pair in (force_l, force_x)], [2, 1])
    compare("forced_closed_contact_history",
            [sorted(observation_histories(masks)) for masks in ((2, 1), (3, 3))],
            [[(0, 0, 0)], [(0, 0, 1)]])
    compare("allowed_wait_shares_zero_record", (0, 0, 0) in (wait[0] & wait[1]), True)
    compare("allowed_refusal_shares_zero_record", (0, 0, 0) in (refusal[0] & refusal[1]), True)
    compare("reachability_difference_is_not_guaranteed_diagnosis",
            [first_reachability_difference(trace((3, 3)), trace((3, 3), forwarding=False), "Y"),
             first_diagnostic_tick(*wait), first_diagnostic_tick(*refusal)], [2, None, None])
    compare("positive_optional_record_excludes_holder",
            [(sorted(record for record in rows[0] if any(record)),
              sorted(record for record in rows[0] & rows[1] if any(record)))
             for rows in (wait, refusal)],
            [([(0, 0, 1)], []), ([(0, 0, 1)], [])])
    bypass = [observation_histories((3,), start="Y", forwarding=rule) for rule in (True, False)]
    compare("bypassing_rule_has_same_observed_history", [sorted(rows) for rows in bypass],
            [[(1, 1)], [(1, 1)]])
    legacy_left, legacy_right = trace((3, 3)), trace((3, 3), forwarding=False)
    try:
        first_difference([set()], [set(), {"Y"}], "Y")
    except ValueError as error:
        legacy_error = str(error)
    else:
        legacy_error = "unequal lengths accepted"
    compare("legacy_first_difference_compatibility",
            [first_difference(legacy_left, legacy_right, "Y"),
             first_difference(left=iter(legacy_left), right=iter(legacy_right), sensor="Y"), legacy_error],
            [2, 2, "traces must have equal lengths"])


def checks(engines):
    outcomes = []

    def compare(name, got, want):
        outcomes.append({"check": name, "actual": got, "expected": want, "pass": got == want})

    graph_controls(compare)

    # These worlds have identical matching addresses. Active contacts vary independently.
    def targets(worlds_with_record):
        return sorted({int("Y" in trace((m, m), forwarding=f)[-1]) for m, f in worlds_with_record})

    compare("matching_faces_need_active_contact", targets([(1, True), (3, True)]), [0, 1])
    compare("active_contact_map_needs_internal_rule", targets([(3, False), (3, True)]), [0, 1])
    compare("complete_snapshot_and_forwarding", targets([(3, True)]), [1])
    compare("partial_XY_unknown", targets([(m, True) for m in (1, 3)]), [0, 1])
    compare("covered_XY_absence", targets([(1, True)]), [0])
    joints = ((("A","B"),("C","D")), (("A","C"),("B","D")))
    cell_records, contact_records = {}, {}
    for family in joints:
        lit = tuple(sorted({cell for contact in family for cell in contact}))
        options = {target for source,target in family if source == "A"}
        cell_records.setdefault(lit, []).append(options)
        contact_records.setdefault(family, []).append(options)
    compare("cells_do_not_determine_shared_move",
            [sorted(set.intersection(*options)) for options in cell_records.values()], [[]])
    compare("active_contacts_determine_move",
            [sorted(set.intersection(*options)) for options in contact_records.values()], [["B"],["C"]])
    def jointly_permitted(contacts):
        return len({port for port,_ in contacts}) == len(contacts)
    compare("single_use_port_contention",
            [jointly_permitted(contacts) for contacts in (
                [("p","B")], [("p","C")], [("p","B"),("p","C")], [("p","B"),("q","C")])],
            [True,True,False,True])

    actual = {pair for pair in SCHEDULES if "Y" in trace(pair)[-1]}
    union = {pair for pair in SCHEDULES if pair[0] | pair[1] == 3}
    single_snapshot = {pair for pair in SCHEDULES if 3 in pair}
    compare("timed_schedules_successes", len(actual), 4)
    compare("schedule_population", (len(SCHEDULES), set(SCHEDULES) == {(first, second) for first in range(4) for second in range(4)}), (16, True))
    compare("timed_schedules_oracle", sorted(actual),
            sorted(pair for pair in product(range(4), repeat=2) if pair[0] & 1 and pair[1] & 2))
    compare("union_false_positives", len(union-actual), 5)
    compare("timed_bridge_absent_in_each_snapshot", sorted(actual-single_snapshot), [(1, 2)])
    compare("same_union_opposite_arrival", [(v in actual, v in union) for v in ((1, 2), (2, 1))],
            [(True, True), (False, True)])
    compare("persistent_mode_vs_change", [(v in actual, v in union) for v in ((1, 1), (2, 2), (1, 2))],
            [(False, False), (False, False), (True, True)])

    ticks = (3, 3, 3, 3)
    compare("first_difference_L", first_reachability_difference(trace(ticks), trace(ticks, forwarding=False), "Y"), 2)
    compare("first_difference_X", first_reachability_difference(trace(ticks, start="X"),
            trace(ticks, start="X", forwarding=False), "Y"), 1)
    compare("one_tick_processing_delay_L", first_reachability_difference(trace(ticks, delay=1),
            trace(ticks, forwarding=False), "Y"), 3)
    compare("one_tick_processing_delay_X", first_reachability_difference(trace(ticks, start="X", delay=1),
            trace(ticks, start="X", forwarding=False), "Y"), 2)
    compare("probe_bypassing_X_rule_shows_no_reachability_difference", first_reachability_difference(
            trace(ticks, start="Y", forwarding=True), trace(ticks, start="Y", forwarding=False), "Y"), None)
    compare("immediate_transfer_without_waiting", "Y" in trace((1, 2), hold=False)[-1], True)
    compare("no_retention_during_a_gap", "Y" in trace((1, 0, 2), hold=False)[-1], False)
    compare("retention_during_a_gap", "Y" in trace((1, 0, 2), hold=True)[-1], True)

    # A one-step completion contract. A refusal is compatible with choosing try.
    try_outcomes = ((True,), (True, False), ())
    compare("possible_vs_guaranteed_or_blocked",
            [(any(row), bool(row) and all(row)) for row in try_outcomes],
            [(True, True), (True, False), (False, False)])

    move_results = {}
    for name, expect in (("square", 4), ("T", 6), ("line", None)):
        path, reached = slide_search(BOARDS[name])
        compare(f"{name}_minimum_slides", None if path is None else len(path)-1, expect)
        move_results[name] = {"path": path, "reachable_configurations": reached}
    routed = trace((3,3,0,0,0))
    carried = trace((1,0,0,0,0),forwarding=False)
    path = move_results["square"]["path"]
    compare("reachability_onset_counts_and_L_in_every_row",
            [reachability_onsets([set(), {"Y"}, {"Y"}, set(), {"Y"}]),
             reachability_onsets([{"Y"}, {"Y"}]), reachability_onsets([]),
             reachability_onsets([set()]), reachability_onsets(routed),
             all("L" in row for row in routed)], [2, 0, 0, 0, 1, True])
    def read_after_moves(clear, route=None):
        """Possible endpoint reading under a slide route and memory rule; None without a path.

        Tile 0 starts in cell 0, the slot of X, and tile 1 in cell 1, the slot of Y;
        the sensor of Y reads the tile in cell 1. The route defaults to the square path.
        """
        route = path if route is None else route
        if route is None:
            return None
        memory = "X" in carried[1]
        for old,new in zip(route,route[1:]):
            if clear and old[0] != new[0]:
                memory = False
        return memory and route[-1][0] == 1

    compare("same_Y_readout_reachability_and_carriage",
            [("Y" in routed[-1], reachability_onsets(routed)), (read_after_moves(False), reachability_onsets(carried))],
            [(True, 1), (True, 0)])
    compare("cleared_memory_after_same_slide_path", read_after_moves(True), False)
    compare("carriage_needs_tile_at_sensor",
            None if path is None else read_after_moves(False, route=path[:1]), False)

    def refuses_masks(masks):
        try:
            trace(masks)
        except ValueError:
            return True
        except TypeError:
            return "TypeError"
        return False
    compare("trace_rejects_masks_outside_domain",
            [refuses_masks(masks) for masks in ((4,), (-1,), (True,), (1.0,), (3, 3))],
            [True, True, True, True, False])

    def refuses(call):
        try:
            call()
        except ValueError:
            return True
        except TypeError:
            return "TypeError"
        return False

    class AnyName(str):
        """A string that claims equality with every value."""
        def __eq__(self, other):
            return True
        __hash__ = str.__hash__

    compare("trace_rejects_arguments_outside_domain",
            [refuses(lambda: trace((3,), start="Z")), refuses(lambda: trace((3,), start=AnyName("Z"))),
             refuses(lambda: trace((3,), forwarding=1)),
             refuses(lambda: trace((3,), hold="yes")), refuses(lambda: trace((3,), delay=-1)),
             refuses(lambda: trace((3,), delay=True)), refuses(lambda: trace((3,)))],
            [True, True, True, True, True, True, False])
    compare("onset_rows_are_sets",
            [refuses(lambda: reachability_onsets(["", "Y"])),
             refuses(lambda: first_reachability_difference(["Y"], [""], "Y")),
             reachability_onsets([set(), {"Y"}])],
            [True, True, 1])
    compare("observation_rejects_names_claiming_equality",
            [refuses(lambda: observation_histories((), start=AnyName("Z"))),
             refuses(lambda: observation_histories((3,), policy=AnyName("sometimes"))),
             refuses(lambda: observation_histories((3,)))],
            [True, True, False])

    diagnostic_controls(compare)

    query, expected = smt_queries()
    for name, engine in engines.items():
        exec_queries = execute(engine, query).split()
        compare(f"{name}_ordered_schedules", exec_queries, expected)
        for layout, limit, expect in (("square", 3, "unsat"), ("square", 4, "sat"),
                                      ("T", 5, "unsat"), ("T", 6, "sat"), ("line", 11, "unsat")):
            fact = "exchange" if expect == "sat" else "no_exchange"
            compare(f"{name}_{layout}_{fact}_within_{limit}",
                    execute(engine, smt_slide(BOARDS[layout], limit)).strip(), expect)
    return outcomes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--z3", default="z3", metavar="EXECUTABLE",
                        help="Z3 executable name or path (default: z3 on PATH)")
    parser.add_argument("--cvc5", default="cvc5", metavar="EXECUTABLE",
                        help="cvc5 executable name or path (default: cvc5 on PATH)")
    args = parser.parse_args()
    engines = {}
    for name, executable, flags in (
        ("z3", args.z3, ("-in", "-smt2")),
        ("cvc5", args.cvc5, ("--lang=smt2", "--incremental")),
    ):
        resolved = shutil.which(executable)
        if resolved is None:
            parser.error(f"{name} executable not found: {executable}")
        engines[name] = [resolved, *flags]

    try:
        outcomes = checks(engines)
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        print(f"Solver execution failed: {error}", file=sys.stderr)
        return 2
    for result in outcomes:
        tag = "PASS" if result["pass"] else "FAIL"
        print(f'{tag} {result["check"]}')
        if not result["pass"]:
            print(f'  expected {result["expected"]!r}, got {result["actual"]!r}')
    passed = sum(result["pass"] for result in outcomes)
    print(f"{passed}/{len(outcomes)} checks passed")
    return int(passed != len(outcomes))


if __name__ == "__main__":
    sys.exit(main())
