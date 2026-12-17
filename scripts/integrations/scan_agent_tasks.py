#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从本机各 AI Agent 会话中抽取「用户真实诉求」候选，供自动化里的 AI 精读判断哪些是任务。

扫描来源：
  - Codex      : ~/.codex/sessions/**/*.jsonl
  - Claude Code: ~/.claude/**/*.jsonl (排除 homunculus/metrics 等元数据)
  - WorkBuddy  : ~/.workbuddy/projects/**/*.jsonl

只抽取 user 角色文本，过滤系统注入噪音（AGENTS.md / environment_context / system-reminder 等），
按「需求信号词」打分，输出近 N 天的高分候选到 sources/agent_candidates.json。

注意：本脚本只做粗筛，产出「候选」；是否记为任务由自动化里的 AI 严格判断后决定。
用法：python3 scan_agent_tasks.py [--days 2]
"""
import json, os, re, sys, time, glob

HOME = os.path.expanduser("~")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "sources", "agent_candidates.json")

DAYS = 2
if "--days" in sys.argv:
    try:
        DAYS = int(sys.argv[sys.argv.index("--days") + 1])
    except Exception:
        pass

CUTOFF = time.time() - DAYS * 86400

# 系统注入噪音前缀/关键词，命中即丢弃整段
NOISE_PREFIX = (
    "# AGENTS.md", "<environment_context", "<system-reminder", "<ide_opened_file",
    "[Orca:", "You are ", "Caveat: The messages below", "<command-name>", "Instructions from:",
    "# Files pasted by the user", "──── From:", "└───", "<skill>", "<tools>", "[IMAGE",
    "<task-notification", "This session continues", "Your main goal is",
)
NOISE_CONTAINS = (
    "AGENTS.md instructions for", "current_date", "workspace", "shell", "timezone",
    "STRUCTWORKER_", "<environment_context>", "plugin-creator", "tools you have access",
    "your task is to", "You are WorkBuddy", "You are a helpful",
)

# 需求信号词（命中越多分越高）
SIGNALS = {
    "做个": 3, "做一个": 3, "开发一个": 4, "加个": 3, "加一个": 3, "增加": 2,
    "帮我": 2, "帮我做": 3, "能不能": 2, "能不能做": 3, "需要": 2, "要做": 2,
    "需求": 3, "看板": 2, "报表": 2, "功能": 2, "系统": 1, "权限": 2,
    "数据隔离": 3, "导出": 2, "开通": 2, "对接": 2, "梳理": 2, "排查": 2,
    "修复": 2, "优化": 1, "上线": 1, "写个": 2, "给我": 2, "发给你": 3,
    "我来做": 3, "我开放": 3, "我约": 2, "卡在": 3, "催": 2, "待办": 2,
}

MAX_TEXT = 500


def extract_texts_from_codex(path):
    out = []
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            for ln in f:
                try:
                    o = json.loads(ln)
                except Exception:
                    continue
                if o.get("type") != "response_item":
                    continue
                p = o.get("payload", {})
                if not isinstance(p, dict) or p.get("type") != "message" or p.get("role") != "user":
                    continue
                c = p.get("content")
                texts = []
                if isinstance(c, list):
                    for it in c:
                        if isinstance(it, dict) and it.get("type") in ("input_text", "text"):
                            texts.append(it.get("text", ""))
                elif isinstance(c, str):
                    texts.append(c)
                for t in texts:
                    if t.strip():
                        out.append((o.get("timestamp", ""), t))
    except Exception:
        pass
    return out


def extract_texts_from_claude(path):
    out = []
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            for ln in f:
                try:
                    o = json.loads(ln)
                except Exception:
                    continue
                # claude.jsonl 常见结构: {type:user, message:{role:user, content:[...]}}
                msg = o.get("message", {})
                if isinstance(msg, dict) and msg.get("role") == "user":
                    c = msg.get("content")
                    texts = []
                    if isinstance(c, list):
                        for it in c:
                            if isinstance(it, dict) and it.get("type") == "text":
                                texts.append(it.get("text", ""))
                    elif isinstance(c, str):
                        texts.append(c)
                    for t in texts:
                        if t.strip():
                            out.append((o.get("timestamp", ""), t))
    except Exception:
        pass
    return out


def is_noise(text):
    s = text.lstrip()
    if s.startswith(NOISE_PREFIX):
        return True
    head = s[:300]
    if any(x in head for x in NOISE_CONTAINS):
        return True
    # 太长且像注入文档的，跳过
    if len(text) > 4000 and ("```" in text or "<" in head):
        return True
    return False


def score(text):
    s = text
    return sum(w for kw, w in SIGNALS.items() if kw in s)


def source_label(path):
    if "/.codex/" in path:
        return "Codex"
    if "/.claude/" in path:
        return "ClaudeCode"
    if "/.workbuddy/" in path:
        return "WorkBuddy"
    return "Agent"


def main():
    patterns = [
        os.path.join(HOME, ".codex", "sessions", "**", "*.jsonl"),
        os.path.join(HOME, ".claude", "projects", "**", "*.jsonl"),
        os.path.join(HOME, ".workbuddy", "projects", "**", "*.jsonl"),
    ]
    files = []
    for pat in patterns:
        for f in glob.glob(pat, recursive=True):
            try:
                if os.path.getmtime(f) >= CUTOFF:
                    files.append(f)
            except Exception:
                pass
    # 去重
    files = sorted(set(files))

    candidates = []
    for f in files:
        label = source_label(f)
        if "/.codex/" in f:
            pairs = extract_texts_from_codex(f)
        else:
            pairs = extract_texts_from_claude(f)
        for ts, text in pairs:
            if is_noise(text):
                continue
            sc = score(text)
            if sc < 3:
                continue
            clean = text.strip().replace("\r", " ")
            candidates.append({
                "source": label,
                "time": ts,
                "file": f.replace(HOME, "~"),
                "score": sc,
                "text": clean[:MAX_TEXT],
            })

    # 按分数降序，去掉高度重复（前80字符相同）
    candidates.sort(key=lambda x: -x["score"])
    seen = set()
    uniq = []
    for c in candidates:
        k = c["text"][:80]
        if k in seen:
            continue
        seen.add(k)
        uniq.append(c)

    result = {
        "generatedAt": time.strftime("%Y-%m-%d %H:%M:%S"),
        "windowDays": DAYS,
        "filesScanned": len(files),
        "candidates": uniq[:60],
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)

    print("扫描会话文件: %d" % len(files))
    print("候选诉求: %d 条 -> %s" % (len(uniq[:60]), OUT))
    for c in uniq[:10]:
        print("  [%s|%d] %s" % (c["source"], c["score"], c["text"][:60].replace("\n", " ")))


if __name__ == "__main__":
    main()
