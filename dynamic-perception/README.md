# Dynamic Perception and Identity Preservation — Companion Programs

![The Dynamics. Rows of dark visors light up from green optical points.](the-dynamics-cover.webp)

This directory contains the English paper and three programs for its finite examples. The companion essay *Who Will See Deep Space?* is cited in the paper. The paper describes IsawIT in its own witness profile.

The archive program takes delivery, integrity, permission to stop and checks on traversed prefixes as model inputs. Its verdicts concern the histories and actions supplied to it.

## Run

To reproduce the recorded checks with the pinned environment in `REPRODUCE.json`, run:

```sh
python3 -B reproduce.py --input reproduction-input.json
```

The runner writes `reproduced.txt` after the three checks and the comparison with the recorded output succeed. An identical second run keeps the existing result.

Use Python 3.9 or later. The configuration program also requires the Z3 and cvc5 command-line solvers. From this directory, run:

```sh
python3 verify_early_finish_20261126.py
python3 verify_face_flash_20261127.py
python3 verify_composite_beacon.py
```

The configuration program finds both solvers on `PATH`. To supply their executable paths explicitly, run:

```sh
python3 verify_face_flash_20261127.py --z3 /path/to/z3 --cvc5 /path/to/cvc5
```

On Windows, use `py -3` in place of `python3` and give Windows executable paths. Each program prints labelled results and exits with status zero on success or one on a failed comparison. The configuration program exits with status two when a solver executable is unavailable or its invocation fails, including a timeout. A solver process that exits successfully but returns an unexpected answer such as `unknown` yields a failed comparison and status one, provided every solver invocation completes. A failed invocation takes precedence: the program reports the execution failure with status two and prints none of the comparisons. See [REPRODUCTION.txt](REPRODUCTION.txt) for the tested versions and complete output.

## Examples covered

| Program | Finite checks |
| --- | --- |
| `verify_early_finish_20261126.py` | Early completion, retention to a deadline, common actions on compatible histories, closure permission, absent outcomes, and checks at each intermediate step. A pair of multi-step scenarios checks whether observations permit different continuation decisions. A further case requires the evaluator to try a second common action after the first one fails. A deadline that is not a built-in integer, an action name that is not a string, or an action outcome that does not pair a hashable record string with a successor history is refused when the history is built; a tick or horizon that is not a built-in integer and an unknown evaluation mode are refused by the evaluator. |
| `verify_face_flash_20261127.py` | Cell records and active contact records, contact coverage and forwarding, a bypass across families, incompatible fixed modes, all sixteen two-tick contact schedules, possible reachability, sensor records for the diagnostic experiment, carried memory, the slide examples, a check of the sixteen-schedule population against a separate enumeration, and a check of the schedules that can deliver against a rule that does not use the trace. Further checks cover a pulse that waits at a closed contact, refusal of contact masks and trace arguments outside their domain, of diagnostic start slots and policies given as string subclasses, and of rows not given as sets, and a control in which the carried reading needs the tile in the slot of Y. |
| `verify_composite_beacon.py` | Four possible wirings and all 32 working episodes, checked as 32 distinct cases, an independent terminal-address check, a fixed-left control on the working observer, ambiguous, incomplete and stale calibration, rejection of malformed calibration bits and colours, of an absent reply object, of a malformed working reading, the first bit or the terminal one, of calibration and beacon versions that are not built-in integers, of episode values that are not bits, of a beacon wiring or episode wiring outside the four declared wirings or given through a tuple or string subclass, and of a negative or Boolean start tick of a working episode, read and pulse counts with episodes given as tuples or lists, and the hidden-loss arithmetic, including an offset at closing only. |

The archive function accepts a nonempty finite iterable of histories and built-in integer ticks with `0 <= time <= horizon`; deadlines are built-in integers too. Action names and record strings may be subclasses of str, and the program uses their own equality and hashing: a subclass that redefines them changes which actions count as common and which records count as the same. The evaluator does not check that successors keep the original obligations and continue the history; that consistency is a premise of the input model. The history's delivery, integrity and stopping permission flags and all entries in `prefix_checks` are Boolean. An empty prefix tuple is appropriate when no prefix check is due. The evaluator uses an explicit stack and can revisit equivalent subproblems. Its work depends on the expanded game, even when the input graph is small.

A row of `trace()` gathers positions reachable at that tick along possible paths. Internal forwarding delay is measured at X. A separate diagnostic experiment checks the possible records of the same sensor Y for a policy that requests each crossing. Comparing the complete record sets tests diagnosis under timely execution. Allowing a crossing to wait or fail can leave a zero record common to both rules. The carried-memory comparison computes the possible sensor reading from whether the moved tile can hold the pulse and from its final placement: the moved tile starts in the slot of X, and the sensor of Y reads the tile in the slot of Y. The trace comparisons count the ticks at which Y changes from unreachable to reachable, find the first tick at which two traces differ on whether Y is reachable, and test whether Y is reachable in the last row.

Both solvers evaluate the same SMT encoding of all sixteen schedules and the stated bounded slide cases. The expected schedule verdicts come from the Python implementation of those schedules. Breadth-first search checks every ordered slide configuration reachable from the initial placement on the three boards, including impossibility of exchange on the line. The line calculation by each solver uses a bound of eleven moves. The slide constraint encoding permits idle steps, so each bound is an upper bound on the number of slides. The mixed square fixture routes a pulse from A through C to D, using a vertical contact, forwarding inside C and then a horizontal contact. The incompatible-mode checks compare paths available in an individual mode with paths in the union. In the mixed square, each combination of tile, family and arrival or departure role identifies at most one port. A square with several ports at such a key needs separate port identities.

The beacon program accepts colours, calibration reply bits, episode values, and the working bit and terminal reading in navigate only as the built-in integers 0 and 1; Beacon.read checks the version and the colour and returns its reading unchanged. The program assumes fixed wiring within each certified version. The program compares supplied version labels. The balance calculation uses a separate synthetic example with its own time scale.

The programs check an evaluation mode, a start slot, a transmission policy and the ports of the wiring given to a beacon or to a working episode against declared sets of names, and these four checks accept only built-in strings; that wiring must be a built-in tuple of them. A value of a subclass is refused there even when it compares equal to a declared value. The hidden wiring that the calibration fixture simulates is not checked.

## Licence

The three companion programs and the reproduction runner are licensed under the MIT License in `LICENSE-MIT.txt`. The paper has a separate licence.
