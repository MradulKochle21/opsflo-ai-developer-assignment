# Assumptions

**Task 1**

- Each complaint describes one main fault and gets one category.
- Priority is judged from the text alone. The agent does not know how important a machine is to the plant.
- Damaged wiring and stopped equipment are always High.
- "Motor is overheating" is Electrical, as in the example in the reference guide.
- A vague complaint is Unknown. A person should look at it.
- One process writes to the database at a time, so SQLite is enough.

**Task 5**

- The model chooses the tool and Python does the arithmetic.
- Downtime cost is hours × cost per hour, and repair cost is parts + labor. Tax and overtime are not included.
- Zero is a valid amount. Negative amounts are not.
- Downtime is at most 8,784 hours, one leap year. A larger number is treated as a typing mistake.
- All amounts in one request use the same currency.

**Web app**

- It is a public demo on a free Gemini key, and Google may use free-tier input to improve its products. Visitors should not enter confidential information.
