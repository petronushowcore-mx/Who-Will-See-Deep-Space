"""Reproduce the finite early-archive examples using only the standard library."""

from collections import defaultdict
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Mapping, Tuple


MODES = frozenset({
    "correct", "accept_some_record", "check_only_endpoints", "drop_retention", "finish_on_some_history",
    "first_common_action_only", "ignore_closure_permission", "ignore_missing_branch", "ignore_prefix",
    "require_another_move", "skip_prefix_at_horizon", "split_equal_records",
})
OUTCOME_ERROR = "action outcomes must pair a hashable record string with a History"
ACTION_NAME_ERROR = "actions must map action names given as strings to their outcomes"


def _hashable(value):
    try:
        hash(value)
    except TypeError:
        return False
    return True


@dataclass(frozen=True)
class History:
    """Finite history with explicit Boolean premises for the declared checks.

    An empty prefix_checks iterable means there are no applicable checks yet.
    Supply a Boolean result for each check that the model requires.
    """
    delivered: bool = True
    intact: bool = True
    retain_until: int = 0
    closure_allowed: bool = True
    prefix_checks: Tuple[bool, ...] = (True,)
    actions: Mapping[str, Tuple[Tuple[str, "History"], ...]] = field(default_factory=dict)

    def __post_init__(self):
        for name in ("delivered", "intact", "closure_allowed"):
            if type(getattr(self, name)) is not bool:
                raise TypeError(f"{name} must be a bool")
        if type(self.retain_until) is not int:
            raise TypeError("retain_until must be a built-in integer")
        prefix_checks = tuple(self.prefix_checks)
        if any(type(check) is not bool for check in prefix_checks):
            raise TypeError("prefix_checks must contain only bools")
        if not isinstance(self.actions, Mapping) or any(not isinstance(action, str) for action in self.actions):
            raise TypeError(ACTION_NAME_ERROR)
        # Keep a snapshot even when the caller constructed the fixture with lists.
        actions = {}
        for action, outcomes in self.actions.items():
            if isinstance(outcomes, (str, bytes)):
                raise TypeError(OUTCOME_ERROR)
            pairs = []
            try:
                for outcome in outcomes:
                    record, successor = outcome
                    pairs.append((record, successor))
            except (TypeError, ValueError):
                raise TypeError(OUTCOME_ERROR) from None
            if any(not isinstance(record, str) or not _hashable(record) or not isinstance(successor, History)
                   for record, successor in pairs):
                raise TypeError(OUTCOME_ERROR)
            actions[action] = tuple(pairs)
        object.__setattr__(self, "actions", MappingProxyType(actions))
        object.__setattr__(self, "prefix_checks", prefix_checks)

    def complete(self, time, mode):
        return (
            self.delivered
            and self.intact
            and (time >= self.retain_until or mode == "drop_retention")
            and (self.closure_allowed or mode == "ignore_closure_permission")
        )


def viable(time, fibre, horizon=5, mode="correct"):
    """Evaluate the finite game from a nonempty iterable of compatible histories.

    Time and horizon are nonnegative built-in integers with time <= horizon. The histories
    supply the prefix checks, obligations and possible transitions. The evaluator
    treats them as inputs. The alternate modes are for the regression examples.
    """
    for value in (time, horizon):
        if type(value) is not int:
            raise TypeError("time and horizon must be built-in integers")
    if not 0 <= time <= horizon:
        raise ValueError("expected 0 <= time <= horizon")
    if type(mode) is not str or mode not in MODES:
        raise ValueError("unknown evaluation mode")
    fibre = tuple(fibre)
    if not fibre:
        raise ValueError("expected a nonempty fibre")
    if any(not isinstance(history, History) for history in fibre):
        raise TypeError("fibre must contain History instances")

    # Each frame pauses at a child until that child's verdict is available.
    frames = [_evaluate_fibre(time, fibre, horizon, mode)]
    result = None
    while frames:
        try:
            child_time, children = frames[-1].send(result)
        except StopIteration as finished:
            frames.pop()
            result = finished.value
        else:
            frames.append(_evaluate_fibre(child_time, children, horizon, mode))
            result = None
    return result


