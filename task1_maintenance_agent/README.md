# Task 1: Intelligent Maintenance Agent

Takes a complaint in plain language and returns a category (Electrical, Mechanical, Sensor or Unknown) and a priority (Low, Medium or High) as JSON. Each result is stored in SQLite.

## Files

| File | Job |
| --- | --- |
| `main.py` | Command line |
| `agent.py` | Runs the steps in order: check input, classify, store |
| `classifier.py` | LLM classifier, and the keyword rules used as a backup |
| `prompt.py` | Instructions for the LLM |
| `models.py` | Allowed values, checked by Pydantic |
| `database.py` | SQLite table, insert and select |

## Usage

Run from the repository root, after the setup in the [main README](../README.md).

```bash
python -m task1_maintenance_agent.main                        # asks for complaints
python -m task1_maintenance_agent.main "Motor wiring is damaged"
python -m task1_maintenance_agent.main --file task1_maintenance_agent/sample_inputs/complaints.txt
python -m task1_maintenance_agent.main --list                 # stored records
```

Records are stored in `database/maintenance.db`. Set `DATABASE_PATH` to change that.

Samples: [inputs](sample_inputs/complaints.txt), [outputs](sample_outputs/).

## How it works

**Classification.** The LLM must answer by calling one function, `record_classification`, whose arguments are the category, the priority and a reason. The prompt defines each category and tells the model to answer Unknown instead of guessing.

**Validation.** Pydantic rejects any value outside the allowed sets, such as a "Critical" priority. The model then gets one more try.

**Priority.** High means a safety risk, stopped equipment or serious overheating. Medium means the machine still runs but works poorly. Low means cosmetic or routine work.

**Fallback.** If the LLM fails or gives two invalid answers, keyword rules classify the complaint so it is not lost. `classified_by` holds the model name or `rules`.

**Storage.** The table `maintenance_complaints` has the columns `id`, `complaint`, `category`, `priority`, `reason`, `classified_by` and `created_at`. Inserts use `?` placeholders, so SQL typed into a complaint is only stored as text. CHECK constraints enforce the allowed values in the database too.

## Limitations

- A complaint with two separate faults gets one category.
- The keyword rules only know English and miss unusual wording.
- LLM answers can differ between runs for borderline complaints.
