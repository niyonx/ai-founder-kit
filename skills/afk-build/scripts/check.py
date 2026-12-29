#!/usr/bin/env python3
"""A basic safety look at a small app's own files, before strangers use it. Reads files only, uses no internet.

  python3 check.py FOLDER

It finds common slips. It can't prove an app is safe. Secrets are never printed in full.
"""
import os
import re
import sys

SKIP = {".git", "node_modules", "dist", "build", ".next", "venv", ".venv", "__pycache__", "vendor", "coverage"}
CODE = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".html", ".htm", ".vue", ".svelte", ".py", ".rb", ".php",
        ".go", ".sql", ".json", ".yml", ".yaml", ".toml", ".sh", ".txt", ".md", ".cfg", ".ini"}
BIG = 1_000_000

SECRETS = [
    ("a live Stripe secret key", r"\b[sr]k_live_[A-Za-z0-9]{16,}"),
    ("a test Stripe secret key", r"\b[sr]k_test_[A-Za-z0-9]{16,}"),
    ("an OpenAI or Anthropic key", r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{24,}"),
    ("an AWS key", r"\bAKIA[0-9A-Z]{16}\b"),
    ("a GitHub token", r"\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{40,}"),
    ("a private key", r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    ("a database address with its password", r"\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis)://[^\s:/@'\"<>]+:[^\s@'\"<>${}\[\]]+@"),
    ("a password or secret written in the code",
     r"(?i)\b(?:password|passwd|secret|api_?key|auth_?token)\b['\"]?\s*[:=]\s*['\"][^'\"\s${}<>]{12,}['\"]"),
]
RISKS = [
    ("Someone's text may be put on the page as code",
     r"\.innerHTML\s*\+?=(?!=)\s*(?!\s*(?:''|\"\"|``)\s*;?)(?=.*(?:\$\{|\+|\b[a-z]\w*\s*;?\s*$))|dangerouslySetInnerHTML|\bv-html\s*=|\{@html\b|document\.write\("),
    ("Text is run as code", r"(?<![\w.])eval\(|new Function\("),
    ("A database question is glued together from text",
     r"(?i)(?:execute|query|raw)\(\s*(?:f['\"]|`[^`]*\$\{|['\"][^'\"]*['\"]\s*(?:\+|%\s))"),
    ("A command is glued together from text",
     r"shell\s*=\s*True|os\.system\(\s*(?!['\"][^'\"]*['\"]\s*\))|(?<!\.)\bexec(?:Sync)?\(\s*`[^`]*\$\{"),
    ("Any website may call this", r"(?i)access-control-allow-origin['\"]?\s*[:,]\s*['\"]\*"),
    ("Debug mode is on", r"\bdebug\s*=\s*True\b"),
    ("The check that a connection is secure is off", r"verify\s*=\s*False|rejectUnauthorized\s*:\s*false"),
    ("A card number may be handled by the app itself", r"(?i)name=['\"](?:card_?number|cvc|cvv)['\"]"),
]
PUBLIC_NAME = re.compile(r"\b(?:NEXT_PUBLIC|VITE|REACT_APP|EXPO_PUBLIC|PUBLIC)_[A-Z0-9_]*(?:SECRET|SERVICE_ROLE|PRIVATE|PASSWORD)[A-Z0-9_]*")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def hide(text):
    return text[:6] + "..." if len(text) > 10 else "..."


def look(root):
    must, ask, seen, skipped = [], [], 0, []
    ignore = ""
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not os.path.islink(os.path.join(base, d)))
        for name in sorted(files):
            path = os.path.join(base, name)
            rel = os.path.relpath(path, root)
            if name == ".gitignore":
                ignore += read(path) + "\n"
            if os.path.islink(path):
                continue
            if name == ".env" or (name.startswith(".env.") and not name.endswith((".example", ".sample", ".template"))):
                ask.append(("env", rel, 0, name))
                continue
            if os.path.splitext(name)[1].lower() not in CODE:
                continue
            if os.path.getsize(path) > BIG:
                skipped.append(rel)
                continue
            seen += 1
            for n, line in enumerate(read(path).splitlines(), 1):
                line = line[:4000]
                for what, pattern in SECRETS:
                    m = re.search(pattern, line)
                    if m:
                        must.append((what, rel, n, hide(m.group(0))))
                        break
                m = PUBLIC_NAME.search(line)
                if m:
                    must.append(("a secret named so that every visitor can read it", rel, n, m.group(0)))
                if not name.endswith((".md", ".txt")):
                    for what, pattern in RISKS:
                        if re.search(pattern, line):
                            ask.append((what, rel, n, ""))
                m = re.search(r"(?i)create table\s+(?:if not exists\s+)?[\"`]?([\w.]+)", line)
                if m and name.endswith(".sql"):
                    ask.append(("table", rel, n, m.group(1)))
    sql = ""
    for _, rel, _, _ in [a for a in ask if a[0] == "table"]:
        sql += read(os.path.join(root, rel)).lower()
    out = []
    lines = {x.strip() for x in ignore.splitlines()}
    for what, rel, n, extra in ask:
        if what == "env":
            if not lines & {".env", ".env*", "*.env", ".env.*", "/.env", extra, "/" + extra}:
                must.append(("a file of secrets that isn't kept out of git", rel, 0, "add it to .gitignore"))
        elif what == "table":
            t = extra.lower().split(".")[-1]
            if not re.search(r"alter table\s+(?:only\s+)?[\"\w.]*\b" + re.escape(t) + r"\b\"?\s+enable row level security", sql):
                out.append((f"Table '{extra}' has no row rules here. If browsers reach the database directly, anyone may read it", rel, n, ""))
        else:
            out.append((what, rel, n, extra))
    return must, out, seen, skipped


def show(root):
    must, ask, seen, skipped = look(root)
    out = [f"Looked at {seen} files."]
    out.append("\nFIX BEFORE ANYONE USES IT" if must else "\nNo secrets found in the files.")
    out += [f"  {rel}{':' + str(n) if n else ''}  {what} ({extra})" for what, rel, n, extra in must]
    if ask:
        out.append("\nLOOK AT THESE (they may be fine)")
        out += [f"  {rel}:{n}  {what}" for what, rel, n, _ in ask]
    if skipped:
        out.append("\nToo big to read: " + ", ".join(skipped))
    out.append("\nThis can't see: who is allowed to open what, whether one user can see another's data, or old git history.")
    return "\n".join(out), bool(must)


if __name__ == "__main__":
    if len(sys.argv) != 2 or not os.path.isdir(sys.argv[1]):
        sys.exit("Give one folder to look at.")
    text, bad = show(sys.argv[1])
    print(text)
    sys.exit(1 if bad else 0)
