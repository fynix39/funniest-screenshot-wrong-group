# Funniest Screenshot On Your Phone

[![make.fun](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41.svg)](https://make.fun/c/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
[![rank](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/fynix39/funniest-screenshot-wrong-group/rank.svg)](https://make.fun/c/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
[![reward](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/fynix39/funniest-screenshot-wrong-group/reward.svg)](https://make.fun/c/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)

Entry for the make.fun bounty
[Funniest Screenshot On Your Phone](https://make.fun/c/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
($2, sponsor u-mfnakmal).

## The picture

A WhatsApp-style phone screenshot of the most universal phone
disaster: a message sent to the wrong group chat.

> **Mike:** Q4 deck is in the drive
> **Sarah · HR:** Thanks Mike, reviewing now
> **You:** babe, the pics are in your inbox
> **You:** wrong group. SORRY.
> **Sarah · HR:** We saw them.
> *You left the group*

No caption laid on top, no meme template — the situation carries the
joke: a romantic text lands in front of 47 work colleagues, HR
answers, and the only move left is leaving the group. The frame is a
full phone screen (status bar at 21:47 with a 6% battery, group
header, date pill, end-to-end-encryption notice, read ticks), so it
reads as a screenshot that simply happened.

## How it is built

`render.py` draws the screenshot from scratch with Pillow
(576×1024, deterministic — two runs produce byte-identical PNGs) and
writes `entry.png`. `main.ts` (Node 22, stdlib only) validates that
PNG — magic bytes, at most 1 MiB, at most 1024×1024 — and copies it
to `/output/entry.png`. No network, no secrets, nothing read from
outside this repository.

## Run it

```sh
node main.ts   # writes /output/entry.png (66,122 bytes, 576x1024)
```
