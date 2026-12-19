"""Enumerate the E01-07 synthetic state space and emit a reproducible summary."""
from collections import Counter
from hashlib import sha256
from itertools import product

ROUTES = ("A daily", "A commode", "B jam", "C full")
DELAYS = (0, 2, float("inf"))
RULES = ("absence", "consecutive1", "consecutive2", "consecutive3",
         "cumulative1", "cumulative2", "cumulative3")


def trace(presence, delay, service, fault):
    stage = attempts = consecutive = cumulative = 0
    stages, flags, failures, attempt_history = [], [], [], []
    for tick, present in enumerate(presence, 1):
        if tick == 4 and fault and stage < 4:
            stage = attempts = consecutive = cumulative = 0
        before = stage
        failed = False
        if not present:
            consecutive = 0
            if stage == 1:
                stage = 0
        elif stage == 2:
            failed = attempts < delay
            attempts += 1
            if failed:
                consecutive += 1
                cumulative += 1
            else:
                stage = 3
                consecutive = 0
        elif stage in (0, 1, 3) or (stage == 4 and service):
            stage += 1

        assert 0 <= stage <= 5
        assert stage <= before + 1
        assert stage >= before or (before == 1 and not present)
        assert not failed or (present and before == stage == 2)
        assert consecutive <= cumulative <= attempts
        assert stage != 5 or service
        assert delay != float("inf") or stage < 3

        stages.append(stage)
        failures.append(failed)
        attempt_history.append(attempts)
        if tick >= 2:
            flags.append((not present and stage < 4,
                          *(failed and consecutive >= n for n in (1, 2, 3)),
                          *(failed and cumulative >= n for n in (1, 2, 3))))
    return stages, tuple(zip(*flags)), failures, attempt_history


def bits(values):
    return "".join(str(int(value)) for value in values)


def main():
    digest = sha256()
    counts = Counter()
    witnesses = {}
    prefixes = Counter()
    total = 0
    for route in ROUTES:
        for presence, delay, service, fault in product(
                product((0, 1), repeat=8), DELAYS, (0, 1), (0, 1)):
            stages, flags, failures, attempts = trace(presence, delay, service, fault)
            # Reconstruct counters from the event history independently.
            for index in range(1, 8):
                start = 3 if fault and index >= 3 and stages[2] < 4 else 0
                cumulative = sum(failures[start:index + 1])
                consecutive = 0
                for failed in reversed(failures[start:index + 1]):
                    if not failed:
                        break
                    consecutive += 1
                expected = (not presence[index] and stages[index] < 4,
                            *(failures[index] and consecutive >= n for n in (1, 2, 3)),
                            *(failures[index] and cumulative >= n for n in (1, 2, 3)))
                assert tuple(rule[index - 1] for rule in flags) == expected
            line = bits(stages) + "".join(map(bits, flags)) + "\n"
            assert len(line) == 58
            digest.update(line.encode("ascii"))
            total += 1
            bucket = (route, str(delay))
            def count(name, value=1):
                counts[bucket + (name,)] += value

            count("traces")
            count("attempted failure traces", any(failures))
            count("support", stages[-1] >= 2)
            count("restored", stages[-1] >= 3)
            count("seated", stages[-1] >= 4)
            count("reset", stages[-1] == 5)
            for name, flags_for_rule in zip(RULES, flags):
                flagged = any(flags_for_rule)
                count(name + " traces", flagged)
                count(name + " ticks", sum(flags_for_rule))
                count(name + " missed permanent", delay == float("inf")
                      and any(failures) and not flagged)
                count(name + " flagged eventual restoration", flagged and stages[-1] >= 3)
                count(name + " flagged finite unresolved", flagged and delay != float("inf")
                      and stages[-1] < 3)
                if delay == float("inf") and any(failures) and not flagged:
                    key = ("missed permanent", name)
                    candidate = (8, bits(presence), service, fault, bits(stages), bits(presence))
                    if key not in witnesses or candidate < witnesses[key]:
                        witnesses[key] = candidate
                if flagged:
                    end = flags_for_rule.index(True) + 2
                    candidate = (end, bits(presence[:end]), service, fault,
                                 bits(stages[:end]), bits(presence))
                    key = (str(delay), name)
                    if key not in witnesses or candidate < witnesses[key]:
                        witnesses[key] = candidate

            if delay == 2:
                blocked = trace(presence, float("inf"), service, fault)
                for index, (stage, other) in enumerate(zip(stages, blocked[0])):
                    if attempts[index] >= 3:
                        break
                    assert stage == other
                    prefixes["identical paired tick prefixes"] += 1
                    if failures[index] and attempts[index] == 2:
                        prefixes["paired two-failure prefixes"] += 1
                if stages != blocked[0]:
                    first = next(i for i, (a, b) in enumerate(zip(stages, blocked[0])) if a != b)
                    assert attempts[first] == 3 and stages[first] == 3 and blocked[0][first] == 2

    assert total == 12288
    print("traces", total, "canonical SHA-256", digest.hexdigest())
    for bucket in product(ROUTES, map(str, DELAYS)):
        print("\n", *bucket)
        for key, value in sorted(counts.items()):
            if key[:2] == bucket:
                print(key[2], value)
    print("\nShortest alert witnesses (length, presence prefix, S, F, stages, full presence)")
    for key, value in sorted(witnesses.items()):
        print(*key, value)
    print("\nPrefix checks", dict(prefixes))


if __name__ == "__main__":
    main()
