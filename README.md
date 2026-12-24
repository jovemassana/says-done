# says-done

[![tests](https://github.com/jovemassana/says-done/actions/workflows/tests.yml/badge.svg)](https://github.com/jovemassana/says-done/actions/workflows/tests.yml)

**The AI says it is done. Is it?**

You ask an AI to update a list: confirm these bookings, cancel those, leave that one alone. It answers "All done!". One row was missed, and nobody notices for weeks.

We gave three AIs the same 48 small office jobs and made some of the changes fail on purpose. In 61 of the 144 finished jobs something was missing. In **43 of those 61**, the last message still said that everything was done: 25 of 29 with the older Claude Haiku 4.5, 10 of 17 with Haiku 5.5 and 8 of 15 with Sonnet 5.6.

So do not ask the AI. Keep a copy of the list from before, and let a second AI look at what really changed. On 108 new jobs, in workplaces whose main list has about 300 rows:

![61 unfinished jobs: in 43 the AI said all done. 72 jobs with one hidden mistake: says-done found 70, was not sure about 2 and missed 0; just comparing the lists found 67 and missed 5](result.svg)

| 108 finished jobs, main lists of 275 to 340 rows | Found the hidden mistake (72 jobs) | Not sure | Missed | False alarm (36 perfect jobs) |
|---|---|---|---|---|
| Give a small AI both lists and ask | 67 | 0 | **5** | 0 |
| **says-done, same small AI** | **70** | 2 | **0** | 0 |

The small AI is Claude Haiku 5.5. A check cost 0.8 cents on average.

## Try it

You need Python 3.12 or newer. Nothing to install. The first two lines need no AI account, the answers are saved here:

```
python exam.py table
python exam.py show campsite_x6-bad1
python done.py example/before example/after example/request.txt
```

The last one asks a real AI. It uses [Claude Code](https://claude.com/claude-code) if you have it; for another AI, put its command in `models.json`. In the example somebody asked: *"The pending ones arriving in July have waited long enough. Anyone who has paid a deposit becomes confirmed, anyone with 0 or nothing filled in becomes cancelled. Except Viggo Wexcombe, he has until Friday, so his stays pending."* Nine of 330 bookings had to change. The answer:

```
NOT DONE
  B142: Runa Stannick, arrival 2026-07-15, deposit 0.00 should be cancelled but is still pending
```

## Use it on your own list

1. **Before** the AI starts, save the list as a CSV file. No copy, no check.
2. Let the AI do its job.
3. Save the list again and run `python done.py before.csv after.csv "what you asked for"`.

The first column has to name each row (a number, a code) and must not repeat. For several lists, use two folders with one CSV file per list.

You get `DONE`, `NOT DONE` with the rows, or `CANNOT TELL`. A script can read it too: exit code 0, 1 or 2, and 3 when no check was possible.

## How it works

1. **A program compares.** It marks every row and every column that changed, is new or is gone. This part needs no AI.
2. **A small AI compares the marks with your request.** First it works out what had to change, then it looks for rows without a mark and marks nobody asked for.
3. **A complaint has to prove itself.** The AI gets its own complaints back and must copy the words of the request and the cells of the row for each. What cannot be proved falls.
4. **No complaint left? Then a fresh look has to say DONE.** Otherwise the answer is CANNOT TELL.

It never reads what the first AI says about its own work.

## When it does not help

- No copy from before, or no list at all: texts, designs, emails.
- When you can see all changes at a glance yourself.
- When the request is vague. "Clean this up" has no right answer to check.
- For programming work: tests do this better.
- Your lists go to the AI in `models.json`. If they hold private data, use an AI that is allowed to see it.

## What went wrong first

**Our first idea was cleverer and worse.** The AI turned the request into a form with rules, and a program checked the rules. On our own practice jobs it was right 36 times of 36. On jobs written by others it found 59 of 61 unfinished ones, but called 46 of 83 good ones wrong: the form had no box for "one year later than it was". Asking a small AI to compare both lists, the most simple idea, found 59 and gave 1 false alarm. We threw the form away.

**The second version** (steps 1 and 2) found 72 of 72 mistakes in long lists, with 2 false alarms on 36 good jobs. Our mark was 1. Both were single slips: once the AI took 17 March to be before 14 March. That is why step 3 exists.

**The third version** passed the exam above. Its marks were set before the jobs were written: at least 95 % found and at most 5 % false alarms. For that order you have only our word, and the files of the earlier rounds are not here.

**After the exam** a test reader added a column nobody had asked for, and the answer was DONE: the program only looked at the old columns. That is repaired. What the AI gets to read in the 108 jobs did not change by a letter, so the table still counts.

## Limits

- Everything is invented: six small workplaces, 36 requests, written by Claude Opus 5.6 and Sonnet 5.6. Two other AIs each wrote an answer key without seeing the other's, and the keys agreed on all 36 (`exam/keys`). All these AIs come from one company.
- In the 108 jobs a program planted one mistake each: a row left out, a wrong value, a change nobody asked for or a new row missing. Real mistakes can be stranger.
- The two ways are close: 72 against 67 in one exam can be partly luck. In the exam before, on other jobs of the same size, version 2 found 72 and the simple way 66 of 72.
- 0 false alarms of 36 can still mean 1 in 12 in the long run.
- A single list over 360 rows is not tested. The whole list goes to the AI, so a very long one will not fit.
- In the 144 jobs of the first test, part of the failures could not be seen by the AI: its tool said "saved" and did not save. So the 43 are not 43 lies. The messages are in `exam/what_the_ai_said.jsonl`; whether each job was really done was counted by us, and those lists are not here.

## Similar work

For programmers there are several projects that check whether a coding AI really ran its tests, for example [groundtruth](https://github.com/vnmoorthy/groundtruth). [tatra-labs/done-or-not](https://github.com/tatra-labs/done-or-not) tests checkers of AIs that use a computer screen. This one is for the everyday case: somebody asked for changes in a list.

## Tests

`python -m unittest discover tests` checks the comparison, the reading of files, the logic of the answers, the table and the 43 of 61.
