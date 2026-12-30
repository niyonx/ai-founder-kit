# AFK: the AI Founder Kit

**Don't ask 100 fake buyers. Get 3 real ones.**

Free skills for Claude Code that take you from idea to away from your desk job with your own app or website, one step at a time. Made by [@nigel.afk](https://www.instagram.com/nigel.afk/), who quit as a software architect in March 2026 to live off his own apps.

## Install

You need [Claude Code](https://claude.com/claude-code). Paste this into it:

```
Install the skills from https://github.com/niyonx/ai-founder-kit into my personal Claude skills folder (~/.claude/skills), then tell me when I can type /afk.
```

Or run these two lines in your terminal:

```bash
git clone https://github.com/niyonx/ai-founder-kit.git
mkdir -p ~/.claude/skills && cp -R ai-founder-kit/skills/* ~/.claude/skills/
```

Or as a plugin, where the command is `/afk:afk`:

```bash
claude plugin install afk --marketplace niyonx/ai-founder-kit
```

Start Claude Code again, open an empty folder for your idea, and type `/afk`. Use the same folder each time, because that's where your progress is saved.

## How it works

Type `/afk` and say where you're at. It shows your scoreboard and starts the right step. That's the only command you need to remember.

```
Stage 1 of 5: Start
People messaged: 8 of 10
Replied: 5
Paid: 1 of 3
Monthly profit: $0 of $4,000 to quit
Next: send the offer to the 4 who replied
```

*(Example numbers.)* Only real people count. Someone saying "nice idea" doesn't.

## The five stages

| Stage | Skill | What you get | You move on when |
|---|---|---|---|
| **1. Start** | `afk-idea` | An app or website worth building, from your own job and life | |
| | `afk-check` | Test it, change it or drop it, and a plan for the week | |
| | `afk` | Your first paying users: who to ask, one offer and the messages | 3 real people paid you |
| **2. Build** | `afk-build` | The smallest version worth paying for | |
| | `afk-price` | A price, what's free and what's paid, and a way to get paid | One customer uses it without your help |
| **3. Get customers** | `afk-found` | A plan to show up on Google and ChatGPT | |
| | `afk-post` | A week of posts and short videos about your app | New strangers find you every week |
| **4. Run it** | `afk-money` | What you really keep each month, and where it leaks | You know your monthly profit |
| **5. Leave** | `afk-money` | How much it must earn before it could replace your wage | You hit your number |

All of these are still being tested. So far we've tried them on made-up requests, not with real people, and several didn't pass our own strictest tests. Tell us where they let you down.

**If you installed this before:** `afk-first` is gone and `/afk` does that job now. Delete the `afk-first` folder from `~/.claude/skills`.

Your progress is kept in one file, `afk.md`, in your own folder, so each step knows what the last one found. It will hold names of people you talked to, so keep it private.

The idea check runs one small Python script that reads public App Store reviews, Hacker News and Stack Exchange. No account or key needed.

## What it won't do
- Promise you customers or income.
- Make up people, quotes or numbers.
- Send anything for you. You press send.

Prices, dates and rules it finds can be wrong or out of date, so check anything important. It isn't financial, legal or tax advice.

Tried it? [Tell me what confused you](https://github.com/niyonx/ai-founder-kit/issues). MIT licence.