def _evaluate_fibre(time, fibre, horizon, mode):
    prefixes = [history.prefix_checks for history in fibre]
    if mode == "check_only_endpoints":
        prefixes = [(steps[0], steps[-1]) if steps else () for steps in prefixes]
    skip_prefix = mode == "ignore_prefix" or (
        mode == "skip_prefix_at_horizon" and time == horizon
    )
    if not skip_prefix and not all(all(steps) for steps in prefixes):
        return False

    verdicts = [history.complete(time, mode) for history in fibre]
    finished = any(verdicts) if mode == "finish_on_some_history" else all(verdicts)
    if time == horizon:
        return finished
    if finished and mode != "require_another_move":
        return True

    shared = set.intersection(*(set(history.actions) for history in fibre))
    accept_some_record = mode == "accept_some_record"
    order = [action for action in fibre[0].actions if action in shared]
    if mode != "ignore_missing_branch":
        # A common move has an outcome in every compatible history.
        order = [action for action in order if all(history.actions[action] for history in fibre)]
    if mode == "first_common_action_only":
        order = order[:1]
    for action in order:
        branches = [history.actions[action] for history in fibre]
        by_record = defaultdict(list)
        for outcomes in branches:
            for record, successor in outcomes:
                key = (record, id(successor)) if mode == "split_equal_records" else record
                by_record[key].append(successor)
        for children in by_record.values():
            child_viable = yield time + 1, tuple(children)
            if accept_some_record and child_viable:
                return True
            if not accept_some_record and not child_viable:
                break
        else:
            if not accept_some_record:
                return True
    return False


def scenario_cases():
    done = History()
    failed = History(intact=False)
    retained = History(retain_until=5)
    wait_valid = History(retain_until=5, actions={"wait": (("readable", retained),)})
    one_bad_outcome = History(
        retain_until=5,
        actions={"wait": (("readable", retained), ("lost", failed))},
    )
    status_good = History(actions={"query": (("accepted", done),)})
    status_pending = History(
        delivered=False,
        actions={"query": (("accepted", done),)},
    )
    status_missing = History(delivered=False, actions={"query": ()})
    failed_integrity_pending = History(
        delivered=False, actions={"query": (("accepted", failed),)}
    )
    valid_microsteps = History(prefix_checks=(True, True, True))
    bad_microstep = History(prefix_checks=(True, False, True))
    accepted_after_valid_paths = History(
        delivered=False,
        actions={"send": (("accepted", done), ("accepted", valid_microsteps))},
    )
    accepted_with_hidden_violation = History(
        delivered=False,
        actions={"send": (("accepted", done), ("accepted", bad_microstep))},
    )

    cases = {
        "EARLY_FINISH_NO_ACTION": (3, (done,), True, "require_another_move"),
        "REMAINING_DUTY_NO_ACTION": (4, (retained,), False, "drop_retention"),
        "REMAINING_DUTY_SATISFIED": (4, (wait_valid,), True, None),
        "REMAINING_DUTY_FAILS_ON_ONE_OUTCOME": (
            4, (one_bad_outcome,), False, "accept_some_record"
        ),
        "SAME_RECORD_MIXED_STATUS": (
            4, (done, History(delivered=False)), False, "finish_on_some_history"
        ),
        "COMMON_QUERY_RESOLVES_MIXED_STATUS": (
            4, (status_good, status_pending), True, None
        ),
        "MISSING_SUCCESSOR_IN_ONE_HISTORY": (
            4, (status_good, status_missing), False, "ignore_missing_branch"
        ),
        "SAME_NEW_RECORD_REJECTS_INTEGRITY_FAILURE": (
            4, (status_good, failed_integrity_pending), False, None
        ),
        "EARLY_FINISH_REQUIRES_SAFE_PREFIX": (
            3, (done, bad_microstep), False, "ignore_prefix"
        ),
        "HORIZON_REQUIRES_SAFE_PREFIX": (
            5, (bad_microstep,), False, "skip_prefix_at_horizon"
        ),
        "CLOSURE_REQUIRES_PERMISSION": (
            3, (History(closure_allowed=False),), False, "ignore_closure_permission"
        ),
        "ACCEPTED_RECORD_WITH_VALID_MICROSTEPS": (
            4, (accepted_after_valid_paths,), True, None
        ),
        "ACCEPTED_RECORD_WITH_HIDDEN_MICROSTEP_VIOLATION": (
            4, (accepted_with_hidden_violation,), False, "check_only_endpoints"
        ),
    }
    left_only = History(
        delivered=False, actions={"left": (("accepted", done),)}
    )
    right_only = History(
        delivered=False, actions={"right": (("accepted", done),)}
    )
    same_record = History(
        delivered=False,
        actions={"probe": (("same", left_only), ("same", right_only))},
    )
    distinct_records = History(
        delivered=False,
        actions={
            "probe": (("left-ready", left_only), ("right-ready", right_only))
        },
    )
    cases["SAME_RECORD_NO_COMMON_ACTION"] = (
        3, (same_record,), False, "split_equal_records"
    )
    cases["DISTINCT_RECORDS_ALLOW_ADAPTATION"] = (
        3, (distinct_records,), True, None
    )
    two_ways = History(
        delivered=False,
        actions={"a": (("fails", failed),), "b": (("accepted", done),)},
    )
    cases["SECOND_COMMON_ACTION_SUCCEEDS"] = (
        4, (two_ways,), True, "first_common_action_only"
    )
    return cases


