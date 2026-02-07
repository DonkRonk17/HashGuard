# HashGuard - Usage Examples

Quick navigation:
- [Example 1: Basic Manifest Creation](#example-1-basic-manifest-creation)
- [Example 2: Verify Directory Integrity](#example-2-verify-directory-integrity)
- [Example 3: Hash a Single File](#example-3-hash-a-single-file)
- [Example 4: Verify Download Against Checksum](#example-4-verify-download-against-checksum)
- [Example 5: Compare Two Directories](#example-5-compare-two-directories)
- [Example 6: Track Changes Over Time with Manifest Diffs](#example-6-track-changes-over-time-with-manifest-diffs)
- [Example 7: Watch Mode - Real-Time Monitoring](#example-7-watch-mode---real-time-monitoring)
- [Example 8: Generate Integrity Reports](#example-8-generate-integrity-reports)
- [Example 9: Python API - Automated Integrity Checks](#example-9-python-api---automated-integrity-checks)
- [Example 10: Production Deployment Verification](#example-10-production-deployment-verification)

---

## Example 1: Basic Manifest Creation

**Scenario:** You want to create a baseline snapshot of your project directory.

**Steps:**
```bash
# Navigate to your projects folder
cd ~/projects

# Create a hash manifest for your project
python hashguard.py init ./my_web_app
```

**Expected Output:**
```
[OK] Manifest created: ./my_web_app/.hashguard.json
     Files tracked: 87
     Total size: 2.3 MB
     Algorithm: sha256
```

**What You Learned:**
- HashGuard creates a `.hashguard.json` manifest file inside the target directory
- It tracks the number of files, total size, and which algorithm was used
- By default it uses SHA-256 and ignores common directories like `.git`, `__pycache__`, `node_modules`

---

## Example 2: Verify Directory Integrity

**Scenario:** You want to check if any files changed since your last manifest.

**Steps:**
```bash
# First, create a manifest (if you haven't already)
python hashguard.py init ./my_project

# Make some changes to your project...
# (edit a config file, add a log file, etc.)

# Now verify integrity
python hashguard.py verify ./my_project
```

**Expected Output (if files changed):**
```
[!] INTEGRITY CHANGES DETECTED

    Unchanged: 85
    Modified:  1
    Added:     1
    Deleted:   0

  Modified files:
    [MOD] config/database.yml (892 B -> 1.1 KB)

  New files:
    [ADD] logs/debug.log
```

**Expected Output (if nothing changed):**
```
[OK] Directory is CLEAN - all 87 files match manifest
```

**What You Learned:**
- HashGuard detects three types of changes: modified, added, and deleted files
- Modified files show the old and new size
- The verify command returns a non-zero exit code when changes are detected (useful for CI/CD)

---

## Example 3: Hash a Single File

**Scenario:** You need the checksum of a specific file.

**Steps:**
```bash
# Get SHA-256 hash (default)
python hashguard.py hash ./release/app-v1.0.zip

# Get MD5 hash
python hashguard.py hash ./release/app-v1.0.zip --algorithm md5

# Get hash as JSON
python hashguard.py hash ./release/app-v1.0.zip --json
```

**Expected Output:**
```
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  ./release/app-v1.0.zip
```

**JSON Output:**
```json
{
  "file": "./release/app-v1.0.zip",
  "algorithm": "sha256",
  "hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
  "size": 1048576,
  "size_human": "1.0 MB"
}
```

**What You Learned:**
- The `hash` command supports all four algorithms (md5, sha1, sha256, sha512)
- JSON output includes file size and human-readable size
- Output format matches standard checksum tools (hash + filename)

---

## Example 4: Verify Download Against Checksum

**Scenario:** You downloaded a file and want to verify it matches the published hash.

**Steps:**
```bash
# The publisher says the SHA-256 should be:
# a1b2c3d4e5f6789...

# Verify the download
python hashguard.py check ./downloads/installer.exe a1b2c3d4e5f6789...
```

**Expected Output (match):**
```
[OK] Hash matches: ./downloads/installer.exe
     sha256: a1b2c3d4e5f6789...
```

**Expected Output (mismatch):**
```
[X] Hash MISMATCH: ./downloads/installer.exe
     Expected: a1b2c3d4e5f6789...
     Actual:   f9e8d7c6b5a4321...
```

**What You Learned:**
- The `check` command compares a file against a known-good hash
- Hash comparison is case-insensitive
- Returns non-zero exit code on mismatch (useful for scripting)

---

## Example 5: Compare Two Directories

**Scenario:** You want to see what changed between two versions of a project.

**Steps:**
```bash
# Compare original and modified directories
python hashguard.py compare ./project_v1.0 ./project_v1.1
```

**Expected Output:**
```
Directory Comparison
  Dir 1: project_v1.0 (42 files, 1.2 MB)
  Dir 2: project_v1.1 (45 files, 1.4 MB)

  Identical: 38
  Different: 4
  Only in 1: 0
  Only in 2: 3

  Different files:
    [DIFF] src/main.py
    [DIFF] src/utils.py
    [DIFF] config/app.json
    [DIFF] README.md

  Only in project_v1.1/:
    src/new_feature.py
    tests/test_new_feature.py
    docs/CHANGELOG.md
```

**What You Learned:**
- Compare works between any two directories (not just versioned ones)
- Shows files that are identical, different, or unique to each directory
- Great for verifying backup integrity or migration completeness

---

## Example 6: Track Changes Over Time with Manifest Diffs

**Scenario:** You want to track what changed in your project between Monday and Friday.

**Steps:**
```bash
# Monday: Create baseline
python hashguard.py init ./project
cp ./project/.hashguard.json ~/manifests/monday.json

# Friday: Create new manifest
python hashguard.py init ./project
cp ./project/.hashguard.json ~/manifests/friday.json

# Compare the two manifests
python hashguard.py diff ~/manifests/monday.json ~/manifests/friday.json
```

**Expected Output:**
```
Manifest Diff
  Manifest 1: monday.json (created: 2026-02-03T09:00:00Z)
  Manifest 2: friday.json (created: 2026-02-07T17:00:00Z)

  Unchanged: 38
  Modified:  4
  Added:     2
  Deleted:   1

  Modified files:
    [MOD] src/main.py
    [MOD] src/database.py
    [MOD] config/settings.json
    [MOD] tests/test_main.py

  Added files:
    [ADD] src/new_module.py
    [ADD] tests/test_new_module.py

  Deleted files:
    [DEL] src/deprecated_module.py
```

**What You Learned:**
- Manifest diffs compare two saved snapshots
- Shows the exact creation timestamps of each manifest
- Useful for weekly audits, deployment tracking, and compliance

---

## Example 7: Watch Mode - Real-Time Monitoring

**Scenario:** You want to monitor a directory for any file changes in real-time.

**Steps:**
```bash
# Start watching (default 5-second interval)
python hashguard.py watch ./sensitive_configs

# Or with faster polling
python hashguard.py watch ./sensitive_configs --interval 2
```

**Expected Output:**
```
[OK] Manifest loaded. Watching for changes...
[*] Monitoring: /path/to/sensitive_configs
[*] Interval: 5.0s
[*] Press Ctrl+C to stop

[!] CHANGES DETECTED at 2026-02-07T15:30:05Z: 1 modified, 0 added, 0 deleted
    [MOD] database.yml

[!] CHANGES DETECTED at 2026-02-07T15:31:10Z: 0 modified, 1 added, 0 deleted
    [ADD] temp_backup.sql

[OK] Watch stopped.
```

**What You Learned:**
- Watch mode creates a manifest if one doesn't exist
- After detecting changes, it automatically updates the manifest
- Press Ctrl+C to stop watching
- Great for monitoring config directories, deployment folders, or sensitive paths

---

## Example 8: Generate Integrity Reports

**Scenario:** You need a formal integrity report for compliance or documentation.

**Steps:**
```bash
# Text report to terminal
python hashguard.py report ./production_app

# Markdown report saved to file
python hashguard.py report ./production_app --format markdown --output integrity_report.md

# JSON report for automated processing
python hashguard.py report ./production_app --format json --output report.json
```

**Expected Text Output:**
```
======================================================================
  HASHGUARD INTEGRITY REPORT
======================================================================

  Directory:  /path/to/production_app
  Generated:  2026-02-07T15:00:00Z
  Algorithm:  sha256
  Manifest:   Yes

  SUMMARY
  ----------------------------------------
  Total Files:  87
  Total Size:   2.3 MB
  File Types:   8
  Scan Errors:  0

  VERIFICATION: [OK] Clean
  ----------------------------------------
  Unchanged:  87
  Modified:   0
  Added:      0
  Deleted:    0

  FILE TYPES:
  ----------------------------------------
    .py                    42 files
    .json                  15 files
    .md                     8 files
    .txt                    7 files
    .yml                    6 files
    .html                   5 files
    .css                    3 files
    (no extension)          1 files

======================================================================
  Generated by HashGuard v1.0.0
======================================================================
```

**What You Learned:**
- Three output formats: text (human-readable), JSON (machine-readable), markdown (documentation)
- Reports include file type breakdown, verification status, and complete file listing
- Save to file with `--output` or pipe to other tools

---

## Example 9: Python API - Automated Integrity Checks

**Scenario:** You want to integrate HashGuard into your Python automation scripts.

**Steps:**
```python
import sys
sys.path.insert(0, "C:/Users/logan/OneDrive/Documents/AutoProjects/HashGuard")
from hashguard import HashGuard
from pathlib import Path

# Initialize with default settings
guard = HashGuard()

# Create manifest for a project
project = Path("./my_project")
manifest = guard.init_manifest(project)
print(f"Tracked {manifest['stats']['total_files']} files")
print(f"Total size: {manifest['stats']['total_size_human']}")

# Verify integrity
result = guard.verify(project)
if result["clean"]:
    print("[OK] All files intact!")
else:
    print(f"[!] Changes detected:")
    print(f"    Modified: {result['summary']['modified']}")
    print(f"    Added: {result['summary']['added']}")
    print(f"    Deleted: {result['summary']['deleted']}")
    
    for mod in result["modified"]:
        print(f"    Changed: {mod['file']}")

# Hash a specific file
file_hash = guard.hash_file(Path("important_config.json"))
print(f"Config hash: {file_hash}")

# Use different algorithm
guard_512 = HashGuard(algorithm="sha512")
secure_hash = guard_512.hash_file(Path("sensitive_data.enc"))
print(f"SHA-512: {secure_hash}")
```

**Expected Output:**
```
Tracked 42 files
Total size: 1.2 MB
[OK] All files intact!
Config hash: a1b2c3d4e5f6...
SHA-512: 0123456789abcdef...
```

**What You Learned:**
- The Python API mirrors the CLI functionality exactly
- Use `HashGuard()` for SHA-256, or pass `algorithm="sha512"` for others
- All methods return dictionaries for easy integration
- Works great with existing Team Brain tools

---

## Example 10: Production Deployment Verification

**Scenario:** Full deployment workflow — snapshot before, deploy, verify after.

**Steps:**
```bash
#!/bin/bash
# deployment_verify.sh - Full deployment integrity workflow

PROJECT_DIR="/var/www/myapp"
MANIFESTS_DIR="/var/backups/manifests"
DATE=$(date +%Y%m%d_%H%M%S)

# Step 1: Pre-deployment snapshot
echo "=== Step 1: Pre-deployment snapshot ==="
python hashguard.py init $PROJECT_DIR
cp $PROJECT_DIR/.hashguard.json $MANIFESTS_DIR/pre_deploy_$DATE.json
echo "Pre-deployment manifest saved"

# Step 2: Deploy (your deployment process here)
echo "=== Step 2: Deploying... ==="
# rsync, git pull, docker deploy, etc.

# Step 3: Post-deployment snapshot
echo "=== Step 3: Post-deployment snapshot ==="
python hashguard.py init $PROJECT_DIR
cp $PROJECT_DIR/.hashguard.json $MANIFESTS_DIR/post_deploy_$DATE.json

# Step 4: Compare before and after
echo "=== Step 4: Deployment diff ==="
python hashguard.py diff \
    $MANIFESTS_DIR/pre_deploy_$DATE.json \
    $MANIFESTS_DIR/post_deploy_$DATE.json

# Step 5: Generate report
echo "=== Step 5: Integrity report ==="
python hashguard.py report $PROJECT_DIR \
    --format markdown \
    --output $MANIFESTS_DIR/deploy_report_$DATE.md

echo "=== Deployment verification complete ==="
```

**Expected Output:**
```
=== Step 1: Pre-deployment snapshot ===
[OK] Manifest created: /var/www/myapp/.hashguard.json
     Files tracked: 128
Pre-deployment manifest saved
=== Step 2: Deploying... ===
=== Step 3: Post-deployment snapshot ===
[OK] Manifest created: /var/www/myapp/.hashguard.json
     Files tracked: 131
=== Step 4: Deployment diff ===
Manifest Diff
  Unchanged: 125
  Modified:  3
  Added:     3
  Deleted:   0
=== Step 5: Integrity report ===
[OK] Report saved to: /var/backups/manifests/deploy_report_20260207_150000.md
=== Deployment verification complete ===
```

**What You Learned:**
- HashGuard integrates naturally into deployment scripts
- Save manifests at key points in time for comparison
- Generate reports for audit trails
- The diff shows exactly what changed during deployment
- Non-zero exit codes make it easy to abort on unexpected changes

---

## Bonus: CI/CD Integration

```yaml
# .github/workflows/integrity.yml
name: Integrity Check
on: [push]
jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - name: Verify file integrity
        run: |
          python hashguard.py verify . || echo "Changes detected"
```

---

**More examples? Check [CHEAT_SHEET.txt](CHEAT_SHEET.txt) for quick command reference.**
