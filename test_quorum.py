#!/usr/bin/env python3
"""
Unit tests for Lab 6: Quorum-Based Key-Value Store & Gifford's Voting Rules
Lecture 06 (Group 1 - Attendance Labs)
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from quorum_validator import QuorumKeyValueCluster, validate_gifford_quorum


class TestLab6GiffordQuorum(unittest.TestCase):
    def test_slide38_quorum_inequalities(self):
        # 1. Read-Heavy (N=5, NR=1, NW=5) -> VALID
        r1 = validate_gifford_quorum(5, 1, 5)
        self.assertTrue(r1.is_valid)
        self.assertEqual((r1.write_crash_tolerance, r1.read_crash_tolerance), (0, 4))

        # 2. Balanced Majority (N=5, NR=3, NW=3) -> VALID
        r2 = validate_gifford_quorum(5, 3, 3)
        self.assertTrue(r2.is_valid)
        self.assertEqual((r2.write_crash_tolerance, r2.read_crash_tolerance), (2, 2))

        # 3. Invalid non-overlapping (N=5, NR=2, NW=2) -> INVALID (fails both rules)
        r3 = validate_gifford_quorum(5, 2, 2)
        self.assertFalse(r3.is_valid)
        self.assertFalse(r3.rule1_rw_overlap)
        self.assertFalse(r3.rule2_ww_overlap)

        # 4. Split-brain write quorum (N=6, NR=4, NW=3) -> satisfies Rule 1 (7>6) but FAILS Rule 2 (3 <= 3.0)
        r4 = validate_gifford_quorum(6, 4, 3)
        self.assertTrue(r4.rule1_rw_overlap)
        self.assertFalse(r4.rule2_ww_overlap)
        self.assertFalse(r4.is_valid)

    def test_read_heavy_and_balanced_kv_operations(self):
        # Read-heavy ROWA: every single replica has latest write, NR=1 reads latest in 1 hop
        ro = QuorumKeyValueCluster(N=5, NR=1, NW=5)
        ver, _ = ro.quorum_write("k1", "v1")
        self.assertEqual(ver, 1)
        for rid in ro.replica_ids:
            val, rver, _ = ro.quorum_read("k1", target_replicas=[rid])
            self.assertEqual((val, rver), ("v1", 1))

        # Balanced (N=5, NR=3, NW=3): write to R1,R2,R3; read from R3,R4,R5 overlaps at R3
        bal = QuorumKeyValueCluster(N=5, NR=3, NW=3)
        bal.quorum_write("item", "A", target_replicas=["R1", "R2", "R3"])
        val, rver, _ = bal.quorum_read("item", target_replicas=["R3", "R4", "R5"], read_repair=True)
        self.assertEqual((val, rver), ("A", 1))
        # Read-repair updated R4 and R5 as well
        self.assertEqual(bal.replicas["R4"].get("item").version, 1)

    def test_monotonic_version_progression_across_overlapping_writes(self):
        cluster = QuorumKeyValueCluster(N=5, NR=3, NW=3)
        v1, _ = cluster.quorum_write("x", "first", target_replicas=["R1", "R2", "R3"])
        v2, _ = cluster.quorum_write("x", "second", target_replicas=["R3", "R4", "R5"])
        self.assertEqual((v1, v2), (1, 2))
        val, rver, _ = cluster.quorum_read("x", target_replicas=["R1", "R2", "R4"])
        self.assertEqual((val, rver), ("second", 2))

    def test_crash_tolerance_boundaries(self):
        cluster = QuorumKeyValueCluster(N=7, NR=3, NW=5)
        # Tolerates N - NW = 2 crashes for writes
        cluster.replicas["R1"].crash()
        cluster.replicas["R2"].crash()
        ver, _ = cluster.quorum_write("key", "ok_under_2_crashes")
        self.assertEqual(ver, 1)

        # 3rd crash breaks NW=5 write quorum, while NR=3 read quorum STILL works (tolerates 7-3=4 crashes)!
        cluster.replicas["R3"].crash()
        with self.assertRaises(RuntimeError):
            cluster.quorum_write("key", "must_fail")

        cluster.replicas["R4"].crash()  # 4 crashes total -> NR=3 still has R5, R6, R7!
        val, rver, _ = cluster.quorum_read("key")
        self.assertEqual((val, rver), ("ok_under_2_crashes", 1))

    def test_invalid_quorum_rejected_by_default_and_exposes_stale_reads(self):
        with self.assertRaises(ValueError):
            QuorumKeyValueCluster(N=5, NR=2, NW=2)

        unsafe = QuorumKeyValueCluster(N=5, NR=2, NW=2, unsafe_allow_invalid=True)
        unsafe.quorum_write("k", "fresh", target_replicas=["R1", "R2"])
        val, ver, _ = unsafe.quorum_read("k", target_replicas=["R4", "R5"])
        self.assertIsNone(val)
        self.assertEqual(ver, 0)


if __name__ == "__main__":
    unittest.main()
