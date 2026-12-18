#!/usr/bin/env python3
"""MCQ Paper Kit — run a practice paper from a JSON file, one question at a time.

Why this exists
---------------
When an AI tutor (or a teacher) runs a mock test in chat, the questions must
come from the paper file, not from memory. This small tool makes that the
easy path: fetch exactly one question, score the answers, and list what went
wrong — all from the same JSON source of truth.

Question file format (JSON list):
    [
      {"n": 1, "topic": "Geography", "question": "...",
       "options": ["...", "...", "...", "..."], "answer": 2}
    ]
`answer` may be a 0-based index (2 = third option) or a letter ("C").

Usage:
    python3 mcq_paper.py count  questions.json
    python3 mcq_paper.py fetch  questions.json 7
    python3 mcq_paper.py score  questions.json answers.json
    python3 mcq_paper.py wrong  questions.json answers.json

Answers file format (JSON object): {"1": "C", "2": "A", "3": null}
Use null (or omit the number) for a skipped question.
"""
import json
import sys


def load_questions(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list) or not data:
        raise ValueError("questions file must be a non-empty JSON list")
    seen = set()
    for q in data:
        for key in ("n", "question", "options", "answer"):
            if key not in q:
                raise ValueError(f"question {q.get('n', '?')} is missing '{key}'")
        if q["n"] in seen:
            raise ValueError(f"duplicate question number: {q['n']}")
        seen.add(q["n"])
        if not isinstance(q["options"], list) or len(q["options"]) < 2:
            raise ValueError(f"question {q['n']} needs at least 2 options")
        answer_index(q)  # validate the answer now, not at scoring time
    return sorted(data, key=lambda q: q["n"])


def answer_index(q):
    a = q["answer"]
    if isinstance(a, str):
        idx = ord(a.strip().upper()) - ord("A")
    elif isinstance(a, int):
        idx = a
    else:
        raise ValueError(f"question {q['n']}: answer must be an index or a letter")
    if not 0 <= idx < len(q["options"]):
        raise ValueError(f"question {q['n']}: answer out of range")
    return idx


def load_answers(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("answers file must be a JSON object like {\"1\": \"C\"}")
    out = {}
    for k, v in data.items():
        if v is None:
            out[int(k)] = None
        elif isinstance(v, str) and len(v.strip()) == 1:
            out[int(k)] = ord(v.strip().upper()) - ord("A")
        elif isinstance(v, int):
            out[int(k)] = v
        else:
            raise ValueError(f"answer for question {k} must be a letter, index, or null")
    return out


def fetch(questions, n):
    for q in questions:
        if q["n"] == n:
            lines = [f"---Q{q['n']}" + (f" [{q['topic']}]" if q.get("topic") else "")]
            lines.append(q["question"])
            for i, opt in enumerate(q["options"]):
                lines.append(f"{chr(65 + i)}. {opt}")
            return "\n".join(lines)
    raise ValueError(f"Q{n} not found in the questions file")


def score(questions, answers):
    correct, wrong, skipped = [], [], []
    for q in questions:
        given = answers.get(q["n"])
        if given is None:
            skipped.append(q["n"])
        elif given == answer_index(q):
            correct.append(q["n"])
        else:
            wrong.append(q["n"])
    return correct, wrong, skipped


def wrong_report(questions, answers):
    lines = []
    for q in questions:
        given = answers.get(q["n"])
        right = answer_index(q)
        if given is None or given == right:
            continue
        lines.append(f"Q{q['n']}: {q['question']}")
        lines.append(f"  your answer: {chr(65 + given)}. {q['options'][given]}")
        lines.append(f"  correct:     {chr(65 + right)}. {q['options'][right]}")
    return "\n".join(lines) if lines else "No wrong answers."


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    cmd, qpath = argv[1], argv[2]
    try:
        questions = load_questions(qpath)
        if cmd == "count":
            print(len(questions))
        elif cmd == "fetch":
            print(fetch(questions, int(argv[3])))
        elif cmd in ("score", "wrong"):
            answers = load_answers(argv[3])
            if cmd == "score":
                correct, wrong, skipped = score(questions, answers)
                print(f"correct: {len(correct)}  wrong: {len(wrong)}  skipped: {len(skipped)}")
                print(f"score: {len(correct)}/{len(questions)}")
                if wrong:
                    print("wrong questions:", ", ".join(str(n) for n in wrong))
                if skipped:
                    print("skipped questions:", ", ".join(str(n) for n in skipped))
            else:
                print(wrong_report(questions, answers))
        else:
            print(f"unknown command: {cmd}")
            return 2
    except (ValueError, IndexError, KeyError, FileNotFoundError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
