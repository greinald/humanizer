# Humanizer

A writing skill for German and English. It cuts stock phrases while keeping the details your reader needs.

> Es ist wichtig zu betonen, dass wir deinen Antrag voraussichtlich bis Freitag prüfen werden.

**After**

> Wir prüfen deinen Antrag voraussichtlich bis Freitag.

The word *voraussichtlich* matters. Without it, an estimate becomes a promise.

## Install

Open the extracted project folder. Copy the entire [humanizer folder](skills/humanizer) into your project's `.agents/skills/` directory. The installed file should be at `.agents/skills/humanizer/SKILL.md`.

On macOS or Linux, run these commands from the extracted folder to install into a project. Replace the example path first. The commands stop if the skill already exists.

```sh
project="/path/to/your/project"
test -d "$project" &&
  mkdir -p "$project/.agents/skills" &&
  mkdir "$project/.agents/skills/humanizer" &&
  cp -R skills/humanizer/. "$project/.agents/skills/humanizer/"
```

For another agent that supports SKILL.md, copy the entire [humanizer folder](skills/humanizer) into its skills directory. Keep the references folder alongside SKILL.md. The skill needs no packages or web requests.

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
