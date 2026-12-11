from rqa50 import draw


def _records(counts: dict[str, int]) -> list[dict]:
    return [{"id": f"{d}-{i:03d}", "general_domain": d} for d, n in counts.items() for i in range(n)]


COUNTS = {"A": 40, "B": 30, "C": 12, "D": 9, "E": 20, "F": 15, "G": 10}


def test_quotas_sum_and_are_even():
    p = draw.plan(_records(COUNTS), seed=1)
    assert sum(p["main_quota"].values()) == 50
    assert sum(p["pilot_quota"].values()) == 8
    assert set(p["main_quota"].values()) <= {7, 8}
    assert set(p["pilot_quota"].values()) <= {1, 2}
    assert len(p["extra_main_domains"]) == 1 and len(p["extra_pilot_domains"]) == 1


def test_plan_is_deterministic_and_seed_sensitive():
    recs = _records(COUNTS)
    assert draw.plan(recs, 7) == draw.plan(list(reversed(recs)), 7)  # input order irrelevant
    assert draw.plan(recs, 7)["orders"] != draw.plan(recs, 8)["orders"]


def test_orders_are_permutations():
    p = draw.plan(_records(COUNTS), seed=3)
    for d, n in COUNTS.items():
        assert sorted(p["orders"][d]) == sorted(f"{d}-{i:03d}" for i in range(n))


def test_walk_fills_main_then_pilot_and_skips_rejects():
    order = [f"q{i}" for i in range(12)]
    checkable = {"q0": 5, "q1": 3, "q2": 4, "q3": 0, "q4": 8, "q5": 6, "q6": 7, "q7": 7}
    calls = []

    def nc(qid):
        calls.append(qid)
        return checkable.get(qid, 8)

    w = draw.walk_domain(order, main_quota=3, pilot_quota=2, n_checkable=nc)
    assert [x["id"] for x in w["main"]] == ["q0", "q2", "q4"]
    assert [x["id"] for x in w["pilot"]] == ["q5", "q6"]
    assert [x["id"] for x in w["rejected"]] == ["q1", "q3"]
    assert calls == ["q0", "q1", "q2", "q3", "q4", "q5", "q6"]  # stops once both quotas are met
    assert w["main_shortfall"] == 0 and w["pilot_shortfall"] == 0


def test_walk_reports_shortfall():
    w = draw.walk_domain(["a", "b", "c"], main_quota=3, pilot_quota=1, n_checkable=lambda q: 2 if q == "b" else 9)
    assert [x["id"] for x in w["main"]] == ["a", "c"]
    assert w["main_shortfall"] == 1 and w["pilot_shortfall"] == 1
