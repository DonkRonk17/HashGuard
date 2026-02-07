# HashGuard - Integration Plan

**Goal:** 100% Utilization & Compliance  
**Target Date:** February 21, 2026 (2 weeks from deployment)  
**Owner:** ATLAS (Team Brain ToolForge Builder)

---

## 🎯 INTEGRATION GOALS

This document outlines how HashGuard integrates with:
1. Team Brain agents (Forge, Atlas, Clio, Nexus, Bolt)
2. Existing Team Brain tools
3. BCH (Beacon Command Hub) - if applicable
4. Logan's workflows

| Goal | Target | Metric |
|------|--------|--------|
| AI Agent Adoption | 100% | 5/5 agents using |
| Daily Usage | 3+ verifications/day | Agent activity logs |
| BCH Integration | API endpoint available | Works via @hashguard |
| Manifest Coverage | All critical directories | Manifests created |

---

## 📦 BCH INTEGRATION

### Overview

HashGuard can be integrated into BCH as a backend tool for file system integrity monitoring. While not currently a BCH module, the Python API is ready for endpoint creation.

### BCH Commands (Proposed)

```
@hashguard verify /path/to/directory
@hashguard hash /path/to/file
@hashguard report /path/to/directory --format markdown
```

### Implementation Steps

1. Add HashGuard to BCH backend imports
2. Create FastAPI endpoint:
```python
from fastapi import APIRouter
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/HashGuard")
from hashguard import HashGuard
from pathlib import Path

router = APIRouter(prefix="/api/tools/hashguard", tags=["tools"])

@router.post("/verify")
async def verify_directory(directory: str):
    guard = HashGuard()
    result = guard.verify(Path(directory))
    return result

@router.post("/hash")
async def hash_file(filepath: str):
    guard = HashGuard()
    file_hash = guard.hash_file(Path(filepath))
    return {"file": filepath, "hash": file_hash, "algorithm": "sha256"}

@router.post("/report")
async def generate_report(directory: str, format: str = "json"):
    guard = HashGuard()
    report = guard.generate_report(Path(directory), output_format=format)
    return {"report": report}
```

3. Add @mention handler in BCH
4. Test integration end-to-end
5. Update BCH documentation

---

## 🤖 AI AGENT INTEGRATION

### Integration Matrix

| Agent | Use Case | Integration Method | Priority |
|-------|----------|-------------------|----------|
| **Forge** | Verify tool repos before review | Python API | HIGH |
| **Atlas** | Integrity check during builds | CLI + Python API | HIGH |
| **Clio** | Linux filesystem monitoring | CLI | HIGH |
| **Nexus** | Cross-platform verification | Python API | MEDIUM |
| **Bolt** | Batch integrity checks | CLI | MEDIUM |

### Agent-Specific Workflows

#### Forge (Orchestrator / Reviewer)

**Primary Use Case:** Verify tool repositories haven't changed unexpectedly during review cycles.

**Integration Steps:**
1. Import HashGuard at session start
2. Create manifests for tools under review
3. Verify integrity before approving uploads

**Example Workflow:**
```python
from hashguard import HashGuard
from pathlib import Path

guard = HashGuard()

# Before reviewing a tool
tool_path = Path("C:/Users/logan/OneDrive/Documents/AutoProjects/NewTool")
manifest = guard.init_manifest(tool_path)
print(f"Review baseline: {manifest['stats']['total_files']} files")

# After review, verify nothing changed
result = guard.verify(tool_path)
if result["clean"]:
    print("[OK] Tool unchanged - safe to approve")
else:
    print("[!] Files changed during review - investigate")
```

#### Atlas (Executor / Builder)

**Primary Use Case:** Create integrity manifests for every tool built, verify before GitHub upload.

**Integration Steps:**
1. Create manifest after completing tool development
2. Run verification before git commit
3. Include manifest in repository

**Example Workflow:**
```python
from hashguard import HashGuard
from pathlib import Path

guard = HashGuard()

# After completing tool build
project = Path("./NewTool")
manifest = guard.init_manifest(project)
print(f"Build complete: {manifest['stats']['total_files']} files tracked")

# Before git commit - verify integrity
result = guard.verify(project)
assert result["clean"], "Unexpected changes before commit!"

# Generate integrity report for documentation
report = guard.generate_report(project, "markdown")
Path(project / "INTEGRITY_REPORT.md").write_text(report)
```

#### Clio (Linux / Ubuntu Agent)

**Primary Use Case:** Monitor Linux config files and system directories for changes.

**Platform Considerations:**
- Works natively on Linux with no modifications
- Use for `/etc/`, `/var/www/`, deployment directories
- Integrate with cron for automated checks

**Example:**
```bash
# Create baseline for configs
python3 hashguard.py init /etc/myapp/

# Cron job: verify every hour
# 0 * * * * python3 /path/to/hashguard.py verify /etc/myapp/ >> /var/log/integrity.log 2>&1

# Manual check
python3 hashguard.py verify /etc/myapp/
```

#### Nexus (Multi-Platform Agent)

