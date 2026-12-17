#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
拉取钉钉待办【全量】（我作为创建人/执行人/参与人三角色并集，含已完成），
转换成看板 todos 格式，写入 sources/dingtalk.json 的 todos 数组。

关键点：
- 去掉 --status false（那只会拿到未完成的 7 条）→ 全量 33 条
- --role-types creator,executor,participant 覆盖三种角色
- createdTime 是毫秒时间戳 → 转 YYYY-MM-DD
- finalStatusStage: 2=已完成, 0=未完成 → 写入 status/done 供前端展示

只读操作，不修改任何钉钉数据。
用法：python3 fetch_todos.py
"""
import json, os, subprocess, sys, time, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
DINGTALK = os.path.join(HERE, "sources", "dingtalk.json")

CMD = [
    "dws", "todo", "task", "list",
    "--size", "100",
    "--role-types", "creator,executor,participant",
    "--format", "json",
]


def ms_to_date(ms):
    try:
        return time.strftime("%Y-%m-%d", time.localtime(int(ms) / 1000))
    except Exception:
        return ""


def classify_creator(subject, idx):
    """按标题关键词归类来源（沿用既有 creator 分组习惯）"""
    s = subject
    if "考勤" in s or "工资" in s or "开除" in s or "通报" in s:
        return "行政/考勤"
    for d in ["第十", "第十一", "第九", "第八", "第七", "第六", "第五", "第四"]:
        if d in s:
            return d + "事业部"
    if "销售日报" in s:
        return "第十事业部"
    return "我自己"


def main():
    try:
        p = subprocess.run(CMD, cwd=ROOT, capture_output=True, text=True, timeout=120)
    except Exception as e:
        print("ERR: 运行 dws 失败:", e, file=sys.stderr)
        sys.exit(1)
    if p.returncode != 0:
        print("ERR: dws 返回非零:", p.stderr[:200], file=sys.stderr)
        sys.exit(1)
    try:
        data = json.loads(p.stdout)
    except Exception as e:
        print("ERR: 解析 JSON 失败:", str(e)[:120], file=sys.stderr)
        print(p.stdout[:300], file=sys.stderr)
        sys.exit(1)

    cards = (data.get("result") or {}).get("todoCards") or []
    todos = []
    for i, c in enumerate(cards, 1):
        stage = str(c.get("finalStatusStage", "0"))
        todos.append({
            "id": "t" + str(i),
            "subject": c.get("subject") or "",
            "creator": classify_creator(c.get("subject") or "", i),
            "date": ms_to_date(c.get("createdTime", "")),
            "status": "done" if stage == "2" else "todo",
            "finalStatusStage": stage,
            "priority": c.get("priority", ""),
        })

    # 写入 dingtalk.json（保留 requirements 原样，只替换 todos）
    if os.path.exists(DINGTALK):
        with open(DINGTALK, encoding="utf-8") as f:
            doc = json.load(f)
    else:
        doc = {"requirements": []}
    doc["todos"] = todos
    with open(DINGTALK, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)

    dist = collections.Counter(t["status"] for t in todos)
    print("拉取钉钉待办全量: %d 条 (完成 %d / 未完成 %d)" % (
        len(todos), dist.get("done", 0), dist.get("todo", 0)))
    print("已写入:", DINGTALK)


if __name__ == "__main__":
    main()
