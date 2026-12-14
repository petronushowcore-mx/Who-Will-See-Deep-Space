"""Verify the finite calibration, read-budget and hidden-loss examples."""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from typing import Optional


BITS = (0, 1)
PORTS = ("L", "R")
WIRINGS = tuple(product(PORTS, repeat=2))
EPISODES = tuple(product(BITS, repeat=3))


def _is_bit(value):
    return type(value) is int and value in BITS


def _is_wiring(value):
    return type(value) is tuple and all(type(port) is str for port in value) and value in WIRINGS


@dataclass(frozen=True)
class PulseReply:
    version: int
    colour: int
    at_left: Optional[int]


def compatible(version, replies):
    """Return the wirings consistent with the whole batch of replies.

    The batch yields no candidates when the requested version is not a built-in
    integer, or when any entry is not a PulseReply, carries a version that is not
    a built-in integer or differs from the requested one, a colour that is not a
    built-in 0 or 1, or a reading at_left that is None (no reading) or not a
    built-in 0 or 1. A reply left out of the batch can leave more than one.
    """
    replies = tuple(replies)
    if type(version) is not int:
        return ()
    return tuple(
        candidate for candidate in WIRINGS
        if all(
            isinstance(reply, PulseReply)
            and type(reply.version) is int
            and reply.version == version
            and _is_bit(reply.colour)
            and _is_bit(reply.at_left)
            and int(candidate[reply.colour] == "L") == reply.at_left
            for reply in replies
        )
    )


@dataclass(frozen=True)
class Beacon:
    version: int
    ports: tuple

    def __post_init__(self):
        if type(self.version) is not int:
            raise ValueError("version must be a built-in integer")
        if not _is_wiring(self.ports):
            raise ValueError("ports must be one of the four declared wirings")

    def read(self, version, colour, observe):
        if type(version) is not int:
            raise ValueError("version must be a built-in integer")
        if version != self.version:
            raise ValueError("calibration version changed")
        if not _is_bit(colour):
            raise ValueError("colour must be the built-in integer 0 or 1")
        return observe(self.ports[colour])


def learn(version, replies):
    """Return a beacon only when the evidence determines a unique wiring.

    None withholds a beacon on inconsistent, unusable, or incomplete evidence.
    """
    candidates = compatible(version, replies)
    if len(candidates) == 1:
        return Beacon(version, candidates[0])
    return None


class Journal:
    """Charge each read or probe pulse to its own resource."""

    def __init__(self, reads_per_tick=1):
        self.reads_per_tick = reads_per_tick
        self.reads_at = Counter()
        self.events = []

    def sensor(self, tick, active, payload):
        def observe(port):
            if self.reads_at[tick] >= self.reads_per_tick:
                raise ValueError("read window exceeded")
            self.reads_at[tick] += 1
            self.events.append((tick, "read", port))
            return payload if port == active else 0
        return observe

    def cost(self):
        counts = Counter(kind for _, kind, _ in self.events)
        return counts["read"], counts["pulse"]


def train(log, wiring, start, version):
    replies = []
    for colour in BITS:
        tick = start + colour
        log.events.append((tick, "pulse", colour))
        bit = log.sensor(tick, wiring[colour], 1)("L")
        replies.append(PulseReply(version, colour, bit))
    return learn(version, replies)


def navigate(beacon, version, colour, first, second):
    bit = beacon.read(version, colour, first)
    if not _is_bit(bit):
        raise ValueError("working bit must be the built-in integer 0 or 1")
    reading = second(PORTS[bit])
    if not _is_bit(reading):
        raise ValueError("terminal reading must be the built-in integer 0 or 1")
    return bit, reading


def _working_observers(log, wiring, values, start):
    if not _is_wiring(wiring):
        raise ValueError("wiring must be one of the four declared wirings")
    if type(start) is not int or start < 0:
        raise ValueError("start must be a nonnegative built-in integer tick")
    colour, bit, terminal = values
    if not all(_is_bit(value) for value in (colour, bit, terminal)):
        raise ValueError("episode values must be the built-in integers 0 or 1")
    first = log.sensor(start + 2, wiring[colour], bit)
    second = log.sensor(start + 3, PORTS[bit], terminal)
    return colour, first, second


def episode(log, wiring, values, start, version, beacon=None):
    """The fixture knows the hidden values. The controller receives reads."""
    colour, first, second = _working_observers(log, wiring, values, start)
    if beacon is None:
        bit_read = first("L") | first("R")
        return bit_read, second(PORTS[bit_read])
    return navigate(beacon, version, colour, first, second)


def require(condition, label):
    if not condition:
        raise AssertionError(label)


