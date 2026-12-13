#!/usr/bin/env python3
"""Apply the getppid system-call implementation to a clean H4X checkout.

Run from the root of the H4X repository:
    python3 apply_getppid.py
"""
from pathlib import Path

ROOT = Path.cwd()

changes = {
    "kernel/syscall.h": [
        (
            "#define SYS_leave_child 23\n#define NSYSCALL      24",
            "#define SYS_leave_child 23\n#define SYS_getppid     24\n#define NSYSCALL      25",
        ),
    ],
    "kernel/syscall.c": [
        (
            "int sys_enter_child(struct trapframe *); int sys_leave_child(struct trapframe *);",
            "int sys_enter_child(struct trapframe *); int sys_leave_child(struct trapframe *);\n"
            "int sys_getppid(struct trapframe *);",
        ),
        (
            "[SYS_enter_child] = sys_enter_child, [SYS_leave_child] = sys_leave_child,",
            "[SYS_enter_child] = sys_enter_child, [SYS_leave_child] = sys_leave_child,\n"
            "  [SYS_getppid] = sys_getppid,",
        ),
    ],
    "kernel/sysproc.c": [
        (
            "int sys_getpid(struct trapframe *tf) {\n"
            "  (void)tf;\n"
            "  struct proc *p = myproc();\n"
            "  return p ? p->pid : -1;\n"
            "}\n",
            "int sys_getpid(struct trapframe *tf) {\n"
            "  (void)tf;\n"
            "  struct proc *p = myproc();\n"
            "  return p ? p->pid : -1;\n"
            "}\n\n"
            "int sys_getppid(struct trapframe *tf) {\n"
            "  (void)tf;\n"
            "  struct proc *p = myproc();\n"
            "  return p ? p->parent_pid : -1;\n"
            "}\n",
        ),
    ],
    "user/user.h": [
        ("int getpid(void);\n", "int getpid(void);\nint getppid(void);\n"),
    ],
    "user/ulib.c": [
        (
            "int getpid(void) { return (int)usyscall(SYS_getpid, 0, 0, 0, 0, 0); }\n",
            "int getpid(void) { return (int)usyscall(SYS_getpid, 0, 0, 0, 0, 0); }\n"
            "int getppid(void) { return (int)usyscall(SYS_getppid, 0, 0, 0, 0, 0); }\n",
        ),
    ],
    "user/sh.c": [
        (
            "  uputs(\"  ps              list processes\\n\");\n",
            "  uputs(\"  ps              list processes\\n\");\n"
            "  uputs(\"  getppid         print this shell's parent process ID\\n\");\n",
        ),
        (
            '    } else if (!ustrcmp(argv[0], "ps")) cmd_ps();\n',
            '    } else if (!ustrcmp(argv[0], "ps")) cmd_ps();\n'
            '    else if (!ustrcmp(argv[0], "getppid")) {\n'
            '      int ppid = getppid();\n'
            '      if (ppid < 0) uputs("getppid: no current process\\n");\n'
            '      else uprintf("Parent PID: %d\\n", ppid);\n'
            '    }\n',
        ),
    ],
}

required = list(changes)
missing = [p for p in required if not (ROOT / p).is_file()]
if missing:
    raise SystemExit(
        "Run this script from the H4X repository root. Missing: " + ", ".join(missing)
    )

updated = {}
for relpath, replacements in changes.items():
    original = (ROOT / relpath).read_text(encoding="utf-8")
    result = original
    for old, new in replacements:
        count = result.count(old)
        if count != 1:
            raise SystemExit(
                f"Patch stopped safely: expected exactly one occurrence in {relpath}, "
                f"found {count}. No files have been written."
            )
        result = result.replace(old, new, 1)
    updated[relpath] = result

for relpath, content in updated.items():
    (ROOT / relpath).write_text(content, encoding="utf-8")

print("Applied getppid changes to:")

for relpath in updated:
    print(f"  - {relpath}")

print("\nNext: run make clean && make && make qemu")


print("At the H4X prompt, run getppid, then shell, then getppid again.")