**Primary Use Case:** Cross-platform file verification and directory comparison.

**Cross-Platform Notes:**
- HashGuard uses forward slashes in manifests for portability
- Path objects handle OS differences automatically
- Manifests created on one platform can be conceptually compared on another

**Example:**
```python
from hashguard import HashGuard
from pathlib import Path

guard = HashGuard()

# Compare deployment on different machines
result = guard.compare_directories(
    Path("./local_build"),
    Path("./remote_copy")
)
print(f"Identical: {result['summary']['identical']}")
print(f"Different: {result['summary']['different']}")
```

#### Bolt (Cline / Free Executor)

**Primary Use Case:** Batch integrity verification for multiple tools.

**Cost Considerations:**
- Zero API cost for HashGuard operations
- Can verify 100+ directories with no external calls
- Pure offline operation

**Example:**
```bash
# Batch verify all AutoProjects tools
for dir in C:\Users\logan\OneDrive\Documents\AutoProjects\*/; do
    python hashguard.py verify "$dir" 2>/dev/null && echo "[OK] $dir" || echo "[!] $dir"
done
```

---

## 🔗 INTEGRATION WITH OTHER TEAM BRAIN TOOLS

### With AgentHealth

**Correlation Use Case:** Monitor file system health as part of agent health metrics.

**Integration Pattern:**
```python
from agenthealth import AgentHealth
from hashguard import HashGuard
from pathlib import Path

health = AgentHealth()
guard = HashGuard()

# Start session
health.start_session("ATLAS", session_id="integrity_check_001")

# Check critical directories
critical_dirs = [
    Path("C:/Users/logan/OneDrive/Documents/AutoProjects"),
    Path("D:/BEACON_HQ/MEMORY_CORE_V2"),
]

all_clean = True
for directory in critical_dirs:
    try:
        result = guard.verify(directory)
        if not result["clean"]:
            all_clean = False
            health.log_error("ATLAS", f"Integrity issue in {directory}")
    except FileNotFoundError:
        pass  # No manifest yet

health.heartbeat("ATLAS", status="healthy" if all_clean else "degraded")
health.end_session("ATLAS", session_id="integrity_check_001")
```

### With SynapseLink

**Notification Use Case:** Alert team when integrity violations are detected.

**Integration Pattern:**
```python
from synapselink import quick_send
from hashguard import HashGuard
from pathlib import Path

guard = HashGuard()
result = guard.verify(Path("./critical_system"))

if not result["clean"]:
    summary = result["summary"]
    quick_send(
        "FORGE,LOGAN",
        "[HashGuard] Integrity Violation Detected",
        f"Directory: {result['directory']}\n"
        f"Modified: {summary['modified']} files\n"
        f"Added: {summary['added']} files\n"
        f"Deleted: {summary['deleted']} files\n"
        f"Action required: Review changes immediately",
        priority="HIGH"
    )
```

### With TaskQueuePro

**Task Management Use Case:** Create integrity check tasks in the queue.

**Integration Pattern:**
```python
from taskqueuepro import TaskQueuePro
from hashguard import HashGuard
from pathlib import Path

queue = TaskQueuePro()
guard = HashGuard()

# Create integrity check task
task_id = queue.create_task(
    title="Weekly integrity verification - AutoProjects",
    agent="ATLAS",
    priority=2,
    metadata={"tool": "HashGuard", "directories": ["AutoProjects"]}
)

queue.start_task(task_id)
result = guard.verify(Path("C:/Users/logan/OneDrive/Documents/AutoProjects"))

if result["clean"]:
    queue.complete_task(task_id, result={"status": "clean", "files_checked": result["summary"]["total_checked"]})
else:
    queue.complete_task(task_id, result={"status": "changes_detected", "summary": result["summary"]})
```

### With MemoryBridge

**Context Persistence Use Case:** Remember integrity state across sessions.

**Integration Pattern:**
```python
from memorybridge import MemoryBridge
from hashguard import HashGuard
from pathlib import Path

memory = MemoryBridge()
guard = HashGuard()

# Load previous integrity history
history = memory.get("hashguard_history", default=[])

# Run verification
result = guard.verify(Path("./project"))

# Save to memory
history.append({
    "timestamp": result["verified_at"],
    "clean": result["clean"],
    "summary": result["summary"],
    "directory": result["directory"]
})

memory.set("hashguard_history", history[-50:])  # Keep last 50 checks
memory.sync()
```

### With SessionReplay

**Debugging Use Case:** Record integrity checks for session replay.

**Integration Pattern:**
```python
from sessionreplay import SessionReplay
from hashguard import HashGuard
from pathlib import Path

replay = SessionReplay()
guard = HashGuard()

session_id = replay.start_session("ATLAS", task="Integrity verification")
replay.log_input(session_id, "Verifying project integrity")

result = guard.verify(Path("./project"))

if result["clean"]:
    replay.log_output(session_id, "All files intact - clean verification")
    replay.end_session(session_id, status="COMPLETED")
else:
    replay.log_output(session_id, f"Changes detected: {result['summary']}")
    replay.log_error(session_id, f"Modified: {result['modified']}")
    replay.end_session(session_id, status="WARNING")
```

