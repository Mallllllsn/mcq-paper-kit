# MCQ Paper Kit

Run a practice paper from a JSON file — one question at a time, scored from
the same file. No question is ever invented from memory.

## Why

When a mock test runs in a chat (with an AI tutor or a teacher), the biggest
risk is a question that never existed in the paper. This kit makes the paper
file the single source of truth: fetch one question, record the answer, score
at the end, and review exactly the questions that went wrong.

## Quick start

```bash
python3 mcq_paper.py count examples/questions.json
python3 mcq_paper.py fetch examples/questions.json 1
python3 mcq_paper.py score examples/questions.json examples/answers.json
python3 mcq_paper.py wrong examples/questions.json examples/answers.json
```

No dependencies. Python 3.8+.

## File formats

Questions (`questions.json`) — a JSON list:

```json
[
  {"n": 1, "topic": "Geography", "question": "Which is the longest river in India?",
   "options": ["Yamuna", "Ganga", "Godavari", "Brahmaputra"], "answer": 1}
]
```

`answer` is a 0-based index (`1` = second option) or a letter (`"B"`).

Answers (`answers.json`) — a JSON object, `null` means skipped:

```json
{"1": "B", "2": "A", "3": null}
```

## Tests

```bash
python3 -m unittest discover tests
```

## Licence

MIT — see `LICENSE`.
