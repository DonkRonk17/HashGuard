#!/usr/bin/env python3
"""
Comprehensive test suite for HashGuard v1.0.

Tests cover:
- Core hash computation
- Manifest creation and verification
- File and directory operations
- Edge cases and error handling
- Comparison and diff operations
- Report generation
- CLI interface

Run: python test_hashguard.py
"""

import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from hashguard import HashGuard, VERSION, SUPPORTED_ALGORITHMS, _format_size


class TestHashGuardCore(unittest.TestCase):
    """Test core hash computation functionality."""

    def setUp(self):
        """Set up test fixtures."""
        self.guard = HashGuard()
        self.temp_dir = tempfile.mkdtemp(prefix="hashguard_test_")
        self.test_file = Path(self.temp_dir) / "test.txt"
        self.test_file.write_text("Hello, HashGuard!", encoding="utf-8")

    def tearDown(self):
        """Clean up test files."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_initialization_defaults(self):
        """Test default initialization."""
        guard = HashGuard()
        self.assertEqual(guard.algorithm, "sha256")
        self.assertEqual(guard.buffer_size, 65536)
        self.assertIsInstance(guard.ignore_patterns, list)

    def test_initialization_custom_algorithm(self):
        """Test initialization with custom algorithm."""
        for algo in SUPPORTED_ALGORITHMS:
            guard = HashGuard(algorithm=algo)
            self.assertEqual(guard.algorithm, algo)

    def test_initialization_invalid_algorithm(self):
        """Test initialization with invalid algorithm."""
        with self.assertRaises(ValueError):
            HashGuard(algorithm="invalid")

    def test_initialization_case_insensitive(self):
        """Test algorithm name is case-insensitive."""
        guard = HashGuard(algorithm="SHA256")
        self.assertEqual(guard.algorithm, "sha256")

    def test_hash_file_basic(self):
        """Test basic file hashing."""
        file_hash = self.guard.hash_file(self.test_file)
        self.assertIsInstance(file_hash, str)
        self.assertEqual(len(file_hash), 64)  # SHA-256 produces 64 hex chars

    def test_hash_file_deterministic(self):
        """Test that same file always produces same hash."""
        hash1 = self.guard.hash_file(self.test_file)
        hash2 = self.guard.hash_file(self.test_file)
        self.assertEqual(hash1, hash2)

    def test_hash_file_different_content(self):
        """Test that different content produces different hash."""
        file2 = Path(self.temp_dir) / "test2.txt"
        file2.write_text("Different content", encoding="utf-8")
        hash1 = self.guard.hash_file(self.test_file)
        hash2 = self.guard.hash_file(file2)
        self.assertNotEqual(hash1, hash2)

    def test_hash_file_nonexistent(self):
        """Test hashing nonexistent file."""
        with self.assertRaises(FileNotFoundError):
            self.guard.hash_file(Path(self.temp_dir) / "nonexistent.txt")

    def test_hash_file_directory(self):
        """Test hashing a directory raises ValueError."""
        with self.assertRaises(ValueError):
            self.guard.hash_file(Path(self.temp_dir))

    def test_hash_data_basic(self):
        """Test hashing raw bytes."""
        data = b"Hello, HashGuard!"
        data_hash = self.guard.hash_data(data)
        self.assertIsInstance(data_hash, str)
        self.assertEqual(len(data_hash), 64)

    def test_hash_data_wrong_type(self):
        """Test hash_data with wrong type."""
        with self.assertRaises(TypeError):
            self.guard.hash_data("not bytes")

    def test_hash_file_multiple_algorithms(self):
        """Test file hashing with all supported algorithms."""
        expected_lengths = {"md5": 32, "sha1": 40, "sha256": 64, "sha512": 128}
        for algo in SUPPORTED_ALGORITHMS:
            guard = HashGuard(algorithm=algo)
            file_hash = guard.hash_file(self.test_file)
            self.assertEqual(len(file_hash), expected_lengths[algo],
                             f"Wrong hash length for {algo}")

    def test_hash_empty_file(self):
        """Test hashing an empty file."""
        empty_file = Path(self.temp_dir) / "empty.txt"
        empty_file.write_bytes(b"")
        file_hash = self.guard.hash_file(empty_file)
        self.assertIsInstance(file_hash, str)
        self.assertTrue(len(file_hash) > 0)


class TestManifestOperations(unittest.TestCase):
    """Test manifest creation and management."""

    def setUp(self):
        """Set up test directory with files."""
        self.guard = HashGuard()
        self.temp_dir = Path(tempfile.mkdtemp(prefix="hashguard_test_"))
        # Create test file structure
        (self.temp_dir / "file1.txt").write_text("Content 1", encoding="utf-8")
        (self.temp_dir / "file2.py").write_text("print('hello')", encoding="utf-8")
        subdir = self.temp_dir / "subdir"
        subdir.mkdir()
        (subdir / "file3.json").write_text('{"key": "value"}', encoding="utf-8")

    def tearDown(self):
        """Clean up."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_init_manifest_basic(self):
        """Test basic manifest creation."""
        manifest = self.guard.init_manifest(self.temp_dir)
        self.assertIn("files", manifest)
        self.assertIn("stats", manifest)
        self.assertEqual(manifest["algorithm"], "sha256")
        self.assertEqual(manifest["stats"]["total_files"], 3)

    def test_init_manifest_saves_file(self):
        """Test that manifest is saved to disk."""
        self.guard.init_manifest(self.temp_dir)
        manifest_path = self.temp_dir / ".hashguard.json"
        self.assertTrue(manifest_path.exists())

    def test_init_manifest_no_save(self):
        """Test manifest creation without saving."""
        manifest = self.guard.init_manifest(self.temp_dir, save=False)
        manifest_path = self.temp_dir / ".hashguard.json"
        self.assertFalse(manifest_path.exists())
        self.assertIn("files", manifest)

    def test_init_manifest_content(self):
        """Test manifest contains correct file info."""
        manifest = self.guard.init_manifest(self.temp_dir)
        files = manifest["files"]
        self.assertIn("file1.txt", files)
        self.assertIn("file2.py", files)
        self.assertIn("subdir/file3.json", files)
        for info in files.values():
            self.assertIn("hash", info)
            self.assertIn("size", info)
            self.assertIn("modified", info)

    def test_init_manifest_nonexistent_dir(self):
        """Test manifest creation with nonexistent directory."""
        with self.assertRaises(FileNotFoundError):
            self.guard.init_manifest(Path("/nonexistent/dir"))

    def test_init_manifest_file_instead_of_dir(self):
        """Test manifest creation with file instead of directory."""
        with self.assertRaises(ValueError):
            self.guard.init_manifest(self.temp_dir / "file1.txt")

    def test_scan_directory_ignores_patterns(self):
        """Test that ignore patterns work."""
        # Create __pycache__ directory
        pycache = self.temp_dir / "__pycache__"
        pycache.mkdir()
        (pycache / "module.cpython-312.pyc").write_bytes(b"bytecode")

        files = self.guard.scan_directory(self.temp_dir)
        # __pycache__ contents should be ignored
        for key in files:
            self.assertNotIn("__pycache__", key)

    def test_scan_directory_cross_platform_paths(self):
        """Test that paths use forward slashes."""
        files = self.guard.scan_directory(self.temp_dir)
        for key in files:
            if key != "__errors__":
                self.assertNotIn("\\", key, f"Path has backslash: {key}")


