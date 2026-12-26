from ingestion import read_csv, check_timestamp, check_source_ip, check_outcome
import unittest


class TestOutPut(unittest.TestCase):
    def test_read_csv_output(self):
        good_rows, bad_rows = read_csv("examples/auth_valid.csv")
        print(f"good rows: {len(good_rows)}")
        print(f"bad rows: {len(bad_rows)}")
        self.assertEqual(len(good_rows), 2)
        self.assertEqual(len(bad_rows), 1)

    def test_timestamp(self):
        self.assertTrue(check_timestamp({"timestamp": "2026-02-20T10:00:00Z"}))
        self.assertFalse(check_timestamp({"timestamp": "2026-02-30T10:00:00Z"}))
        self.assertFalse(check_timestamp({"timestamp": "2026-2-20T10:00:00Z"}))
        self.assertFalse(check_timestamp({}))

    def test_outcome(self):
        self.assertTrue(check_outcome({"outcome": "success"}))
        self.assertFalse(check_outcome({"outcome": "Success"}))
        self.assertFalse(check_outcome({"": ""}))
        self.assertFalse(check_outcome({"outcome": ""}))
        self.assertTrue(check_outcome({"outcome": "failure"}))
        self.assertFalse(check_outcome({"outcome": "Failure"}))
        self.assertFalse(check_outcome({"outcome": "   "}))
        self.assertFalse(check_outcome({"outcome": "pending"}))
        self.assertFalse(check_outcome({"outcome": " success"}))

    def test_read_another_csv_output(self):
        good_rows, bad_rows = read_csv("examples/auth_timestamp_mixed.csv")
        # print(f"good rows: {good_rows}")
        # print(f"bad rows: {bad_rows}")
        self.assertEqual(
            good_rows,
            [
                {
                    "timestamp": "2026-02-20T10:00:00Z",
                    "source_ip": "192.168.1.10",
                    "username": "alice",
                    "outcome": "failure",
                },
                {
                    "timestamp": "2026-02-20T10:00:02Z",
                    "source_ip": "192.168.1.10",
                    "username": "carol",
                    "outcome": "success",
                },
            ],
        )
        self.assertEqual(
            bad_rows, [{"line_number": 3, "reason": "Timestamp is blank or errored"}]
        )

    def test_ip_adress(self):
        print("Testing Ip adress")
        self.assertTrue(check_source_ip({"source_ip": "192.168.1.10"}))
        self.assertTrue(check_source_ip({"source_ip": "2001:db8::1"}))
        self.assertFalse(check_source_ip({"source_ip": "192.0.2.256"}))
        print("Testing Ip adress done")

    def test_read_another_another_csv_output(self):
        print("Doing another another output")
        good_rows, bad_rows = read_csv("examples/auth_source_ip_mixed.csv")
        print(f"good rows: {good_rows}")
        print(f"bad rows: {bad_rows}")
        accepted_usernames = [row["username"] for row in good_rows]
        self.assertEqual(accepted_usernames, ["alice", "carol"])
        self.assertEqual(
            bad_rows, [{"line_number": 3, "reason": "Source IP is invalid or blank"}]
        )

    def test_read_outcome(self):
        good_rows, bad_rows = read_csv("examples/auth_outcome_mixed.csv")
        accepted_usernames = [row["username"] for row in good_rows]
        self.assertEqual(accepted_usernames, ["alice", "carol"])
        self.assertEqual(
            bad_rows, [{"line_number": 3, "reason": "Outcome is invalid or blank"}]
        )

    def test_read_csv_rejects_extra_fields(self):
        good_rows, bad_rows = read_csv("examples/auth_test_additional_data.csv")
        accepted_usernames = [row["username"] for row in good_rows]
        self.assertEqual(accepted_usernames, ["alice", "carol"])
        self.assertEqual(
            bad_rows,
            [
                {"line_number": 3, "reason": "This line contains additional data"},
                {"line_number": 5, "reason": "This line contains additional data"},
            ],
        )

    def test_with_empty_lines(self):
        good_rows, bad_rows = read_csv("examples/auth_test_with_empty_lines.csv")
        accepted_usernames = [row["username"] for row in good_rows]
        self.assertEqual(accepted_usernames, ["ines", "yuki"])
        self.assertEqual(
            bad_rows,
            [
                {"line_number": 5, "reason": "This line contains additional data"},
            ],
        )

    def test_short_record(self):
        good_rows, bad_rows = read_csv("examples/auth_short_record.csv")
        accepted_usernames = [row["username"] for row in good_rows]
        self.assertEqual(accepted_usernames, ["alice", "carol"])
        self.assertEqual(
            bad_rows,
            [
                {"line_number": 3, "reason": "Missing Fields : ['outcome']"},
            ],
        )

    def test_missing_and_empty_fields(self):
        good_rows, bad_rows = read_csv("examples/auth_missing_and_empty_fields.csv")
        accepted_usernames = [row["username"] for row in good_rows]

        self.assertEqual(accepted_usernames, ["alice", "carol"])
        self.assertEqual(
            bad_rows,
            [
                {
                    "line_number": 3,
                    "reason": "Missing Fields : ['username', 'outcome']",
                },
                {"line_number": 4, "reason": "Outcome is invalid or blank"},
            ],
        )

    def test_chronological(self):
        good_rows, bad_rows = read_csv("examples/auth_chronological.csv")
        self.assertEqual(
            bad_rows,
            [
                {
                    "line_number": 3,
                    "reason": "Missing Fields : ['username', 'outcome']",
                },
                {"line_number": 4, "reason": "Outcome is invalid or blank"},
            ],
        )
        self.assertEqual(
            good_rows,
            [
                {
                    "timestamp": "2026-02-20T01:00:00Z",
                    "source_ip": "192.168.1.30",
                    "username": "boby",
                    "outcome": "failure",
                },
                {
                    "timestamp": "2026-02-20T10:00:00Z",
                    "source_ip": "192.168.1.10",
                    "username": "anna",
                    "outcome": "failure",
                },
                {
                    "timestamp": "2026-02-20T10:00:00Z",
                    "source_ip": "192.168.1.50",
                    "username": "alice",
                    "outcome": "failure",
                },
                {
                    "timestamp": "2026-02-20T10:00:03Z",
                    "source_ip": "192.168.1.10",
                    "username": "carol",
                    "outcome": "success",
                },
                {
                    "timestamp": "2026-02-20T10:30:00Z",
                    "source_ip": "192.168.1.20",
                    "username": "alicia",
                    "outcome": "failure",
                },
                {
                    "timestamp": "2026-02-20T11:00:00Z",
                    "source_ip": "192.168.1.10",
                    "username": "karl",
                    "outcome": "success",
                },
            ],
        )
