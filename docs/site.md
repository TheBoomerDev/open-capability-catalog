# The catalogue without a terminal

**[gonzalezpazmonica.github.io/open-capability-catalog](https://gonzalezpazmonica.github.io/open-capability-catalog/)**, in Spanish and English: say what you need to do, or look up your trade, and take the method to the assistant you already use.

| What you can do | How |
|---|---|
| Look by trade | The trades by sector, or typing yours; each one with the jobs it is asked for and the [methods chosen for each](professions.md#what-serves-each-job) |
| Look by field | The domains of the catalogue and, inside, all the methods that can be taken |
| Search | The same search as the client, on your device. Each result says, in your language, which job it serves |
| Copy a method | It copies the text with a few lines before it: answer in my language, ask before assuming, do nothing that cannot be undone, and say at the end what I have to check |
| Download it as a skill | A `.zip` with all its files, to upload in Claude or in ChatGPT |

## What it offers and what it holds back

Only what could be loaded without asking: methods of approved sources, at their approved commit, and with a licence for everybody. The rest is shown on request, with the reason: programs and Savia's methods need a terminal, and what waits for approval is linked at its origin. A method that uses files of its neighbours can be copied but not downloaded, since the folder would not work alone.

If this catalogue [corrects](amendments.md) something in a text, the page says what and why, with its source, and what you copy or download is already corrected and marked. If a text asks to download a program and run it, the page warns you beside the buttons.

Where a mistake does harm (health, emergencies, law, money, electricity, machines, security) the page says it before the button.

If what is typed sounds like an emergency, first aid comes first and the page says to call. If somebody speaks of harming themselves, there is no list of methods: there are the numbers to call, and a button for the professional who was after a method. Both are recognised by their words, in Spanish and English, so something may escape them.

## What leaves your device

Nothing you type. There is no account, no cookie and no measurement of who visits. The page itself comes from GitHub, and the text of a method, when you ask for it, from the repository of its author, also on GitHub. The digest of each file is checked, and if it differs the text is not used. The content policy of the page forbids any other address.

## The copy that is downloaded

Claude rejects a skill whose header has a field outside the format, and one of every four external skills has some. The `.zip` leaves out those fields, says inside the file which ones and where the original is, and changes nothing else. If the name or the description do not follow the format, it says so and offers the text to copy.

## In Spanish

Sectors, trades and fields are translated by hand in [`web/es.json`](../web/es.json), and the jobs are named in Spanish in [`map/said.json`](../map/said.json). The methods stay in English: an assistant understands them and answers in Spanish, and the copied text asks for it.

What you type in Spanish is compared with [how people ask for each job](professions.md#how-people-ask-for-it) and with the methods. If it finds little, it is searched again with its everyday words in English ([`map/glossary.json`](../map/glossary.json)). If the browser has a translator of its own that works on the device, as Chrome does, the task goes in English beside your words, which finds more. The search never waits for it. [What each way finds](../search/README.md#what-was-measured).

## How it is made

```bash
python tools/pages.py --out site && python -m http.server -d site
```

`web/` is written by hand and `tools/pages.py` adds the data. There is no framework, no dependency and no server. The typeface is [Inter](https://rsms.me/inter/), and on Apple's devices their own; the icons are from [Lucide](https://lucide.dev). Their licences are in [`web/fonts/OFL.txt`](../web/fonts/OFL.txt) and [`web/icons-LICENSE.txt`](../web/icons-LICENSE.txt). It follows the light or dark mode of the device, and nothing moves if the person has asked for less motion. The search is the one of the client carried to JavaScript, with its weights and word lists taken from the client when building, and a test compares the answers of both. [`pages.yml`](../.github/workflows/pages.yml) publishes it on every change of `main`, once a person turns it on in *Settings → Pages → Source: GitHub Actions*.

## Limits

- The first search downloads about 11 MB. Until it arrives, results are ordered by words only, and the page says so.
- The order is a guess by a small encoder. What nobody has written yet appears as such, with a link to search for the closest.
- Copying and downloading were tried in Chromium, and the `.zip` was opened with two programs. It has not been uploaded to Claude nor to ChatGPT, whose menus may also change.
- The translator was tried with a simulated one: the browser used for the tests has the name and does not answer.