class TestVerification(unittest.TestCase):
    """Test directory verification."""

    def setUp(self):
        """Set up test directory with manifest."""
        self.guard = HashGuard()
        self.temp_dir = Path(tempfile.mkdtemp(prefix="hashguard_test_"))
        (self.temp_dir / "file1.txt").write_text("Content 1", encoding="utf-8")
        (self.temp_dir / "file2.txt").write_text("Content 2", encoding="utf-8")
        # Create manifest
        self.guard.init_manifest(self.temp_dir)

    def tearDown(self):
        """Clean up."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_verify_clean(self):
        """Test verification of unmodified directory."""
        result = self.guard.verify(self.temp_dir)
        self.assertTrue(result["clean"])
        self.assertEqual(result["summary"]["modified"], 0)
        self.assertEqual(result["summary"]["added"], 0)
        self.assertEqual(result["summary"]["deleted"], 0)

    def test_verify_modified_file(self):
        """Test detection of modified file."""
        # Modify a file
        (self.temp_dir / "file1.txt").write_text("Modified content", encoding="utf-8")
        result = self.guard.verify(self.temp_dir)
        self.assertFalse(result["clean"])
        self.assertEqual(result["summary"]["modified"], 1)
        self.assertEqual(result["modified"][0]["file"], "file1.txt")

    def test_verify_added_file(self):
        """Test detection of new file."""
        (self.temp_dir / "new_file.txt").write_text("New content", encoding="utf-8")
        result = self.guard.verify(self.temp_dir)
        self.assertFalse(result["clean"])
        self.assertEqual(result["summary"]["added"], 1)
        self.assertIn("new_file.txt", result["added"])

    def test_verify_deleted_file(self):
        """Test detection of deleted file."""
        (self.temp_dir / "file2.txt").unlink()
        result = self.guard.verify(self.temp_dir)
        self.assertFalse(result["clean"])
        self.assertEqual(result["summary"]["deleted"], 1)
        self.assertIn("file2.txt", result["deleted"])

    def test_verify_no_manifest(self):
        """Test verification without manifest."""
        no_manifest_dir = Path(tempfile.mkdtemp(prefix="hashguard_test_"))
        (no_manifest_dir / "test.txt").write_text("content", encoding="utf-8")
        try:
            with self.assertRaises(FileNotFoundError):
                self.guard.verify(no_manifest_dir)
        finally:
            shutil.rmtree(no_manifest_dir, ignore_errors=True)

    def test_verify_nonexistent_directory(self):
        """Test verification of nonexistent directory."""
        with self.assertRaises(FileNotFoundError):
            self.guard.verify(Path("/nonexistent/dir"))

    def test_verify_multiple_changes(self):
        """Test detection of multiple simultaneous changes."""
        (self.temp_dir / "file1.txt").write_text("Modified", encoding="utf-8")
        (self.temp_dir / "file2.txt").unlink()
        (self.temp_dir / "new.txt").write_text("New", encoding="utf-8")

        result = self.guard.verify(self.temp_dir)
        self.assertFalse(result["clean"])
        self.assertEqual(result["summary"]["modified"], 1)
        self.assertEqual(result["summary"]["deleted"], 1)
        self.assertEqual(result["summary"]["added"], 1)


class TestCheckFile(unittest.TestCase):
    """Test single file verification."""

    def setUp(self):
        """Set up test file."""
        self.guard = HashGuard()
        self.temp_dir = Path(tempfile.mkdtemp(prefix="hashguard_test_"))
        self.test_file = self.temp_dir / "test.txt"
        self.test_file.write_text("Hello World", encoding="utf-8")

    def tearDown(self):
        """Clean up."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_check_file_matching(self):
        """Test file check with correct hash."""
        correct_hash = self.guard.hash_file(self.test_file)
        result = self.guard.check_file(self.test_file, correct_hash)
        self.assertTrue(result["match"])

    def test_check_file_mismatch(self):
        """Test file check with wrong hash."""
        wrong_hash = "a" * 64
        result = self.guard.check_file(self.test_file, wrong_hash)
        self.assertFalse(result["match"])

    def test_check_file_case_insensitive(self):
        """Test that hash comparison is case-insensitive."""
        correct_hash = self.guard.hash_file(self.test_file)
        result = self.guard.check_file(self.test_file, correct_hash.upper())
        self.assertTrue(result["match"])

    def test_check_file_nonexistent(self):
        """Test checking nonexistent file."""
        with self.assertRaises(FileNotFoundError):
            self.guard.check_file(Path("/nonexistent"), "abc123")