def verify_bit_inputs():
    replies = (PulseReply(0, 0, 1), PulseReply(0, 1, 0))
    beacon = learn(0, replies)
    require(beacon == Beacon(0, ("L", "R")), "BIT_INPUT_CONTROL_CALIBRATION")
    require(
        [beacon.read(0, colour, str) for colour in BITS] == ["L", "R"],
        "BIT_INPUT_CONTROL_READ",
    )

    invalid_bits = (-1, -2, 2, 0.0, 1.0, False, True, None)
    for value in invalid_bits:
        malformed = (PulseReply(0, value, 1), replies[1])
        try:
            candidates = compatible(0, malformed)
        except (TypeError, IndexError) as error:
            raise AssertionError("INVALID_CALIBRATION_COLOUR") from error
        require(candidates == (), "INVALID_CALIBRATION_COLOUR")

        malformed = (PulseReply(0, 0, value), replies[1])
        require(compatible(0, malformed) == (), "INVALID_CALIBRATION_REPLY_BIT")

        observed = []
        try:
            beacon.read(0, value, observed.append)
        except ValueError as error:
            require(str(error) == "colour must be the built-in integer 0 or 1", "INVALID_WORKING_COLOUR")
        except (TypeError, IndexError) as error:
            raise AssertionError("INVALID_WORKING_COLOUR") from error
        else:
            raise AssertionError("INVALID_WORKING_COLOUR")
        require(not observed, "INVALID_WORKING_COLOUR")

        selected = []
        try:
            navigate(beacon, 0, 0, lambda port, value=value: value, selected.append)
        except ValueError as error:
            require(str(error) == "working bit must be the built-in integer 0 or 1", "INVALID_WORKING_BIT")
        except (TypeError, IndexError) as error:
            raise AssertionError("INVALID_WORKING_BIT") from error
        else:
            raise AssertionError("INVALID_WORKING_BIT")
        require(not selected, "INVALID_WORKING_BIT")

    print("PASS bit inputs: both built-in integer colours work; malformed calibration fields yield no wiring; a malformed working colour is refused before any read, and a malformed working bit before the terminal channel is selected")


def verify_calibration():
    recovered = fixed_left_errors = 0
    visited = set()
    for wiring in WIRINGS:
        replies = tuple(PulseReply(0, c, int(wiring[c] == "L")) for c in BITS)
        log = Journal()
        beacon = train(log, wiring, 0, 0)
        require(beacon == Beacon(0, wiring) and log.cost() == (2, 2), "CALIBRATION")
        require(learn(0, reversed(replies)) == beacon, "CALIBRATION_ORDER")
        require(len(compatible(0, replies[:1])) == 2, "PARTIAL_COLOUR")
        require(learn(0, replies[:1]) is None, "NO_BEACON_ON_AMBIGUITY")
        require(learn(0, (PulseReply(0, 0, None), replies[1])) is None, "MISSING_REPLY")
        require(learn(1, replies) is None, "STALE_CALIBRATION")
        before = log.cost()
        try:
            episode(log, wiring, (0, 1, 1), 4, 1, beacon)
        except ValueError as error:
            require(str(error) == "calibration version changed", "STALE_CALIBRATION")
        else:
            raise AssertionError("STALE_CALIBRATION")
        require(log.cost() == before, "STALE_CHARGE")
        for values in EPISODES:
            colour, bit, terminal = values
            fresh = Journal()
            result = episode(fresh, wiring, iter(values), 0, 0, beacon)
            expected_port = "L" if bit == 0 else "R"
            require(fresh.events[-1:] == [(3, "read", expected_port)], "TERMINAL_READ_EVENT")
            require(result == values[1:] and fresh.cost() == (2, 0), "RECOVER_TWO_BITS")
            recovered += 1
            visited.add((wiring, tuple(values)))

            fixed = Journal()
            _, fixed_first, fixed_second = _working_observers(fixed, wiring, values, 0)
            fixed_bit = beacon.read(0, colour, fixed_first)
            fixed_z = fixed_second("L")
            require(fixed_bit == bit and fixed.cost() == (2, 0), "FIXED_LEFT_REFERENCE")
            fixed_left_errors += fixed_z != terminal
    declared = {((left, right), (colour, bit, terminal))
                for left in ("L", "R") for right in ("L", "R")
                for colour in (0, 1) for bit in (0, 1) for terminal in (0, 1)}
    require(visited == declared, "DISTINCT_CASES")
    require((recovered, fixed_left_errors) == (32, 8), "FIXED_LEFT_CONTROL")
    print(f"PASS calibration: {recovered}/32 recoveries over {len(visited)} distinct cases; {fixed_left_errors}/32 fixed-left errors")


