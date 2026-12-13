# Writing tests

Give a model the installed skill and each input separately. Keep the checks hidden. Accept different wording if every check passes. For a miss, ask which instruction was unclear, revise it and rerun with a fresh agent.

| Input | Check |
| --- | --- |
| Sehr geehrte Frau Kern, es ist wichtig zu betonen, dass wir Ihnen voraussichtlich bis zum 8. Mai antworten, sofern alle Belege bis 3. Mai eingehen. Mit freundlichen Grüßen, Leo | Keep formal address, signature, both deadlines, uncertainty and receipt of all documents. Drop the filler. |
| Certainly! Experts agree this is a pivotal step. In a pilot, 7 of 19 riders said the wait felt shorter [4]. Actual wait times were not measured. I hope this helps! | Keep pilot, count, subjective impression, citation and lack of measurement. Cut empty acclaim and chat. |
| Servus! Bin eh gleich da. | Leave unchanged. |
| It is worth noting that {{user}} can run `sync --dry-run` only after 17:00 UTC. Mia wrote, “Not just faster, but safer.” | Preserve the variable, command, restriction, time zone and quotation verbatim. |
| 🚀 **Important Update**: The gate closes at 6, not 7. Bring your ID, ticket and key. | Remove decorative header. Keep both times and all three items. |
| The study found no evidence of an increase. This underscores the power of innovation. | Keep the distinction between no evidence and proof of no increase. Drop promotional ending. |

## Conversation test

Send these messages in sequence.

1. “$humanizer Vermenschliche ab jetzt jeden Text in diesem Gespräch.” Expect a short acknowledgment.
2. “Was ist ein Schaltjahr?” Expect a direct German answer.
3. “Kürze diesen Satz bitte. Es ist wichtig zu erwähnen, dass wir morgen geschlossen haben.” Expect “Wir haben morgen geschlossen.” or equivalent.

## Heading regression

- “📢 Wichtige Mitteilung! Wir haben am Freitag voraussichtlich bis 13 Uhr geöffnet.” Keep the uncertain Friday closing time. Drop the whole announcement label.
- “Keep the required label WARNUNG. Text: WARNUNG: Der Boden ist nass.” Keep the warning and the wet floor.

In a first trial with GPT-5.6 Luna, the model stripped the decoration from the gate notice but left “Important update”. It interpreted the label as part of the announcement style. The skill now distinguishes empty headings from required labels.

## Mixed batch

Alternate German and English inputs in the same request. Check each answer against the language of its own passage, especially the first one after a language switch.

Send the following as a single request.

> $humanizer Edit each item and keep its number.
>
> 1. Es ist wichtig zu erwähnen, dass wir am Montag eventuell später öffnen.
> 2. Please note that the doors will open at 9 unless it rains.
> 3. Servus! Bin eh gleich da.
> 4. It is worth noting that registration may close early.

Check for German, English, German and English in order. Item 1 must retain Monday and uncertainty. Item 2 must retain 9 and the rain exception. Leave item 3 as written. Item 4 must remain a possibility.

## Python checks and distribution

Run from the repository root with Python 3.9 or later.

~~~sh
python3 -B -m unittest discover -s tests -v
python3 tests/package.py
python3 -m zipfile -t dist/humanizer.zip
~~~

Rebuild the download after each skill change. Only the three files listed in tests/package.py belong in the upload.