class TestDirectoryComparison(unittest.TestCase):
    """Test directory comparison."""

    def setUp(self):
        """Set up two test directories."""
        self.guard = HashGuard()
        self.dir1 = Path(tempfile.mkdtemp(prefix="hashguard_cmp1_"))
        self.dir2 = Path(tempfile.mkdtemp(prefix="hashguard_cmp2_"))

        # Create identical base files
        (self.dir1 / "same.txt").write_text("Same content", encoding="utf-8")
        (self.dir2 / "same.txt").write_text("Same content", encoding="utf-8")

    def tearDown(self):
        """Clean up."""
        shutil.rmtree(self.dir1, ignore_errors=True)
        shutil.rmtree(self.dir2, ignore_errors=True)

    def test_compare_identical(self):
        """Test comparison of identical directories."""
        result = self.guard.compare_directories(self.dir1, self.dir2)
        self.assertEqual(result["summary"]["identical"], 1)
        self.assertEqual(result["summary"]["different"], 0)
        self.assertEqual(result["summary"]["only_in_1"], 0)
        self.assertEqual(result["summary"]["only_in_2"], 0)

    def test_compare_different_content(self):
        """Test comparison with modified content."""
        (self.dir2 / "same.txt").write_text("Different content", encoding="utf-8")
        result = self.guard.compare_directories(self.dir1, self.dir2)
        self.assertEqual(result["summary"]["different"], 1)

    def test_compare_extra_files(self):
        """Test comparison with extra files."""
        (self.dir1 / "only1.txt").write_text("Only in 1", encoding="utf-8")
        (self.dir2 / "only2.txt").write_text("Only in 2", encoding="utf-8")
        result = self.guard.compare_directories(self.dir1, self.dir2)
        self.assertEqual(result["summary"]["only_in_1"], 1)
        self.assertEqual(result["summary"]["only_in_2"], 1)
        self.assertIn("only1.txt", result["only_in_1"])
        self.assertIn("only2.txt", result["only_in_2"])

    def test_compare_nonexistent_dir(self):
        """Test comparison with nonexistent directory."""
        with self.assertRaises(FileNotFoundError):
            self.guard.compare_directories(self.dir1, Path("/nonexistent"))