def strategy_costs(episodes, version_starts):
    """Compare three fixed protocols over a finite sequence of episodes.

    Version starts are integer episode indices. A nonempty run starts at zero.
    """
    episodes = tuple(tuple(values) for values in episodes)
    starts = set()
    for index in version_starts:
        if not isinstance(index, int) or isinstance(index, bool):
            raise TypeError("version starts must be integer episode indices")
        if not 0 <= index < len(episodes):
            raise ValueError("version start outside the episode sequence")
        starts.add(index)
    if episodes and 0 not in starts:
        raise ValueError("a nonempty run must start a version at episode 0")

    learned, direct, repeated = Journal(), Journal(2), Journal()
    # Reserve two probe ticks and two working ticks per episode in this fixture.
    for index, values in enumerate(episodes):
        start = 4 * index
        if index in starts:
            version = index
            wiring = WIRINGS[version % len(WIRINGS)]
            beacon = train(learned, wiring, start, version)
        fresh = train(repeated, wiring, start, version)
        for log, table in ((learned, beacon), (direct, None), (repeated, fresh)):
            require(episode(log, wiring, values, start, version, table) == values[1:], "BUDGET_OUTPUTS")
    return learned.cost(), direct.cost(), repeated.cost()


def verify_iterables():
    observations = [PulseReply(0, 0, 1), PulseReply(0, 1, 1)]
    calibrations = (
        (observations, (("L", "L"),)),
        (observations[:1], (("L", "L"), ("L", "R"))),
        (observations[:1] + [PulseReply(0, 0, 0)], ()),
    )
    for replies, expected in calibrations:
        require(compatible(0, replies) == expected, "COMPATIBLE_REPLIES_LIST")
        stream = (reply for reply in replies)
        require(compatible(0, stream) == expected, "COMPATIBLE_REPLIES_ITERABLE")

    episodes = EPISODES[:3]
    starts = [0, 2]
    expected = ((10, 4), (9, 0), (12, 6))
    require(strategy_costs(episodes, starts) == expected, "VERSION_STARTS_LIST")
    stream = (index for index in starts)
    require(strategy_costs(episodes, stream) == expected, "VERSION_STARTS_ITERABLE")
    try:
        as_lists = strategy_costs([list(values) for values in episodes], starts) == expected
    except AssertionError:
        as_lists = False
    require(as_lists, "EPISODES_AS_LISTS")
    absent = (None, PulseReply(0, 1, 0))
    try:
        absent_rejected = compatible(0, absent) == () and learn(0, absent) is None
    except AttributeError:
        absent_rejected = False
    require(absent_rejected, "ABSENT_REPLY_OBJECT")


def verify_budgets():
    examples = tuple(EPISODES[index % len(EPISODES)] for index in range(10))
    reported = {}
    for n in range(1, len(examples) + 1):
        for k in range(1, n + 1):
            # Each selected start opens a non-empty interval of one version.
            learned, direct, repeated = strategy_costs(examples[:n], range(k))
            require(
                (learned, direct, repeated) == ((2*n + 2*k, 2*k), (3*n, 0), (4*n, 2*n)),
                "RESOURCE_COST",
            )
            # DIRECT_SAVING and REPEATED_SAVING follow from RESOURCE_COST by algebra and cannot redden first;
            # they are kept to state the saving formulas of the paper.
            for a, d in ((1, 1), (2, 0), (3, 5)):
                saving = a*(direct[0] - learned[0]) + d*(direct[1] - learned[1])
                require(saving == a*(n - 2*k) - 2*k*d, "DIRECT_SAVING")
            separate = tuple(x - y for x, y in zip(repeated, learned))
            require(separate == (2*(n-k), 2*(n-k)), "REPEATED_SAVING")
            if n == len(examples) and k in (1, 2):
                reported[k] = (sum(direct), sum(learned), separate)
    for k in (1, 2):
        direct_cost, reuse_cost, separate = reported[k]
        print(f"PASS read budget. At n={len(examples)}, k={k} and unit prices, direct costs {direct_cost} and "
              f"reuse costs {reuse_cost}. Reuse saves {separate} against recalibrating every episode.")


def balance_rate(unrecorded, error0=0, error1=0):
    """Evaluate the standalone balance illustration; unrecorded is the unrecorded cost U."""
    reported_opening, reported_closing, inflow, charged, duration = 100, 71, 0, 24, 10
    remainder = reported_opening + inflow - charged - reported_closing
    nuisance = unrecorded + error0 - error1
    return Fraction(remainder - nuisance, duration)


def verify_loss():
    rates = {balance_rate(unrecorded_cost) for unrecorded_cost in (0, 3)}
    require(rates == {Fraction(1, 2), Fraction(1, 5)}, "LOSS_RATE_SET")
    require(balance_rate(0, 2, 2) == Fraction(1, 2), "CONSTANT_OFFSET")
    require(balance_rate(0, 2, 0) == Fraction(3, 10), "CHANGED_OFFSET")
    require(balance_rate(0, 0, 2) == Fraction(7, 10), "CLOSING_OFFSET")
    # An arithmetic exhibition of the paper's sentence on peaks, not a check of the loss model.
    profiles = ([Fraction(1, 2)] * 10, [5] + [0] * 9)
    require(
        sum(profiles[0]) == sum(profiles[1]) == 5 and max(profiles[1]) == 10 * max(profiles[0]),
        "LOSS_PEAK",
    )
    print("PASS hidden-loss illustration: attainable rates {1/5, 1/2} in the two-case model; equal averages can have different peaks")