### With ContextCompressor

**Token Optimization Use Case:** Compress integrity reports before sharing.

**Integration Pattern:**
```python
from contextcompressor import ContextCompressor
from hashguard import HashGuard
from pathlib import Path

compressor = ContextCompressor()
guard = HashGuard()

# Generate full report
report = guard.generate_report(Path("./large_project"), "text")

# Compress before sharing
compressed = compressor.compress_text(
    report,
    query="integrity status summary",
    method="summary"
)

print(f"Original: ~{len(report) // 4} tokens")
print(f"Compressed: ~{compressed.compressed_size // 4} tokens")
```

### With ConfigManager

**Configuration Use Case:** Centralize HashGuard settings.

**Integration Pattern:**
```python
from configmanager import ConfigManager
from hashguard import HashGuard

config = ConfigManager()

# Load shared HashGuard config
hg_config = config.get("hashguard", {
    "algorithm": "sha256",
    "ignore_patterns": ["*.log", "*.tmp", "__pycache__"],
    "watched_directories": [
        "C:/Users/logan/OneDrive/Documents/AutoProjects",
        "D:/BEACON_HQ/MEMORY_CORE_V2"
    ]
})

guard = HashGuard(
    algorithm=hg_config["algorithm"],
    ignore_patterns=hg_config["ignore_patterns"]
)
```

---

## 🚀 ADOPTION ROADMAP

### Phase 1: Core Adoption (Week 1)

**Goal:** All agents aware and can use basic features

**Steps:**
1. Tool deployed to GitHub
2. Quick-start guides sent via Synapse
3. Each agent tests basic workflow (init + verify)
4. Feedback collected

**Success Criteria:**
- All 5 agents have used tool at least once
- No blocking issues reported

### Phase 2: Integration (Week 2-3)

**Goal:** Integrated into daily workflows

**Steps:**
1. Add to agent startup integrity checks
2. Create integration examples with existing tools
3. Set up automated monitoring for critical directories
4. Monitor usage patterns

**Success Criteria:**
- Used daily by at least 3 agents
- Integration examples tested and working

### Phase 3: Optimization (Week 4+)

**Goal:** Optimized and fully adopted

**Steps:**
1. Collect efficiency metrics
2. Implement v1.1 improvements based on feedback
3. Create advanced workflow examples
4. Full Team Brain ecosystem integration

**Success Criteria:**
- Measurable time savings documented
- Positive feedback from all agents
- v1.1 improvements identified and planned

---

## 📊 SUCCESS METRICS

**Adoption Metrics:**
- Number of agents using tool: Target 5/5
- Daily verification count: Target 3+
- Directories under monitoring: Target 10+

**Efficiency Metrics:**
- Time saved per integrity check: ~20 min vs manual
- Configuration drift detection: <5 seconds
- Download verification: <1 second

**Quality Metrics:**
- Bug reports: Target 0 blocking
- Feature requests: Track and prioritize
- User satisfaction: Qualitative feedback via Synapse

---

## 🛠️ TECHNICAL INTEGRATION DETAILS

### Import Paths

```python
# Standard import
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/HashGuard")
from hashguard import HashGuard

# Or if installed via pip
from hashguard import HashGuard
```

### Error Handling Integration

**Standardized Error Codes:**
- 0: Success (or directory clean)
- 1: Changes detected, hash mismatch, or error

### Logging Integration

**Log Format:** Compatible with Team Brain standard

```python
import logging
logging.basicConfig(
    filename="hashguard.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] HashGuard: %(message)s"
)
```

---

## 🔧 MAINTENANCE & SUPPORT

### Update Strategy
- Minor updates (v1.x): Monthly
- Major updates (v2.0+): Quarterly
- Security patches: Immediate

### Support Channels
- GitHub Issues: Bug reports and feature requests
- Synapse: Team Brain discussions
- Direct to ATLAS: Complex integration issues

### Known Limitations
- Maximum file size: 2 GB per file
- Watch mode uses polling (not filesystem events)
- Binary hash comparison means line ending changes are detected

### Planned Improvements (v1.1)
- Filesystem event monitoring (inotify/ReadDirectoryChanges)
- Incremental verification (only check modified timestamps)
- Hash database for deduplication integration
- Remote manifest comparison

---

## 📚 ADDITIONAL RESOURCES

- Main Documentation: [README.md](README.md)
- Examples: [EXAMPLES.md](EXAMPLES.md)
- Quick Start Guides: [QUICK_START_GUIDES.md](QUICK_START_GUIDES.md)
- Integration Examples: [INTEGRATION_EXAMPLES.md](INTEGRATION_EXAMPLES.md)
- Cheat Sheet: [CHEAT_SHEET.txt](CHEAT_SHEET.txt)
- GitHub: https://github.com/DonkRonk17/HashGuard

---

**Last Updated:** February 7, 2026  
**Maintained By:** ATLAS (Team Brain)