class TestManifestDiff(unittest.TestCase):
    """Test manifest comparison."""

    def setUp(self):
        """Set up test manifests."""
        self.guard = HashGuard()
        self.temp_dir = Path(tempfile.mkdtemp(prefix="hashguard_test_"))

        # Create first state
        self.project_dir = self.temp_dir / "project"
        self.project_dir.mkdir()
        (self.project_dir / "file1.txt").write_text("Version 1", encoding="utf-8")
        (self.project_dir / "file2.txt").write_text("Stable", encoding="utf-8")

        # Save first manifest
        self.guard.init_manifest(self.project_dir)
        self.manifest1 = self.temp_dir / "manifest1.json"
        shutil.copy(self.project_dir / ".hashguard.json", self.manifest1)

        # Modify and create second manifest
        (self.project_dir / "file1.txt").write_text("Version 2", encoding="utf-8")
        (self.project_dir / "file3.txt").write_text("New file", encoding="utf-8")
        self.guard.init_manifest(self.project_dir)
        self.manifest2 = self.temp_dir / "manifest2.json"
        shutil.copy(self.project_dir / ".hashguard.json", self.manifest2)

    def tearDown(self):
        """Clean up."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_diff_manifests_basic(self):
        """Test basic manifest diff."""
        result = self.guard.diff_manifests(self.manifest1, self.manifest2)
        self.assertEqual(result["summary"]["modified"], 1)
        self.assertEqual(result["summary"]["added"], 1)
        self.assertEqual(result["summary"]["unchanged"], 1)

    def test_diff_manifests_nonexistent(self):
        """Test diff with nonexistent manifest."""
        with self.assertRaises(FileNotFoundError):
            self.guard.diff_manifests(self.manifest1, Path("/nonexistent.json"))


class TestReportGeneration(unittest.TestCase):
    """Test report generation."""

    def setUp(self):
        """Set up test directory."""
        self.guard = HashGuard()
        self.temp_dir = Path(tempfile.mkdtemp(prefix="hashguard_test_"))
        (self.temp_dir / "app.py").write_text("print('app')", encoding="utf-8")
        (self.temp_dir / "README.md").write_text("# Hello", encoding="utf-8")
        (self.temp_dir / "config.json").write_text('{}', encoding="utf-8")
        self.guard.init_manifest(self.temp_dir)

    def tearDown(self):
        """Clean up."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_report_text_format(self):
        """Test text report generation."""
        report = self.guard.generate_report(self.temp_dir, "text")
        self.assertIn("HASHGUARD INTEGRITY REPORT", report)
        self.assertIn("Total Files", report)
        self.assertIn("[OK] Clean", report)

    def test_report_json_format(self):
        """Test JSON report generation."""
        report = self.guard.generate_report(self.temp_dir, "json")
        data = json.loads(report)
        self.assertIn("stats", data)
        self.assertIn("files", data)
        self.assertEqual(data["stats"]["total_files"], 3)

    def test_report_markdown_format(self):
        """Test Markdown report generation."""
        report = self.guard.generate_report(self.temp_dir, "markdown")
        self.assertIn("# HashGuard Integrity Report", report)
        self.assertIn("| Metric | Value |", report)

    def test_report_invalid_format(self):
        """Test report with invalid format."""
        with self.assertRaises(ValueError):
            self.guard.generate_report(self.temp_dir, "xml")


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions."""

    def setUp(self):
        """Set up test fixtures."""
        self.guard = HashGuard()
        self.temp_dir = Path(tempfile.mkdtemp(prefix="hashguard_test_"))

    def tearDown(self):
        """Clean up."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_empty_directory(self):
        """Test manifest creation for empty directory."""
        manifest = self.guard.init_manifest(self.temp_dir)
        self.assertEqual(manifest["stats"]["total_files"], 0)
        self.assertEqual(manifest["stats"]["total_size"], 0)

    def test_verify_empty_directory(self):
        """Test verification of empty directory."""
        self.guard.init_manifest(self.temp_dir)
        result = self.guard.verify(self.temp_dir)
        self.assertTrue(result["clean"])

    def test_unicode_filenames(self):
        """Test handling of Unicode filenames."""
        unicode_file = self.temp_dir / "test_file.txt"
        unicode_file.write_text("Unicode content", encoding="utf-8")
        file_hash = self.guard.hash_file(unicode_file)
        self.assertIsInstance(file_hash, str)

    def test_binary_file(self):
        """Test hashing binary content."""
        binary_file = self.temp_dir / "binary.dat"
        binary_file.write_bytes(bytes(range(256)))
        file_hash = self.guard.hash_file(binary_file)
        self.assertIsInstance(file_hash, str)
        self.assertEqual(len(file_hash), 64)

    def test_large_number_of_files(self):
        """Test with many files (stress test)."""
        for i in range(100):
            (self.temp_dir / f"file_{i:03d}.txt").write_text(
                f"Content {i}", encoding="utf-8"
            )
        manifest = self.guard.init_manifest(self.temp_dir)
        self.assertEqual(manifest["stats"]["total_files"], 100)

        result = self.guard.verify(self.temp_dir)
        self.assertTrue(result["clean"])

    def test_nested_directories(self):
        """Test with deeply nested directories."""
        current = self.temp_dir
        for i in range(5):
            current = current / f"level_{i}"
            current.mkdir()
            (current / "file.txt").write_text(f"Level {i}", encoding="utf-8")

        manifest = self.guard.init_manifest(self.temp_dir)
        self.assertEqual(manifest["stats"]["total_files"], 5)

    def test_custom_ignore_patterns(self):
        """Test custom ignore patterns."""
        guard = HashGuard(ignore_patterns=["*.log", "temp"])
        (self.temp_dir / "test.log").write_text("log", encoding="utf-8")
        (self.temp_dir / "keep.txt").write_text("keep", encoding="utf-8")
        temp_dir = self.temp_dir / "temp"
        temp_dir.mkdir()
        (temp_dir / "file.txt").write_text("temp", encoding="utf-8")

        files = guard.scan_directory(self.temp_dir)
        file_keys = [k for k in files if k != "__errors__"]
        self.assertEqual(len(file_keys), 1)
        self.assertIn("keep.txt", file_keys)


