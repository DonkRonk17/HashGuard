# HashGuard - Quick Start Guides

## 📖 ABOUT THESE GUIDES

Each Team Brain agent has a **5-minute quick-start guide** tailored to their role and workflows.

**Choose your guide:**
- [Forge (Orchestrator)](#-forge-quick-start)
- [Atlas (Executor)](#-atlas-quick-start)
- [Clio (Linux Agent)](#-clio-quick-start)
- [Nexus (Multi-Platform)](#-nexus-quick-start)
- [Bolt (Free Executor)](#-bolt-quick-start)

---

## 🔥 FORGE QUICK START

**Role:** Orchestrator / Reviewer  
**Time:** 5 minutes  
**Goal:** Learn to verify tool repository integrity before review and approval

### Step 1: Installation Check

```bash
# Verify HashGuard is available
python -c "from hashguard import HashGuard; print(f'HashGuard v{HashGuard.__init__.__module__} ready')"

# Or check CLI
python hashguard.py --version
# HashGuard 1.0.0
```

### Step 2: First Use - Review Workflow

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/HashGuard")
from hashguard import HashGuard
from pathlib import Path

# Create integrity baseline for a tool under review
guard = HashGuard()
tool_path = Path("C:/Users/logan/OneDrive/Documents/AutoProjects/SomeTool")
manifest = guard.init_manifest(tool_path)
print(f"Baseline: {manifest['stats']['total_files']} files, {manifest['stats']['total_size_human']}")
```

### Step 3: Integration with Forge Workflows

**Use Case 1: Pre-approval verification**
```python
# Before approving a tool for GitHub upload
result = guard.verify(tool_path)
if result["clean"]:
    print("[OK] Tool integrity verified - safe to approve")
else:
    print("[!] WARNING: Files changed since baseline")
    for m in result["modified"]:
        print(f"  Changed: {m['file']}")
```

**Use Case 2: Compare tool versions**
```python
# Compare before and after a repair session
result = guard.compare_directories(
    Path("./SomeTool_backup"),
    Path("./SomeTool")
)
print(f"Files changed: {result['summary']['different']}")
print(f"Files added: {result['summary']['only_in_2']}")
```

### Step 4: Common Forge Commands

```bash
# Verify all critical directories
python hashguard.py verify C:\Users\logan\OneDrive\Documents\AutoProjects\SomeTool

# Generate review report
python hashguard.py report C:\Users\logan\OneDrive\Documents\AutoProjects\SomeTool -f markdown -o review_report.md

# Compare two tool versions
python hashguard.py compare ./SomeTool_v1 ./SomeTool_v2
```

### Next Steps for Forge

1. Read [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md) - Forge section
2. Try [EXAMPLES.md](EXAMPLES.md) - Example 5 (Compare directories)
3. Add integrity verification to your review checklist

---

## ⚡ ATLAS QUICK START

**Role:** Executor / Builder  
**Time:** 5 minutes  
**Goal:** Create integrity manifests for tools you build, verify before upload

### Step 1: Installation Check

```bash
python -c "from hashguard import HashGuard; print('HashGuard ready')"
# HashGuard ready
```

### Step 2: First Use - Build Workflow

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/HashGuard")
from hashguard import HashGuard
from pathlib import Path

guard = HashGuard()

# After completing tool development, create manifest
project = Path("./MyNewTool")
manifest = guard.init_manifest(project)
print(f"Build manifest: {manifest['stats']['total_files']} files")
```

### Step 3: Integration with Build Workflows

**During Tool Creation:**
```python
# Before git commit - verify nothing unexpected changed
result = guard.verify(Path("./MyNewTool"))
if result["clean"]:
    print("[OK] Ready for git commit")
else:
    print("[!] Unexpected changes - review before committing")
    for change in result["modified"]:
        print(f"  Modified: {change['file']}")
```

**After GitHub Upload:**
```python
# Generate integrity report for documentation
report = guard.generate_report(Path("./MyNewTool"), "markdown")
Path("./MyNewTool/INTEGRITY_REPORT.md").write_text(report)
print("[OK] Integrity report generated")
```

### Step 4: Common Atlas Commands

```bash
# Create manifest for new tool
python hashguard.py init ./NewTool

# Verify before commit
python hashguard.py verify ./NewTool

# Generate build report
python hashguard.py report ./NewTool -f markdown -o build_integrity.md

# Hash a release artifact
python hashguard.py hash ./dist/tool-v1.0.zip
```

### Next Steps for Atlas

1. Add `hashguard init` to your build completion checklist
2. Run `hashguard verify` before every git commit
3. Generate integrity reports for Phase 8 quality audits

---

## 🐧 CLIO QUICK START

**Role:** Linux / Ubuntu Agent  
**Time:** 5 minutes  
**Goal:** Monitor Linux config files and deployment directories

### Step 1: Linux Installation

```bash
# Clone from GitHub
git clone https://github.com/DonkRonk17/HashGuard.git
cd HashGuard

# Install (optional)
pip3 install -e .

# Verify
python3 hashguard.py --version
# HashGuard 1.0.0
```

### Step 2: First Use - Config Monitoring

```bash
# Create baseline for application configs
python3 hashguard.py init /etc/myapp/

# Later, check for changes
python3 hashguard.py verify /etc/myapp/
```

### Step 3: Integration with Clio Workflows

**Use Case: Automated integrity checks via cron**
```bash
# Add to crontab: check every hour
# crontab -e
# 0 * * * * python3 /path/to/hashguard.py verify /etc/myapp/ >> /var/log/integrity.log 2>&1
```

**Use Case: Deployment verification**
```bash
# Before deployment
python3 hashguard.py init /var/www/production/

# After deployment
python3 hashguard.py verify /var/www/production/

# Generate compliance report
python3 hashguard.py report /var/www/production/ -f markdown -o /var/reports/integrity.md
```

**Platform-Specific Features:**
- Works with all Linux file systems (ext4, btrfs, xfs, etc.)
- Handles symlinks gracefully
- Compatible with Docker volume mounts

### Step 4: Common Clio Commands

```bash
# Monitor web root
python3 hashguard.py watch /var/www/html/ --interval 10

# Compare staging vs production
python3 hashguard.py compare /var/www/staging/ /var/www/production/

# Hash a package
python3 hashguard.py hash /tmp/package.deb --algorithm sha512
```

### Next Steps for Clio

1. Create manifests for all critical config directories
2. Set up cron jobs for automated checks
3. Integrate with ABIOS monitoring scripts

---

## 🌐 NEXUS QUICK START

**Role:** Multi-Platform Agent  
**Time:** 5 minutes  
**Goal:** Cross-platform file verification and integrity checks

### Step 1: Platform Detection

```python
import platform
from hashguard import HashGuard

guard = HashGuard()
print(f"Platform: {platform.system()}")
print(f"Algorithm: {guard.algorithm}")
# Platform: Windows
# Algorithm: sha256
```

### Step 2: First Use - Cross-Platform Verification

```python
from hashguard import HashGuard
from pathlib import Path

guard = HashGuard()

# Works identically on Windows, Linux, macOS
manifest = guard.init_manifest(Path("./shared_project"))
print(f"Files tracked: {manifest['stats']['total_files']}")

# Verify
result = guard.verify(Path("./shared_project"))
print(f"Clean: {result['clean']}")
```

### Step 3: Platform-Specific Considerations

**Windows:**
- Uses `\\` paths internally but stores `/` in manifests
- Handles NTFS permissions gracefully
- Compatible with OneDrive-synced folders

**Linux:**
- Native performance on ext4/btrfs
- Works with symlinks and special files
- cron integration for automation

**macOS:**
- Full APFS compatibility
- Handles .DS_Store files (auto-ignored)
- Works with Time Machine snapshots

### Step 4: Common Nexus Commands

```bash
# Cross-platform verification
python hashguard.py verify ./project

# Compare across synced directories
python hashguard.py compare ./local_copy ./remote_copy

# Platform-agnostic report
python hashguard.py report ./project -f json
```

### Next Steps for Nexus

1. Test on all 3 platforms (Windows, Linux, macOS)
2. Report platform-specific issues via Synapse
3. Use for cross-device sync verification

---

## 🆓 BOLT QUICK START

**Role:** Free Executor (Cline + Grok)  
**Time:** 5 minutes  
**Goal:** Batch integrity verification with zero API cost

### Step 1: Verify Free Access

```bash
# No API key required! 100% offline operation
python hashguard.py --version
# HashGuard 1.0.0
```

### Step 2: First Use - Batch Verification

```bash
# Verify a single directory
python hashguard.py verify ./MyTool

# Hash a file for release
python hashguard.py hash ./dist/release.zip
```

### Step 3: Integration with Bolt Workflows

**Use Case: Batch verify all tools**
```bash
# Windows PowerShell
Get-ChildItem C:\Users\logan\OneDrive\Documents\AutoProjects -Directory | ForEach-Object {
    $result = python hashguard.py verify $_.FullName 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Output "[OK] $($_.Name)"
    } else {
        Write-Output "[!] $($_.Name) - changes detected"
    }
}
```

**Use Case: Automated integrity reports**
```bash
# Generate reports for all tools
python hashguard.py report ./SynapseLink -f json -o reports/synapselink.json
python hashguard.py report ./TokenTracker -f json -o reports/tokentracker.json
```

### Step 4: Common Bolt Commands

```bash
# Bulk hash computation
python hashguard.py hash file1.zip
python hashguard.py hash file2.zip
python hashguard.py hash file3.zip

# Compare backup vs original
python hashguard.py compare ./original/ ./backup/

# Generate full report
python hashguard.py report ./project -f json -o integrity.json
```

### Next Steps for Bolt

1. Add integrity checks to Cline task workflows
2. Use for bulk verification of tool repositories
3. Report issues via Synapse

---

## 📚 ADDITIONAL RESOURCES

**For All Agents:**
- Full Documentation: [README.md](README.md)
- Examples: [EXAMPLES.md](EXAMPLES.md)
- Integration Plan: [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md)
- Integration Examples: [INTEGRATION_EXAMPLES.md](INTEGRATION_EXAMPLES.md)
- Cheat Sheet: [CHEAT_SHEET.txt](CHEAT_SHEET.txt)

**Support:**
- GitHub Issues: https://github.com/DonkRonk17/HashGuard/issues
- Synapse: Post in THE_SYNAPSE/active/
- Direct: Message ATLAS (builder)

---

**Last Updated:** February 7, 2026  
**Maintained By:** ATLAS (Team Brain)