def main():
    class AlwaysDue(int):
        def __le__(self, other):
            return True

    for bad in (True, "5", AlwaysDue(5)):
        try:
            History(retain_until=bad)
        except TypeError:
            continue
        raise SystemExit(f"DEADLINE_TYPE: retain_until={bad!r} of type {type(bad).__name__} accepted")
    print("PASS DEADLINE_TYPE")

    class JumpTick(int):
        def __add__(self, value):
            return int(self) + int(value) + 2

    retained = History(retain_until=6)
    for time, horizon in ((JumpTick(3), 5), (3, JumpTick(5)), (True, 5)):
        try:
            viable(time, (retained,), horizon=horizon)
        except TypeError:
            continue
        raise SystemExit(f"TIME_TYPE: time={time!r} of type {type(time).__name__}, "
                         f"horizon={horizon!r} of type {type(horizon).__name__} accepted")
    try:
        viable(3, (retained,), horizon=5)
    except TypeError as error:
        raise SystemExit(f"TIME_TYPE control: built-in integers were refused: {error}") from None
    print("PASS TIME_TYPE")
    class CaseFolded(str):
        """A record label compared without case; overriding equality leaves it without a hash."""
        def __eq__(self, other):
            if not isinstance(other, str):
                return NotImplemented
            return self.casefold() == other.casefold()

    for bad in ((("pending", None),), (("pending",),), ((["pending"], History()),), "pending",
                ((CaseFolded("accepted"), History()),)):
        try:
            History(actions={"query": bad})
        except Exception as error:
            if type(error) is TypeError and str(error) == OUTCOME_ERROR:
                continue
        raise SystemExit(f"MALFORMED_TRANSITION: outcomes={bad!r} not refused with the outcome error at construction")
    try:
        accepted = History(delivered=False, actions={"query": (("accepted", History()),)})
    except TypeError as error:
        raise SystemExit(f"MALFORMED_TRANSITION control: a plain record string was refused: {error}") from None
    if viable(4, (accepted,)) is not True:
        raise SystemExit("MALFORMED_TRANSITION control: the same transition with a plain record string did not give True")
    pending = History(delivered=False, actions={"query": (("pending", History(delivered=False)),)})
    if viable(4, (pending,)) is not False:
        raise SystemExit("MALFORMED_TRANSITION control: a well-formed pending branch did not give False at the horizon")
    print("PASS MALFORMED_TRANSITION")

    class AnyName(str):
        """A string that claims equality with every value."""
        def __eq__(self, other):
            return True
        def __hash__(self):
            return hash("correct")

    for bad in ("no_such_mode", AnyName("no_such_mode")):
        try:
            viable(0, (History(),), mode=bad)
        except ValueError as error:
            if str(error) == "unknown evaluation mode":
                continue
        raise SystemExit(f"UNKNOWN_MODE: evaluation mode {bad!r} not refused as unknown")
    print("PASS UNKNOWN_MODE")
    branch = (("accepted", History()),)
    for bad in ({1: branch, "send": branch}, ["send"]):
        try:
            History(delivered=False, actions=bad)
        except Exception as error:
            if type(error) is TypeError and str(error) == ACTION_NAME_ERROR:
                continue
        raise SystemExit(f"ACTION_NAME_TYPE: actions={bad!r} not refused with the action-name error at construction")
    if viable(4, (History(delivered=False, actions={"a": branch, "send": branch}),)) is not True:
        raise SystemExit("ACTION_NAME_TYPE control: a history with two string action names did not give True")
    print("PASS ACTION_NAME_TYPE")

    class Unordered(str):
        """An action name whose class refuses ordering comparisons."""
        def __lt__(self, other):
            return NotImplemented

        def __gt__(self, other):
            return NotImplemented

    unordered = History(delivered=False, actions={Unordered("a"): branch, Unordered("send"): branch})
    try:
        unordered_verdict = viable(4, (unordered,))
    except TypeError as error:
        raise SystemExit(f"ACTION_ORDER: evaluation needed an order of action names: {error}") from None
    if unordered_verdict is not True:
        raise SystemExit("ACTION_ORDER: a history with two unordered string action names did not give True")
    print("PASS ACTION_ORDER")
    skipped = History(delivered=False, actions={"a": (), "b": (("accepted", History()),)})
    if viable(4, (skipped,), mode="first_common_action_only") is not True:
        raise SystemExit("FIRST_COMMON_MOVE: the first common move after an action without outcomes did not give True")
    print("PASS FIRST_COMMON_MOVE")
    cases = scenario_cases()
    for name, (time, fibre, expected, mutation) in cases.items():
        result = viable(time, fibre)
        if result != expected:
            raise SystemExit(f"{name}: {result=} expected {expected}")
        if mutation and viable(time, fibre, mode=mutation) == expected:
            raise SystemExit(f"{name}: did not catch {mutation}")
        print(f"PASS {name}")

    mutations = sum(mutation is not None for _, _, _, mutation in cases.values())
    print(f"PASS {len(cases)} scenarios; {mutations} altered rules detected")


if __name__ == "__main__":
    main()
