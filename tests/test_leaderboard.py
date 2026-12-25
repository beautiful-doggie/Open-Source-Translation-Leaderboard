import unittest

from scripts.leaderboard import current_results, performance_ranks, snapshots


def run(case, kind="compatibility", outcome="pass", **fields):
    row = dict(id=case, project_id="box64", platform_id="k3", guest_isa="x86-64",
               project_version="v1", suite_id="test", suite_version="1",
               workload_id=case, outcome=outcome, test_type=kind,
               software="App", software_version="2", environment_id="board",
               input_sha256="a" * 64, run_mode="jit", repeat_count=3)
    return {**row, **fields}


def suite(layer="shared"):
    workloads = [
        dict(id=str(i), test_type="compatibility") for i in range(6)
    ] + [
        dict(id="p", test_type="performance", required_metrics={
            "ms": {"direction": "lower"}, "fps": {"direction": "higher"}}),
        dict(id="s", test_type="stability"),
    ]
    return {("test", "1"): dict(layer=layer, workloads=workloads)}


class LeaderboardTests(unittest.TestCase):
    def test_missing_blocked_untested_and_partial(self):
        rows = [run(str(i), outcome=x) for i, x in enumerate(
            ("pass", "partial", "fail", "blocked", "untested"))]
        rows[0]["case_id"] = rows[0].pop("workload_id")
        snapshot, = snapshots(rows, suite())
        counts = snapshot["counts"]["compatibility"]
        self.assertEqual(counts, dict(planned=6, passed=1, measured=3))
        self.assertEqual(snapshot["missing"], ["5", "p", "s"])

    def test_corrections_follow_merge_chain_even_with_earlier_test_date(self):
        old = run("0", tested_at="2026-12-24")
        new = run("0", id="fix", outcome="fail", supersedes="0", tested_at="2026-12-01")
        final = run("0", id="again", supersedes="fix", outcome="blocked")
        self.assertEqual(current_results([new, final, old]), [final])

    def test_no_pooling_versions_platforms_or_guests(self):
        rows = [run("0"), run("0", project_version="v2"), run("0", guest_isa="x86"),
                run("0", platform_id="k1"), run("0", suite_version="2")]
        suites = suite()
        suites["test", "2"] = {"layer": "shared", "workloads": [dict(id="0", test_type="compatibility")]}
        self.assertEqual(len(snapshots(rows, suites)), 5)

    def test_workload_counts_require_all_metrics_ignore_repeats(self):
        for outcome, metrics, measured, passed in [
            ("pass", {"ms": 1}, 0, 0), ("partial", {"ms": 1, "fps": 2}, 1, 0),
            ("pass", {"ms": 1, "fps": 0}, 1, 1), ("fail", {"ms": 1, "fps": 2}, 0, 0),
        ]:
            rows = [run("p", "performance", outcome, metrics=metrics),
                    run("s", "stability", "fail", repeat_count=50)]
            snapshot, = snapshots(rows, suite())
            self.assertEqual(snapshot["counts"]["performance"],
                             dict(planned=1, measured=measured, passed=passed))
            self.assertEqual(snapshot["counts"]["stability"],
                             dict(planned=1, measured=1, passed=0))

    def test_ranks_complete_metrics_and_keeps_ties(self):
        a = run("p", "performance", metrics={"ms": 5, "fps": 2}, result_source="contributor")
        b = dict(a, id="b", project_id="felix86", result_source="upstream-repository",
                 metrics={"ms": 6, "fps": 3})
        self.assertEqual(performance_ranks([a, b], suite("project")), {
            "p": {"ms": (1, 2), "fps": (2, 2)}, "b": {"ms": (2, 2), "fps": (1, 2)}})
        self.assertEqual(performance_ranks([a, b], suite()), {
            "p": {"ms": (1, 2), "fps": (2, 2)}, "b": {"ms": (2, 2), "fps": (1, 2)}})
        self.assertEqual(performance_ranks([a, dict(b, metrics=a["metrics"])], suite())
                         ["b"]["ms"], (1, 2))
        for change in [dict(run_mode="interpreter"), dict(input_sha256="b"*64),
                       dict(environment_id="other"), dict(software_version="3"),
                       dict(guest_isa="x86"), dict(platform_id="k1")]:
            ranks = performance_ranks([a, {**b, **change}], suite())
            self.assertEqual(ranks["p"]["ms"], (1, 1), change)
            self.assertEqual(ranks["b"]["ms"], (1, 1), change)
        for change in [dict(outcome="fail"), dict(metrics={"ms": 1})]:
            ranks = performance_ranks([a, {**b, **change}], suite())
            self.assertEqual(ranks["p"]["ms"], (1, 1), change)
            self.assertNotIn("b", ranks, change)

    def test_single_complete_metric_is_rank_one_of_one(self):
        row = run("p", "performance", metrics={"ms": 5, "fps": 2})
        self.assertEqual(performance_ranks([row], suite()), {
            "p": {"ms": (1, 1), "fps": (1, 1)}})

    def test_rank_metric_limits_primary_rank(self):
        suites = suite()
        suites["test", "1"]["workloads"][6]["rank_metric"] = "ms"
        row = run("p", "performance", metrics={"ms": 5, "fps": 2})
        self.assertEqual(performance_ranks([row], suites), {"p": {"ms": (1, 1)}})