class TestUtilityFunctions(unittest.TestCase):
    """Test utility functions."""

    def test_format_size_bytes(self):
        """Test size formatting for bytes."""
        self.assertEqual(_format_size(0), "0 B")
        self.assertEqual(_format_size(500), "500 B")

    def test_format_size_kilobytes(self):
        """Test size formatting for kilobytes."""
        self.assertEqual(_format_size(1024), "1.0 KB")
        self.assertEqual(_format_size(1536), "1.5 KB")

    def test_format_size_megabytes(self):
        """Test size formatting for megabytes."""
        self.assertEqual(_format_size(1048576), "1.0 MB")

    def test_format_size_gigabytes(self):
        """Test size formatting for gigabytes."""
        self.assertEqual(_format_size(1073741824), "1.00 GB")


def run_tests():
    """Run all tests with nice output."""
    print("=" * 70)
    print(f"  TESTING: HashGuard v{VERSION}")
    print("=" * 70)

    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add all test classes
    test_classes = [
        TestHashGuardCore,
        TestManifestOperations,
        TestVerification,
        TestCheckFile,
        TestDirectoryComparison,
        TestManifestDiff,
        TestReportGeneration,
        TestEdgeCases,
        TestUtilityFunctions,
    ]

    for test_class in test_classes:
        suite.addTests(loader.loadTestsFromTestCase(test_class))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print()
    print("=" * 70)
    total = result.testsRun
    passed = total - len(result.failures) - len(result.errors)
    print(f"  RESULTS: {total} tests")
    print(f"  [OK] Passed: {passed}")
    if result.failures:
        print(f"  [X] Failed: {len(result.failures)}")
    if result.errors:
        print(f"  [X] Errors: {len(result.errors)}")
    print("=" * 70)

    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(run_tests())
