"""Regression tests for SIG repository discovery."""
import os
import unittest
from unittest.mock import patch

import create_sig_info_template as template


class DiscoveryTest(unittest.TestCase):
    def collect(self, entries):
        root = os.path.abspath("Demo")
        paths = [(os.path.join(root, *parts), [], files)
                 for parts, files in entries]
        with patch.object(template.os, "walk", return_value=paths), \
                patch.object(template.os.path, "exists", return_value=False), \
                patch.object(template, "write_yaml_to_sig") as write:
            template.make_template_file_data_and_write(
                "Demo", root, os.path.join(root, "OWNERS"))
        return write.call_args[0][1]["repositories"][0]["repo"]

    def test_empty_leaf_does_not_stop_walk(self):
        result = self.collect([(("openeuler", "a"), []),
                               (("openeuler", "b"), ["beta.yaml"])])
        self.assertEqual(result, ["openeuler/beta"])

    def test_only_repo_descriptors_are_included(self):
        result = self.collect([((), ["sig-info.yaml"]),
                               (("openeuler",), ["metadata.yaml"]),
                               (("openeuler", "a"), ["a.yaml", "README"]),
                               (("src-openeuler", "b"), ["b.v2.yaml"])])
        self.assertEqual(result, ["openeuler/a", "src-openeuler/b.v2"])

    def test_empty_tree_keeps_placeholders(self):
        self.assertEqual(self.collect([((), [])]),
                         ["example/repos1", "example/repos2"])


if __name__ == "__main__":
    unittest.main()
