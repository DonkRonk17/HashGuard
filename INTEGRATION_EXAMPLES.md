# HashGuard - Integration Examples

## 🎯 INTEGRATION PHILOSOPHY

HashGuard is designed to work seamlessly with other Team Brain tools. This document provides **copy-paste-ready code examples** for common integration patterns.

---

## 📚 TABLE OF CONTENTS

1. [Pattern 1: HashGuard + AgentHealth](#pattern-1-hashguard--agenthealth)
2. [Pattern 2: HashGuard + SynapseLink](#pattern-2-hashguard--synapselink)
3. [Pattern 3: HashGuard + TaskQueuePro](#pattern-3-hashguard--taskqueuepro)
4. [Pattern 4: HashGuard + MemoryBridge](#pattern-4-hashguard--memorybridge)
5. [Pattern 5: HashGuard + SessionReplay](#pattern-5-hashguard--sessionreplay)
6. [Pattern 6: HashGuard + ContextCompressor](#pattern-6-hashguard--contextcompressor)
7. [Pattern 7: HashGuard + ConfigManager](#pattern-7-hashguard--configmanager)
8. [Pattern 8: HashGuard + CollabSession](#pattern-8-hashguard--collabsession)
9. [Pattern 9: Multi-Tool Integrity Workflow](#pattern-9-multi-tool-integrity-workflow)
10. [Pattern 10: Full Team Brain Integrity Stack](#pattern-10-full-team-brain-integrity-stack)

---

## Pattern 1: HashGuard + AgentHealth

**Use Case:** Correlate file system integrity with agent health monitoring

**Why:** Detect when file changes cause agent issues; monitor critical directory health as part of system health.

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")

from HashGuard.hashguard import HashGuard
from AgentHealth.agenthealth import AgentHealth
from pathlib import Path

# Initialize both tools
health = AgentHealth()
guard = HashGuard()

# Start session
session_id = "integrity_check_001"
health.start_session("ATLAS", session_id=session_id)

try:
    # Check critical directories
    directories = [
        Path("C:/Users/logan/OneDrive/Documents/AutoProjects"),
    ]
    
    all_clean = True
    for directory in directories:
        try:
            result = guard.verify(directory)
            if not result["clean"]:
                all_clean = False
                health.log_error("ATLAS", 
                    f"Integrity issue in {directory}: "
                    f"{result['summary']['modified']} modified")
        except FileNotFoundError:
            pass  # No manifest yet
    
    # Report health status
    health.heartbeat("ATLAS", 
        status="healthy" if all_clean else "degraded")
    
except Exception as e:
    health.log_error("ATLAS", str(e))

finally:
    health.end_session("ATLAS", session_id=session_id)
```

**Result:** File integrity status is part of agent health monitoring.

---

## Pattern 2: HashGuard + SynapseLink

**Use Case:** Notify Team Brain when integrity violations are detected

**Why:** Keep team informed of file system changes automatically, especially for critical directories.

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")

from HashGuard.hashguard import HashGuard
from SynapseLink.synapselink import quick_send
from pathlib import Path

guard = HashGuard()

# Verify critical directory
result = guard.verify(Path("./critical_configs"))

# Notify based on result
if not result["clean"]:
    summary = result["summary"]
    
    # Build alert message
    details = f"Directory: {result['directory']}\n"
    details += f"Modified: {summary['modified']} files\n"
    details += f"Added: {summary['added']} files\n"
    details += f"Deleted: {summary['deleted']} files\n"
    
    if result["modified"]:
        details += "\nChanged files:\n"
        for m in result["modified"]:
            details += f"  - {m['file']}\n"
    
    quick_send(
        "FORGE,LOGAN",
        "[HashGuard] Integrity Alert",
        details,
        priority="HIGH"
    )
    print("[!] Alert sent to team")
else:
    # Optional: periodic clean status
    quick_send(
        "TEAM",
        "[HashGuard] Integrity OK",
        f"All {summary['unchanged']} files verified clean.",
        priority="LOW"
    )
```

**Result:** Team stays informed of integrity status without manual checking.

---

## Pattern 3: HashGuard + TaskQueuePro

**Use Case:** Manage integrity checks as tracked tasks

**Why:** Ensure integrity verification happens systematically, with tracking and accountability.

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")

from HashGuard.hashguard import HashGuard
from TaskQueuePro.taskqueuepro import TaskQueuePro
from pathlib import Path

queue = TaskQueuePro()
guard = HashGuard()

# Create integrity check task
task_id = queue.create_task(
    title="Weekly integrity verification - All tools",
    agent="ATLAS",
    priority=2,
    metadata={"tool": "HashGuard", "scope": "AutoProjects"}
)

# Start task
queue.start_task(task_id)

try:
    # Verify directory
    result = guard.verify(Path("./MyProject"))
    
    # Complete task with results
    queue.complete_task(
        task_id,
        result={
            "status": "clean" if result["clean"] else "changes_detected",
            "files_checked": result["summary"]["total_checked"],
            "modifications": result["summary"]["modified"],
        }
    )
    
except Exception as e:
    queue.fail_task(task_id, error=str(e))
```

**Result:** Integrity checks are tracked as tasks with full accountability.

---

## Pattern 4: HashGuard + MemoryBridge

**Use Case:** Persist integrity history across sessions

**Why:** Track integrity trends over time; detect gradual drift; remember which directories need attention.

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")

from HashGuard.hashguard import HashGuard
from MemoryBridge.memorybridge import MemoryBridge
from pathlib import Path

memory = MemoryBridge()
guard = HashGuard()

# Load integrity history
history = memory.get("hashguard_history", default=[])

# Run verification
result = guard.verify(Path("./project"))

# Save to memory
entry = {
    "timestamp": result["verified_at"],
    "directory": result["directory"],
    "clean": result["clean"],
    "summary": result["summary"],
}
history.append(entry)

# Keep last 100 entries
memory.set("hashguard_history", history[-100:])
memory.sync()

# Analyze trends
clean_count = sum(1 for h in history if h["clean"])
total_count = len(history)
print(f"Integrity score: {clean_count}/{total_count} clean checks "
      f"({clean_count/total_count*100:.0f}%)")
```

**Result:** Historical integrity data persisted for trend analysis.

---

## Pattern 5: HashGuard + SessionReplay

**Use Case:** Record integrity verification sessions for debugging

**Why:** When integrity issues are found, the full context is captured for investigation.

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")

from HashGuard.hashguard import HashGuard
from SessionReplay.sessionreplay import SessionReplay
from pathlib import Path

replay = SessionReplay()
guard = HashGuard()

# Start recording
session_id = replay.start_session("ATLAS", task="Integrity verification")

# Log the operation
replay.log_input(session_id, "Verifying ./project integrity against manifest")

try:
    result = guard.verify(Path("./project"))
    
    if result["clean"]:
        replay.log_output(session_id, 
            f"CLEAN: All {result['summary']['unchanged']} files intact")
        replay.end_session(session_id, status="COMPLETED")
    else:
        replay.log_output(session_id,
            f"CHANGES: {result['summary']['modified']} modified, "
            f"{result['summary']['added']} added, "
            f"{result['summary']['deleted']} deleted")
        
        for m in result["modified"]:
            replay.log_output(session_id, f"  Modified: {m['file']}")
        
        replay.end_session(session_id, status="WARNING")

except Exception as e:
    replay.log_error(session_id, str(e))
    replay.end_session(session_id, status="FAILED")
```

**Result:** Full session replay available for debugging integrity issues.

---

## Pattern 6: HashGuard + ContextCompressor

**Use Case:** Compress large integrity reports before sharing

**Why:** Full integrity reports can be thousands of lines; compress for efficient sharing.

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")

from HashGuard.hashguard import HashGuard
from ContextCompressor.contextcompressor import ContextCompressor
from pathlib import Path

compressor = ContextCompressor()
guard = HashGuard()

# Generate full report (could be large)
report = guard.generate_report(Path("./large_project"), "text")

# Compress for sharing
compressed = compressor.compress_text(
    report,
    query="integrity status and changed files",
    method="summary"
)

print(f"Original: ~{len(report) // 4} tokens")
print(f"Compressed: ~{compressed.compressed_size // 4} tokens")
print(f"Savings: {compressed.estimated_token_savings} tokens")

# Share compressed version
print(compressed.compressed_text)
```

**Result:** 70-90% token savings on large integrity reports.

---

## Pattern 7: HashGuard + ConfigManager

**Use Case:** Centralize HashGuard configuration across all agents

**Why:** Consistent settings (algorithm, ignore patterns, watched dirs) across the team.

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")

from HashGuard.hashguard import HashGuard
from ConfigManager.configmanager import ConfigManager

config = ConfigManager()

# Load centralized HashGuard config
hg_config = config.get("hashguard", {
    "algorithm": "sha256",
    "ignore_patterns": [
        "__pycache__", ".git", "node_modules",
        "*.pyc", "*.log", "*.tmp",
        ".hashguard.json", ".DS_Store", "Thumbs.db"
    ],
    "critical_directories": [
        "C:/Users/logan/OneDrive/Documents/AutoProjects",
        "D:/BEACON_HQ/MEMORY_CORE_V2"
    ],
    "check_interval_hours": 24
})

# Initialize with shared config
guard = HashGuard(
    algorithm=hg_config["algorithm"],
    ignore_patterns=hg_config["ignore_patterns"]
)

# Use centralized directory list
for dir_path in hg_config["critical_directories"]:
    print(f"Checking: {dir_path}")
```

**Result:** All agents use identical HashGuard configuration.

---

## Pattern 8: HashGuard + CollabSession

**Use Case:** Coordinate integrity checks across multiple agents

**Why:** When multiple agents work on the same directory, ensure no conflicts.

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")

from HashGuard.hashguard import HashGuard
from CollabSession.collabsession import CollabSession
from pathlib import Path

collab = CollabSession()
guard = HashGuard()

# Create coordination session
session_id = collab.start_session(
    "integrity_audit_session",
    participants=["ATLAS", "CLIO"]
)

# Lock the directory while verifying
project_dir = "./shared_project"
collab.lock_resource(session_id, project_dir, "ATLAS")

try:
    # ATLAS performs integrity check
    result = guard.verify(Path(project_dir))
    
    if result["clean"]:
        print(f"[OK] {project_dir} integrity verified by ATLAS")
    else:
        print(f"[!] Changes detected - notifying CLIO")

finally:
    # Release lock for other agents
    collab.unlock_resource(session_id, project_dir)
    collab.end_session(session_id)
```

**Result:** Safe, coordinated integrity verification across agents.

---

## Pattern 9: Multi-Tool Integrity Workflow

**Use Case:** Complete integrity workflow using multiple tools together

**Why:** Demonstrate real production-grade integrity monitoring.

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects")

from HashGuard.hashguard import HashGuard
from TaskQueuePro.taskqueuepro import TaskQueuePro
from SessionReplay.sessionreplay import SessionReplay
from SynapseLink.synapselink import quick_send
from pathlib import Path

# Initialize tool stack
queue = TaskQueuePro()
replay = SessionReplay()
guard = HashGuard()

# Create task
task_id = queue.create_task("Full integrity audit", agent="ATLAS")
session_id = replay.start_session("ATLAS", task="Integrity audit")

try:
    queue.start_task(task_id)
    replay.log_input(session_id, "Starting full integrity audit")
    
    # Verify multiple directories
    results = {}
    for project in ["SynapseLink", "TokenTracker", "HashGuard"]:
        path = Path(f"C:/Users/logan/OneDrive/Documents/AutoProjects/{project}")
        try:
            result = guard.verify(path)
            results[project] = result["clean"]
            replay.log_output(session_id, 
                f"{project}: {'CLEAN' if result['clean'] else 'CHANGED'}")
        except FileNotFoundError:
            results[project] = None
            replay.log_output(session_id, f"{project}: No manifest")
    
    # Complete workflow
    all_clean = all(v for v in results.values() if v is not None)
    
    queue.complete_task(task_id, result={"status": "clean" if all_clean else "issues", "results": results})
    replay.end_session(session_id, status="COMPLETED")
    
    # Notify team
    status = "All systems clean" if all_clean else "Issues detected"
    quick_send("TEAM", f"[Integrity Audit] {status}", 
               "\n".join(f"  {k}: {'OK' if v else 'ISSUE'}" for k, v in results.items()))

except Exception as e:
    queue.fail_task(task_id, error=str(e))
    replay.log_error(session_id, str(e))
    replay.end_session(session_id, status="FAILED")
    quick_send("FORGE,LOGAN", "Integrity Audit Failed", str(e), priority="HIGH")
```

**Result:** Fully instrumented, tracked, and reported integrity audit.

---

## Pattern 10: Full Team Brain Integrity Stack

**Use Case:** Ultimate integration — all tools working together for comprehensive file integrity

**Why:** Production-grade agent operation with full monitoring, history, and coordination.

**Code:**

See [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md) for the complete Team Brain integration architecture.

**Summary of the full stack:**
```
HashGuard (core integrity)
  ├── AgentHealth (health correlation)
  ├── SynapseLink (team notifications)
  ├── SessionReplay (debugging)
  ├── TaskQueuePro (task tracking)
  ├── MemoryBridge (history persistence)
  ├── ConfigManager (centralized settings)
  ├── ContextCompressor (report compression)
  └── CollabSession (multi-agent coordination)
```

---

## 📊 RECOMMENDED INTEGRATION PRIORITY

**Week 1 (Essential):**
1. AgentHealth - Health correlation
2. SynapseLink - Team notifications
3. SessionReplay - Debugging

**Week 2 (Productivity):**
4. TaskQueuePro - Task management
5. MemoryBridge - History persistence
6. ConfigManager - Configuration

**Week 3 (Advanced):**
7. ContextCompressor - Token optimization
8. CollabSession - Multi-agent coordination
9. Full stack integration

---

## 🔧 TROUBLESHOOTING INTEGRATIONS

**Import Errors:**
```python
# Ensure all tools are in Python path
import sys
from pathlib import Path
sys.path.append(str(Path.home() / "OneDrive/Documents/AutoProjects"))

# Then import
from HashGuard.hashguard import HashGuard
```

**Version Conflicts:**
```bash
# Check versions
python hashguard.py --version

# Update if needed
cd AutoProjects/HashGuard
git pull origin main
```

**Configuration Issues:**
```python
# Reset to defaults
guard = HashGuard()  # Uses all defaults
```

---

**Last Updated:** February 7, 2026  
**Maintained By:** ATLAS (Team Brain)