def verify_fixture_inputs():
    replies = (PulseReply(0, 0, 1), PulseReply(0, 1, 0))
    beacon = learn(0, replies)
    require(beacon == Beacon(0, ("L", "R")), "FIXTURE_INPUT_CONTROL")
    for bad, equal in ((0.0, 0), (True, 1), (1.0, 1), ("0", 0)):
        batch = (PulseReply(bad, 0, 1), PulseReply(equal, 1, 0))
        require(compatible(equal, batch) == (), "INVALID_VERSION")
        require(compatible(bad, (PulseReply(equal, 0, 1), PulseReply(equal, 1, 0))) == (), "INVALID_VERSION")
        try:
            beacon.read(bad, 0, str)
        except ValueError as error:
            require(str(error) == "version must be a built-in integer", "INVALID_VERSION")
        else:
            raise AssertionError("INVALID_VERSION")
    for position in range(3):
        for bad in (None, 2, -1, True, 0.0):
            values = [0, 0, 0]
            values[position] = bad
            try:
                strategy_costs([tuple(values)], [0])
            except ValueError as error:
                require(str(error) == "episode values must be the built-in integers 0 or 1", "INVALID_EPISODE_VALUE")
            except (TypeError, IndexError) as error:
                raise AssertionError("INVALID_EPISODE_VALUE") from error
            else:
                raise AssertionError("INVALID_EPISODE_VALUE")

    class ShiftedWiring(tuple):
        """Equal to its stored pair; indexing the first colour returns X."""
        def __getitem__(self, index):
            return "X" if index == 0 else tuple.__getitem__(self, index)

    class AnyName(str):
        """A string that claims equality with every value."""
        def __eq__(self, other):
            return True
        __hash__ = str.__hash__

    for bad in ((0.0, ("L", "R")), (0, ("X", "Y")), (0, ["L", "R"]), (0, ShiftedWiring(("L", "R"))),
                (0, (AnyName("X"), "R"))):
        try:
            Beacon(*bad)
        except ValueError:
            continue
        raise AssertionError("INVALID_BEACON")
    setups = ((("X", "Y"), 0, "wiring must be one of the four declared wirings"),
              (["L", "R"], 0, "wiring must be one of the four declared wirings"),
              (ShiftedWiring(("L", "R")), 0, "wiring must be one of the four declared wirings"),
              ((AnyName("X"), "R"), 0, "wiring must be one of the four declared wirings"),
              (("L", "R"), -1, "start must be a nonnegative built-in integer tick"),
              (("L", "R"), True, "start must be a nonnegative built-in integer tick"))
    for wiring, start, message in setups:
        try:
            episode(Journal(2), wiring, (0, 0, 0), start, 0)
        except ValueError as error:
            require(str(error) == message, "INVALID_EPISODE_SETUP")
        except (TypeError, IndexError, KeyError) as error:
            raise AssertionError("INVALID_EPISODE_SETUP") from error
        else:
            raise AssertionError("INVALID_EPISODE_SETUP")
    # Control for the refusals above: the same call with a declared wiring and tick 0 recovers both bits.
    require(episode(Journal(2), ("L", "R"), (0, 1, 1), 0, 0) == (1, 1), "EPISODE_SETUP_CONTROL")
    addresses = []

    def silent_terminal(port):
        addresses.append(port)
        return None

    try:
        navigate(Beacon(0, ("L", "R")), 0, 0, lambda port: 0, silent_terminal)
    except ValueError as error:
        require(str(error) == "terminal reading must be the built-in integer 0 or 1", "INVALID_TERMINAL_READING")
    else:
        raise AssertionError("INVALID_TERMINAL_READING")
    # The refused reading came from one terminal read at the address the working bit names (L for 0).
    require(addresses == ["L"], "TERMINAL_ADDRESS")
    print("PASS fixture inputs: a calibration or beacon version that is not a built-in integer, an episode value or terminal reading that is not a bit, a beacon wiring or episode wiring outside the four declared wirings or given through a tuple or string subclass, and a negative or Boolean start tick of a working episode are refused")


def main():
    try:
        verify_bit_inputs()
        verify_iterables()
        verify_fixture_inputs()
        verify_calibration()
        verify_budgets()
        verify_loss()
    except AssertionError as error:
        print(f"FAIL {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
