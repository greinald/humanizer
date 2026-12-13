# Humanizer

A writing skill for German and English. It cuts stock phrases while keeping the details your reader needs.

> Es ist wichtig zu betonen, dass wir deinen Antrag voraussichtlich bis Freitag prüfen werden.

**After**

> Wir prüfen deinen Antrag voraussichtlich bis Freitag.

The word *voraussichtlich* matters. Without it, an estimate becomes a promise.

## Get Humanizer

[Download the skill ZIP](https://github.com/greinald/humanizer/raw/refs/heads/main/dist/humanizer.zip) · [Inspect the skill folder](skills/humanizer) · [Read the writing checklist](skills/humanizer/references/checklist.md)

**ChatGPT** — Where Skills is available, open Plugins → Skills → Add → Upload from your computer. Use the skill ZIP above. It contains the instructions, checklist and Python script. Review them before uploading. ChatGPT scans uploads and can block installation. A successful local test does not guarantee approval. See [OpenAI’s guide](https://help.openai.com/en/articles/20001066-skills-in-chatgpt).

**Any chat** — For a one-off edit, paste the following request with your passage. This covers the writing step only.

> Rewrite the passage in its original language and voice. Cut empty headings, stock phrases and unsupported praise. Keep names, dates, uncertainty, warnings, quotes and citations intact. Leave good sentences alone. Return just the revised passage.

**Codex** — Extract the skill ZIP and put its humanizer folder in your project's .agents/skills/ directory. If you have the full repository instead, follow the steps below.

## Install from source

Open the extracted project folder. Copy the entire [humanizer folder](skills/humanizer) into your project's `.agents/skills/` directory. The installed file should be at `.agents/skills/humanizer/SKILL.md`.

On macOS or Linux, run these commands from the extracted folder to install into a project. Replace the example path first. The commands stop if the skill already exists.

```sh
project="/path/to/your/project"
test -d "$project" &&
  mkdir -p "$project/.agents/skills" &&
  mkdir "$project/.agents/skills/humanizer" &&
  cp -R skills/humanizer/. "$project/.agents/skills/humanizer/"
```

For another agent that supports SKILL.md, copy the entire [humanizer folder](skills/humanizer) into its skills directory. Keep both scripts and references alongside SKILL.md. Automated cleanup needs Python 3.9 or later and uses only the standard library. The script runs offline.

## Clean text without an installation

From the extracted humanizer folder containing SKILL.md, run the following commands. In the source repository, first change into skills/humanizer. On Windows use py -3 in place of python3.

~~~sh
python3 scripts/clean_text.py --check input.txt
python3 scripts/clean_text.py --report input.txt -o cleaned.txt
python3 scripts/clean_text.py --check cleaned.txt
~~~

The first command audits UTF-8 text. The second creates a new file and refuses to overwrite an existing one. The last checks for remaining edits. In check mode, exit 0 means no pending edits, 1 means edits are available and 2 means an error. Read the JSON counts on stderr for protected and review items. With no file arguments the script reads stdin and writes cleaned text to stdout.

- Default cleanup removes stray zero-width marks, soft hyphens, byte order marks, control characters, Unicode tag payloads and stray variation selectors. It converts unusual spaces to ordinary spaces. It preserves tabs and CRLF.
- The script uses context to keep common emoji, script joiners, direction marks and mathematical operators. It reports ambiguous characters such as private-use glyphs. Review the result when reading order, typography or word boundaries matter.
- Common Markdown code spans, fenced blocks, URLs and double-brace templates receive basic protection. Separate any exact quotations or other literal content first. This is a prose tool with limited Markdown recognition.
- Use --plain to include protected spans. Add --strict only if you accept losing meaningful formatting, including joined emoji and some multilingual spelling.
- To remove an exact visible stamp on a line of its own, run the command below. It removes every matching line after character cleanup, including inside code in plain mode.

~~~sh
python3 scripts/clean_text.py --plain --watermark-line "DRAFT COPY" input.txt -o unstamped.txt
~~~

Characters alone cannot establish that a text is watermarked. This tool cannot reliably identify statistical watermarks encoded in word choices. It does not process image overlays, rich document metadata or hidden HTML styling.

## Try it

Start a new chat in the project and invoke the skill by name.

> $humanizer Vermenschliche ab jetzt jeden Text in diesem Gespräch. Behalte meine Ausdrucksweise bei.

> $humanizer Rewrite this for a colleague. It is worth noting that the meeting has been postponed until Thursday.

Expected reply to the second prompt

> The meeting has been postponed until Thursday.

For a single edit, paste your text after the request. For ongoing use, say “from now on”. Later questions still get answers. Say “stop using humanizer” to switch it off.

## How it works

The [editing checklist](skills/humanizer/references/checklist.md) adapts [Wikipedia's field guide](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) to everyday writing. It covers claims, sentence patterns and formatting, with separate checks for citations and wiki discussions. Style alone cannot establish who wrote a passage. The skill makes no promises about detector scores.

[Run the writing tests](tests/README.md) to check a model's edits.
