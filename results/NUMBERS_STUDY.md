# Repositioning the market and participation numbers

Scope study for `3_outputs/manuscript.md`, lines 15–22 ("Games as Mainstream
Cultural Media"). Written 2026-12-10 against the manuscript as it stands and
against the primary sources, not against the draft's own paraphrases.

**Why this exists.** Reviewers raised fourteen comments on unsourced or
unscoped numbers — the single most consistent complaint in the draft review
(`results/REVIEWER_COMMENT_SYNTHESIS.md`). Three are load-bearing here:

> "is this up to date? how reliable is the source? (the one's I've seen are in
> this ballpark but games industry sources read differently than academic,
> etc.)" — David McHugh, anchored on the Newzoo sentence (C046)

> "presumably different methodology than Newzoo above - these numbers are
> distinctly out of sync" — David McHugh, on the Statista paragraph (C047)

> "While 'more than 212 million Americans' sounds impressive, it is a number
> that could use more context. Some slight descriptive elements as to which
> surveys are being referenced and what the surveys are covering specifically
> within games could drive this statement and number harder." — Jonathan
> Gronli (C171), with a reply from Katryna Starks: "That 60% of adults, 212
> million players probably includes mobile games, which are still games, but
> perhaps need to be specified into their own niche."

**Governance status — read before using the replacement prose.** Room 1 (Words
and numbers, Nov 16 2026; lead Chris Baker) reviewed David's strawman, which
reproduced the current L17/L18/L20 text verbatim under "C. Numbers (Current
language)". The Decisions box records an agreed definition and an agreed
roles/librarianship statement. **"Agreed on Impact/Numbers Text:" is blank.**
The group did not ratify any numbers language. Nothing below is a group
decision; it is a proposal for Chris Baker's room and the three named
committers (Scott Rice, Kathleen Smith, Katryna Starks) to accept, amend or
reject. Note also that the only numbers-specific substantive comment the room
captured (Starks, on mobile) is **not** addressed by the current text.

---

## 1. Audit table of every quantitative claim in L15–22

Line references are to `3_outputs/manuscript.md` as of 2026-12-10.

| # | Claim as written | Cited? | Apparent source | What is wrong or unverifiable |
|---|---|---|---|---|
| 1 | L17: "global game revenues at approximately \$189–197 billion annually" | Yes — (Newzoo, 2025) | Newzoo. The \$197B end is **not** in the Global Games Market Report 2025; it is Newzoo's December 2025 "State of Gaming / Year in review" revision | The in-corpus report (6AY5Q2NZ) says **\$188.8 billion for 2025, +3.4% YoY** — never \$189B and never a range. The range silently splices two Newzoo publications with different cut-offs (annual report, published mid-2025; year-end revision, Dec 18 2025, \$197B, +7.5%). "Annually" is wrong on both counts: both figures are single-year 2025 estimates, one of them a forecast. Also undated in-text and **absent from the reference list** (see audit note below) |
| 2 | L17: "an estimated 3.6 billion players worldwide" | Shares the Newzoo citation | Newzoo GGMR 2025, verified | Accurate (3.6B in 2025, +4.4% YoY) but under-described: Newzoo defines a player as anyone who played on PC, console, mobile or cloud **in the past six months**, and the 3.6B is a model output projected onto the online population — i.e. 61.5% of people with internet access, not 61.5% of humans. Excludes all tabletop play by construction |
| 3 | L17: "global recorded music revenues reached approximately \$31.7 billion in 2025 (IFPI, 2026)" | Yes | IFPI Global Music Report 2026, in corpus (Q5AX7AWD), verified | Figure correct. Scope not stated: it is record-company **trade (wholesale) value** — recorded music only. Publishing, songwriting, live and merchandise are outside the measure entirely. Comparing a wholesale rights figure to a consumer-spending figure is apples-to-oranges and the sentence does not say so |
| 4 | L17: "global box office revenues remain substantially below game industry revenues even when combined with theatrical admissions worldwide" | No | — | Unverifiable as written; "box office … combined with theatrical admissions" is not a measurable quantity (admissions are the unit, box office is their value). No figure, no year, no source. The underlying point is true — global box office was ~\$33.6B in 2025 per Gower Street Analytics — but the sentence as drafted cannot be checked |
| 5 | L17: "games now generate more revenue than the global film box office and recorded music industries combined" | No | — | Arithmetically true on these numbers (33.6 + 31.7 ≈ \$65B vs \$189–197B) but only because two narrow denominators are set against one broad numerator. Box office excludes streaming, home video and TV licensing; IFPI excludes publishing and live. State the comparison's limits or drop it |
| 6 | L17: "a position they have maintained for more than a decade" | No | — | **Not supported by anything in the corpus, and the decade claim is the weakest sentence in the passage.** Spot check 2015: Newzoo games \$91.5B vs box office ~\$38B + IFPI recorded music \$15.0B ≈ \$53B — so games did exceed the sum in 2015. The claim is plausible, but it rests on a year-by-year series the review does not hold and does not cite. Either cite the series or soften to "for several years" |
| 7 | L18: "Statista's video-gaming compendium estimates a global market of \$475.04 billion in 2024" | "(Statista, n.d.-a, n.d.-b)" at paragraph end | Statista *Video gaming worldwide* (XEC7KLHI) | **Year is wrong.** In the source chart, \$475.04bn is the **2024** bar in a 2019–2029 series — correct — but the in-corpus AI summary of that same document labels it "2023", and the review's own PDF is dated 2024-11-13, so the "2024" value is itself an estimate, not an actual. Citation is a bare `n.d.` with no retrieval date for a continuously-updated product |
| 8 | L18: "forecasts growth to \$691.31 billion by 2029" | Same | Same, verified | Correct, but it is a **forecast** five years out and is not flagged as one |
| 9 | L18: "84.1% of global internet users surveyed in Q2 2024 played games on some device, with smartphones the most common access point" | Same | Verified in source | **The attribution is wrong.** That figure is not Statista's own research: the chart's Source line reads DataReportal; GWI; Meltwater; We Are Social, among internet users aged 16–64. Statista is the aggregator, not the surveyor. Smartphone = 70.1% of internet users, same panel. The 16–64 internet-user base is also a much narrower population than "global" |
| 10 | L18: "global board-game revenue at \$8.3 billion in 2023 and card-game revenue at \$2.75 billion" | Same | Statista *Board games and card games* (EML4WF22 / 6EJVPA4N — duplicate entries, identical source text) | Both verified. Scope unstated: these are Statista Market Insights toys-&-hobby **retail product** segments. They count boxed product sold; they do not count TTRPG rulebooks, miniatures, play, or the library-relevant activity at all. The review's own scope includes TTRPGs, which sit in neither segment |
| 11 | L18: "roughly one quarter of U.S. adults ages 18-64 identified board or card games as a hobby in early 2024" | Same | Verified: Statista Consumer Insights, US, Q1 2024, 24%, 15,040–60,327 respondents per quarter, ages 18–64 | Closest thing to a well-specified claim in the passage. Worth keeping and worth stating its n |
| 12 | L20: "approximately 60 percent of adults report playing video games weekly" | **No citation** | ESA *Essential Facts* **2025** | Figure is real and exact: ESA 2025, adults 18–90, 60% play 1+ hour/week. But it is the 2025 edition, and claim 14 below is from the 2026 edition — the paragraph mixes two survey years |
| 13 | L20: "the average player is now thirty-six years old" | **No citation** | ESA *Essential Facts* **2025** | Correct for 2025 and **stale**: ESA 2026 reports 37. Also an average over players aged 5–90, not over adults |
| 14 | L20: "more than 212 million Americans play games regularly" | **No citation** | ESA *Essential Facts* **2026** (212.3M) | Two defects. (a) It is from a different edition than claims 12–13, so the paragraph is internally inconsistent by one survey year. (b) "play games" is wrong — ESA measures **video games only**, 1+ hour per week, ages 5–90, any platform including mobile. Gronli's comment is correct that readers cannot tell which population is meant. His own cross-check is instructive: the International Trade Administration reported "over 190 million" for a nearby year, and ESA's 2024 edition said 190.6M. The number moves with the edition and the question |
| 15 | L20: "reflecting participation across generations rather than within a narrowly defined youth market" | No | ESA generational table | Supportable from ESA 2026 (Gen X 56%, Boomers 50%, Silent 32%) but currently asserted, not shown |
| 16 | L20: "Internationally, gaming has become one of the most common forms of media engagement, rivaling and often surpassing participation in other entertainment activities" | **No citation** | — | Unverifiable. No comparator activity, no measure, no source. Recommend deletion; the Statista 84.1%-of-internet-users line already does this work with a real base |

**Reference-list audit note.** Of the sources cited in-text in this passage,
only `Statista. (n.d.-a)` and `Statista. (n.d.-b)` appear in the manuscript's
reference list (lines 777–778). **Newzoo (2025) and IFPI (2026) are cited at
line 17 and have no reference entry**, and ESA is neither cited nor listed.
(This passage is not alone: Bogost, Gee, Salen & Zimmerman and Steinkuehler are
cited at lines 15/24/26 and are also missing from the list. Flagging it here
because fixing L17–20 requires adding entries anyway.)

---

## 2. What each source actually measures

### Newzoo — Global Games Market Report 2025 (in corpus: 6AY5Q2NZ)

- **Population:** global, all ages; players = played a video game on PC,
  console, mobile or cloud in the past six months. Player/payer ratios come
  from the Global Gamer Study (73,000+ respondents, 36 markets) and are
  **projected onto the online population** using UN population and ITU
  internet-penetration figures — so the 3.6B is a modelled estimate, not a
  count, and its base is internet users (5.8B in 2025), not world population.
- **Year:** 2025. \$188.8B and 3.58–3.6B players are **forecasts** made in the
  mid-2025 free edition. Newzoo revised 2025 upward to **\$197B (+7.5%)** in a
  separate December 2025 release after January–November actuals; it also
  revised 2024 *downward* from \$187.7B to \$182.7B. Newzoo's own numbers are
  not a stable series across publications.
- **What is counted:** consumer spending on games **software and services**
  only — boxed and digital full-game purchases, in-game spending
  (microtransactions, DLC, in-game subscriptions), and console multi-game
  subscriptions. Nominal USD, before tax.
- **Explicitly excluded (Newzoo's own list):** taxes, second-hand trade,
  **advertising**, **hardware**, B2B services, gambling. Revenue is attributed
  to where the consumer lives. Forecasts are **not inflation-adjusted**.
- **Tabletop:** entirely out of scope.

### Statista — *Video gaming worldwide* compendium (in corpus: XEC7KLHI)

- **What it is:** a 76-slide aggregation dossier (PDF generated 2024-11-13),
  not a study. Each chart carries its own Source line. The back page lists
  ~25 upstream providers: AppMagic, DataReportal, Esports Charts, GWI,
  Market.us, Meltwater, Newzoo, Sensor Tower-adjacent vendors, Sony, YouGov,
  We Are Social, plus Statista's own Advertising & Media Insights, Consumer
  Insights and Market Insights lines. **Citing "Statista" flattens all of
  this.** Per-chart attribution is mandatory for any figure lifted from it.
- **The \$475.04B line:** "Video game market revenue worldwide 2019–2029,"
  Source: *Statista; Statista Advertising & Media Insights*; Note: "Worldwide;
  2019 to 2029; **digital and physical; all values are estimates**." \$475.04B
  is the 2024 point; \$691.31B is the 2029 forecast peak.
- **What that total counts:** the companion segment chart breaks the same
  total into **Mobile Games, Online Games, Download Games, Physically Sold
  Video Games, Cloud Gaming, Gaming Hardware, In-game Advertising, Gaming Live
  Streaming, Gaming Networks** — i.e. a whole-ecosystem "Games" segment of the
  media market.
- **The 84.1% line:** not Statista research. Source: DataReportal; GWI;
  Meltwater; We Are Social. Base: **internet users aged 16–64, Q2 2024**.
  Country range 97.1% (Philippines) to ~68.6% (Japan).

### Statista — *Board games and card games* (in corpus: EML4WF22 and 6EJVPA4N, duplicates)

- **Board games:** \$8.3B worldwide 2023 (peak), \$9.9B forecast 2028. Source:
  *Statista Market Insights*, the toys-&-hobby **retail product** segment. US
  \$2.61B, China \$1.175B, Japan \$465M.
- **Card games:** \$2.75B worldwide 2023, \$3.27B forecast 2028. US \$817.7M.
- **US hobby figure:** 23–24% of US adults **18–64** called board or card
  games one of their hobbies, Q1 2022–Q1 2024, 24% in Q1 2024. Source:
  *Statista Consumer Insights*, 15,040–60,327 respondents per quarter.
  Statista adds that this ranks only 10th among US hobbies.
- **TTRPGs:** the dossier touches them only incidentally (Kickstarter
  leaderboards naming *Avatar Legends: The Roleplaying Game*, *Cosmere RPG*).
  There is **no TTRPG market-size or participation estimate** in it.

### IFPI — Global Music Report 2026 (in corpus: Q5AX7AWD)

- **Population/year:** 58 reporting markets, calendar **2025**.
- **What is counted:** **trade (wholesale) value** — record companies' revenue
  from sale/licensing of recorded music to DSPs and retailers, net of
  discounts, returns, taxes and allowances; plus performance rights and
  synchronisation. US\$31.7B total (+6.4%, 11th consecutive growth year),
  streaming US\$22.0B / 69.6%.
- **Methodology:** figures are **self-reported by record companies** to IFPI,
  then grossed up by a per-market "coverage factor" to approximate 100% of the
  market including non-reporting independents and DIY artists.
- **Outside the measure entirely:** music publishing/songwriting, live
  performance, touring, merchandise. (For contrast, MIDiA's broader label-side
  definition puts 2025 recorded music at \$39.5B and publishing at a further
  \$12.2B.) A reader who treats \$31.7B as "the size of music" is wrong, and the
  review currently invites that reading.

### ESA — *Essential Facts About the U.S. Video Game Industry*

Two editions are in play. **The corpus holds the 2025 edition (YAFFWXSE); the
212 million figure is from the 2026 edition, which is not in the corpus.**

| | 2025 edition (in corpus) | 2026 edition (external) |
|---|---|---|
| Released | June 3, 2025 | June 3, 2026 |
| Fieldwork | YouGov online panel, US, **Feb 11–25, 2025** | YouGov online panel, US, **Feb 11–25, 2026** |
| n | 5,000 (4,000 players incl. 757 kids/teens; 1,000 non-players) | 13,545 (9,932 players incl. 1,961 kids/teens; 3,613 non-players) |
| Players | **205.1 million** Americans ages 5–90 | **212.3 million** (+3%, +7.2M) |
| Share of population | 64% play 1+ hr/week | 67% play 1+ hr/week |
| Adults 18–90 | **60%** (158.6M) | **63%** |
| Kids 5–17 | 84% (46.4M) | 84% |
| Average player age | **36** | **37** |
| Older cohorts | Gen X 52%, Boomers 49%, Silent 36% | Gen X 56%, Boomers 50%, Silent 32% |

- **What is counted:** **video games only**, on smartphone, tablet, PC,
  console or VR headset, at **1+ hour per week**. "Player" is defined by that
  threshold. Household-level questions asked of 18+ respondents are used to
  size players as young as 5 — i.e. children's play is partly **proxy-reported
  by adults**. Weighted to the US population on age, gender, ethnicity,
  education and census region (2026 adds state).
- **Mobile is included and is the largest platform.** 2026: mobile 73% of
  households and 75–87% of individual players by cohort, vs PC 52% and console
  44%. Starks's comment in the Room 1 thread is correct, and the review should
  say it rather than let the reader assume consoles.
- **Tabletop is not covered at all.** Search of both editions' full text
  returns **zero** occurrences of "board game", "tabletop", "card game" or
  "role-playing game" as play categories. Since the review's own GBLS
  definition explicitly includes board games, TTRPGs, and collectible/
  competitive card games, **ESA under-describes the review's scope** and must
  not be presented as evidence about "games" generally.
- **Who produces it:** the ESA is the US video game industry's trade
  association and lobby. Its members include Microsoft, Nintendo, Sony,
  Epic, Roblox, Take-Two, Tencent America, EA, Ubisoft and Wizards of the
  Coast. The report's stated purpose is advocacy ("Everyone Plays"); the
  survey work is contracted to YouGov, with Circana and Sensor Tower supplying
  sales and mobile data. It is a **professionally fielded, weighted panel
  survey commissioned by an interested party** — not peer-reviewed, not an
  official statistic, and not neutral in framing.
- **One ESA datum the review should want:** 2026 edition, "How Players
  Acquired Games in the Past 12 Months" — **8% of players age 8+ borrowed or
  rented a game from a service or library.** That is directly relevant to GBLS
  and currently unused anywhere in the manuscript.

### Why \$189–197B and \$475.04B are not contradictory

They measure different things, and the gap is almost entirely definitional:

| | Newzoo ~\$188.8–197B (2025) | Statista \$475.04B (2024) |
|---|---|---|
| Unit | Consumer spending on games software & services | Revenue of the whole "Games" segment of the media market |
| Hardware | **Excluded** | **Included** (Gaming Hardware segment) |
| Advertising | **Excluded** | **Included** (In-game Advertising segment) |
| Live streaming / networks | Excluded | Included (Gaming Live Streaming, Gaming Networks) |
| Basis | Top-down model + 130+ company filings + 73k-respondent panel | Aggregated multi-vendor estimates; "all values are estimates" |

So the honest sentence is: Newzoo is a **software-and-services spending**
figure; Statista's is a **whole-ecosystem** figure that adds hardware,
in-game advertising, live streaming and gaming networks. The two are not
rival estimates of the same quantity and should never be set side by side
without that sentence. (I have **not** been able to verify a line-item
reconciliation that accounts for the full \$280B difference — Statista's
segment splits are published as a stacked chart without printed values in the
in-corpus PDF. Do not claim the difference is *exactly* hardware plus ads.)

---

## 3. The US participation figures — resolved

All three claims at L20 trace to ESA *Essential Facts*, and **they come from
two different editions**:

| Claim at L20 | Actual source | Actual figure |
|---|---|---|
| "approximately 60 percent of adults … weekly" | ESA 2025, fielded Feb 11–25 2025, n=5,000 | 60% of adults 18–90 play 1+ hr/week (158.6M). ESA 2026 says 63% |
| "average player is now thirty-six years old" | ESA 2025 | 36, averaged over players aged 5–90. ESA 2026 says **37** |
| "more than 212 million Americans play games regularly" | ESA **2026**, fielded Feb 11–25 2026, n=13,545 | 212.3 million Americans ages 5–90 play **video games** 1+ hr/week = 67% of the population |

Gronli's instinct was right that the number is survey-dependent. The ESA
series alone: 190.6M (2024 edition) → 205.1M (2025) → 212.3M (2026). An
earlier ESA release he cites reported 212.6M weekly players in 2023 on a
*different* methodology (Circana, April 2023, n≈4,000, 65% of Americans) — so
212M has meant two different things in two different ESA years. The
International Trade Administration's "over 190 million" for 2023 is a third
value again. The figure is not wrong; it is **edition-, threshold- and
instrument-dependent**, and must be reported with all three.

**Does ESA cover tabletop? No.** Neither edition mentions board games, card
games or TTRPGs as play categories anywhere in its text. The review's
definition — ratified by Room 1 — covers "video games, board games, tabletop
role-playing games (TTRPGs), virtual and augmented reality, alternate reality
games, collectible or competitive card games." Citing ESA as evidence for
"games" participation therefore **under-describes the review's own scope by
most of its formats**. The honest construction is to use ESA for video games,
use Statista Consumer Insights for US board/card hobby identification, and
state plainly that **no comparable national estimate for TTRPG participation
exists in this corpus** — the public estimates that exist (Researchscape's
~16–23% lifetime D&D/TTRPG play among US adults; a 2025 insurer-commissioned
3,000-person tri-national survey at ~29% US ever-played) come from small
omnibus panels with ±4pt credibility intervals and known category confusion
between tabletop and video-game RPGs. **Do not import them as facts.** Name
the gap; it is a finding, and it belongs in the research agenda.

---

## 4. Replacement prose

Paste-ready. Replaces L17–L20. Every figure traced above; scope and date
inline; the rhetorical purpose (games are mainstream, not marginal) preserved.

> The growth of the game industry illustrates this transformation. Newzoo, a
> games-industry market research firm, estimated global consumer spending on
> game software and services at \$188.8 billion for 2025 and later revised that
> estimate upward to approximately \$197 billion on the basis of
> January–November actuals; the same report put the global player base at
> roughly 3.6 billion people who had played a video game on PC, console,
> mobile or cloud in the previous six months, equivalent to about 62% of the
> world's online population (Newzoo, 2025a, 2025b). Newzoo's revenue figure
> counts purchases of games and in-game content and excludes hardware,
> advertising, second-hand sales and taxes. For comparison, global recorded
> music revenues — measured as record companies' wholesale trade value, which
> excludes publishing and live performance — reached \$31.7 billion in 2025
> (IFPI, 2026), and the global theatrical box office was estimated at
> \$33.6 billion for 2025 (Gower Street Analytics, 2026). Each of these three
> figures measures something different, and the comparison is useful only as
> an order-of-magnitude indication that games are now a cultural industry of
> comparable or greater commercial scale, not as a like-for-like ranking.
>
> Broader estimates that count the whole games ecosystem are larger still, and
> the difference is definitional rather than a disagreement about the facts.
> Statista's aggregated video-gaming dossier estimated the worldwide "Games"
> segment of the media market at \$475.04 billion in 2024, with a forecast of
> \$691.31 billion by 2029 (Statista, 2024a). That total is roughly two and a
> half times Newzoo's because it additionally includes gaming hardware,
> in-game advertising, live streaming and gaming network services, where
> Newzoo's figure covers software and services alone; all of its values are
> published as estimates. On participation, 84.1% of internet users aged 16 to
> 64 surveyed in the second quarter of 2024 reported playing games on some
> device, with smartphones the most common access point at 70.1% — figures
> collected by GWI and reported via DataReportal, Meltwater and We Are Social
> rather than by Statista itself (Statista, 2024a).
>
> Tabletop formats are smaller as retail markets but ordinary as pastimes.
> Statista's market data placed worldwide board-game revenue at \$8.3 billion
> and card-game revenue at \$2.75 billion in 2023, both measured as retail
> product sales rather than as play (Statista, 2024b). Surveyed separately,
> 24% of US adults aged 18 to 64 named board or card games as one of their
> hobbies in the first quarter of 2024, a share that had held between 23% and
> 24% across the preceding two years (Statista Consumer Insights, reported in
> Statista, 2024b). Comparable national estimates of tabletop role-playing
> game participation are not available from these sources, and the review
> treats that absence as a gap in the evidence rather than as evidence of
> absence.
>
> Economic indicators tell only part of the story. In the United States, the
> Entertainment Software Association's 2026 *Essential Facts* report estimated
> that 212.3 million Americans aged 5 to 90 — 67% of the population — play
> video games for at least one hour per week, up from 205.1 million (64%) in
> its 2025 report. Participation extends well beyond young people: 63% of
> adults aged 18 to 90 play weekly, including 71% of Millennials, 56% of
> Generation X, 50% of Boomers and 32% of the Silent Generation, and the
> average player is 37 years old (Entertainment Software Association, 2026).
> Three qualifications matter for libraries. First, this measure counts video
> games on any device, and mobile is the largest platform — 73% of US
> households and the majority of players in every generation play on phones or
> tablets — so the figure describes a population whose play is substantially
> casual and mobile rather than console-centred. Second, it counts video games
> only: ESA does not survey board games, card games or tabletop role-playing
> games, which this review includes within games-based library services, so
> the 212.3 million figure under-describes rather than overstates the breadth
> of play libraries encounter. Third, *Essential Facts* is a weighted online
> panel survey (YouGov, fielded 11–25 February 2026, n = 13,545) commissioned
> and published by the US video game industry's trade association, and its
> year-on-year figures move with both the sample and the question wording; it
> is best read as the industry's own best estimate of its audience rather than
> as an official statistic. Taken together, these sources establish that games
> are an ordinary feature of contemporary media life across age groups — which
> is the only claim this section needs them to support. None of them is
> evidence about library outcomes.

### Reference entries to add

```
Entertainment Software Association. (2026). Essential facts about the U.S.
  video game industry. https://www.theesa.com/resources/essential-facts-about-the-us-video-game-industry/2026-data/

Entertainment Software Association. (2025). Essential facts about the U.S.
  video game industry. https://www.theesa.com/resources/essential-facts-about-the-us-video-game-industry/
  [cite only if the 2025 comparison figures are retained]

Gower Street Analytics. (2026, January). Highest grossing December since 2019
  adds $3.5bn for $33.6bn global total in 2025. https://gower.st/

International Federation of the Phonographic Industry. (2026). Global music
  report 2026: State of the industry. IFPI.

Newzoo. (2025a). Global games market report 2025 (free edition). Newzoo.

Newzoo. (2025b, December 18). State of gaming in 2025 [year-end revision].
  Newzoo.

Statista. (2024a). Video gaming worldwide [Digital & trends report].
  Statista. [retrieval date required]

Statista. (2024b). Board games and card games [Industries & markets report].
  Statista. [retrieval date required]
```

Replace the existing `Statista. (n.d.-a)` / `(n.d.-b)` entries: `n.d.` is not
acceptable for a continuously-revised commercial database. Both in-corpus PDFs
carry generation dates (2024-11-13 for *Video gaming worldwide*; 2024-09-18
for *Board games and card games*) which can serve as retrieval dates.

### Smaller fixes in the same passage

- Delete "a position they have maintained for more than a decade" unless
  someone will source the year-by-year series. The spot check for 2015 holds,
  but one spot check is not a decade.
- Delete "Internationally, gaming has become one of the most common forms of
  media engagement, rivaling and often surpassing participation in other
  entertainment activities." It is unverifiable and the 84.1% sentence already
  does the work.
- Add Newzoo, IFPI, Bogost, Gee, Salen & Zimmerman and Steinkuehler to the
  reference list — all are cited in L15–17 and none is listed.
- Consider adding the ESA 2026 datum that **8% of players aged 8+ borrowed or
  rented a game from a service or library** in the past 12 months. It is the
  only library-relevant number in any of these market sources.

---

## 5. What the corpus itself supports

Searched all 348 article JSONs in `site/public/data/articles/` plus
`1_coded_gbls_corpus_articles/` and `0_human_sources/source_texts/`.

**In corpus — citable from local source text and PDF:**

| Source | ID(s) | Holds | Use for |
|---|---|---|---|
| Newzoo, *Global Games Market Report 2025* | 6AY5Q2NZ | Full PDF + extracted text. \$188.8B 2025, 3.6B players, 61.5% of online population, platform splits, full methodology and exclusion list | L17 revenue and player claims, and the Newzoo-vs-Statista reconciliation |
| Statista, *Video gaming worldwide* | XEC7KLHI | Full 76-slide PDF + text. \$475.04B (2024), \$691.31B (2029F), 84.1%/70.1% device data with upstream attribution, segment list | L18 ecosystem figure, device/penetration claims |
| Statista, *Board games and card games* | EML4WF22, 6EJVPA4N | **Duplicate records, byte-identical source text.** \$8.3B board / \$2.75B card 2023, US 23–24% hobby series, BGG and Kickstarter data | L18 tabletop claims |
| ESA, *Essential Facts* **2025** | YAFFWXSE | Full PDF + text. 205.1M, 64%, adults 60%, avg age 36, generational table, full YouGov methodology | The 60%-of-adults and age-36 claims — but these are the **2025** figures |
| IFPI, *Global Music Report 2026* | Q5AX7AWD | Full PDF + text. \$31.7B 2025, +6.4%, streaming \$22.0B | L17 music comparator |
| Nicholson (2009), *Go back to start* | NICH2009 | Human-verified summary. Telephone survey, **random sample of 400 US public libraries**, 95.5% response rate, 77% supported gaming in some form (≥7 in 10 allowing ±5%); plus a separate self-selected call yielding 1,964 programmes from 313 libraries which Nicholson states is not generalisable | **The strongest participation evidence in the whole corpus for a library claim** — and it is about libraries, not consumers. Not currently cited in this passage |
| Nicholson (2013), *Playing in the past* | TRYWDQ2Z | In corpus and in the reference list | Historical framing |

**Must be cited externally — not in corpus:**

- **ESA *Essential Facts* 2026** — the actual source of the 212.3M figure and
  of the current 63%/age-37 numbers. The corpus holds only the 2025 edition.
  If the review cites 212 million it is citing a document the project does not
  hold; add it to Zotero and the article store.
- **Newzoo's December 2025 year-end revision** (\$197B, +7.5%) — the origin of
  the upper bound in the "\$189–197 billion" range. Separate publication from
  6AY5Q2NZ.
- **Global box office** — no source of any kind in corpus. Gower Street
  Analytics (\$33.55–33.6B for 2025) or Comscore must be cited externally, or
  the box-office comparison dropped.
- **Any TTRPG participation estimate** — nothing in corpus. The external
  options are weak (small omnibus panels, ±4pt, known category confusion).
  Recommend naming the gap rather than citing them.
- **US population denominator** — if the review converts percentages to head
  counts it should cite Census (341.8M resident population, July 1 2025,
  Vintage 2025) rather than relying on ESA's internal arithmetic.

**Housekeeping found during the search:**

1. `XEC7KLHI` has citation string `statistaunknown(XEC7KLHI)` and
   `referenceMetadata.Year = "unknown"`. It is *Video gaming worldwide*,
   PDF generated 2024-11-13. Fix the citation record.
2. `EML4WF22` and `6EJVPA4N` are the **same Statista board/card report
   ingested twice** (identical source-text hash). One should be merged or
   retired, or corpus counts double-count it.
3. The AI summary attached to `XEC7KLHI` states "\$475.04 billion in **2023**."
   The underlying chart puts \$475.04B at **2024** (2023 = \$428.32B). The
   manuscript happens to say 2024 and is right; the summary is wrong. Worth a
   correction note in the summary store, since a later author reading the
   summary rather than the PDF would reintroduce the error.

---

## 6. Recommendation on industry vs academic sources

The reviewer's observation — "games industry sources read differently than
academic" — is correct and the answer is not to purge industry figures. There
is no academic or official substitute: no national statistical agency measures
global games revenue or US play participation, and the peer-reviewed
literature that needs such numbers cites Newzoo, ESA and Statista too. The
answer is to cite them as what they are.

**1. Do not lead with revenue.** The section's claim is that games are
mainstream cultural media. Participation and demographic breadth prove that
better than dollars, and participation figures are also the ones a librarian
can act on. Reorder: participation first, revenue second as corroboration. The
current order makes the review's opening argument an economic one, which is
both the least library-relevant framing and the one most exposed to
methodology disputes.

**2. Attribute to the producer, not the aggregator, and name the interest.**
"Statista" is not a source; the chart's own Source line is. "ESA" should be
introduced as the US video game industry's trade association on first use —
once, neutrally, without editorialising. Readers of an LIS review are entitled
to know who paid for the number.

**3. State scope, year, instrument and base inline — every time.** The minimum
viable form: *what population, which year, what counted, who fielded it.*
E.g. "Newzoo's estimate of consumer spending on game software and services,
excluding hardware and advertising, for 2025" or "a weighted YouGov panel
survey of 13,545 US respondents fielded in February 2026 for the industry's
trade association." This is the fix for all fourteen numbers comments and it
costs one clause per figure.

**4. Treat forecasts as forecasts.** \$691.31B by 2029 and \$197B for 2025 are
projections. Label them. Newzoo's own \$187.7B → \$182.7B revision of 2024
shows how much a single vendor's "actual" can move.

**5. Never juxtapose two market sizes without a reconciliation sentence.**
This is exactly what triggered C047. Either explain the definitional
difference in one sentence, or use only one figure.

**6. Keep industry and scholarly claims in separate registers.** A one-line
closing qualification does real work here and the current draft already
gestures at it ("These figures do not evidence library outcomes"). Keep that
sentence and strengthen it: market and participation data establish that games
are an ordinary media form; they say nothing about whether a library programme
works. Everything in the review's evidence sections should rest on the
scholarly corpus, not on these sources.

**7. Prefer in-library evidence when the claim is about libraries.** The
passage currently has no library participation figure at all, while the corpus
holds Nicholson's (2009) probability sample — a random sample of 400 US public
libraries with a 95.5% response rate finding 77% supporting gaming in some
form. It is sixteen years old and should be flagged as such, but it is
methodologically the strongest participation number the project owns, and its
age is itself an argument for the project's own survey. Consider ending the
section on it rather than on consumer spending.

**8. Date-stamp the whole passage.** These figures go stale annually on a
predictable schedule — ESA publishes in early June, IFPI in March, Newzoo's
free edition mid-year with a December revision. For a living review, add a
footnote: "Market and participation figures in this section reflect sources
published through <month year>; see changelog for revisions." That converts a
recurring correction into a maintenance task.

---

## Open items for Room 1

1. **The numbers text has never been ratified.** The Decisions box entry
   "Agreed on Impact/Numbers Text:" is blank. Section 4 above needs Chris
   Baker's room to adopt, amend or reject it.
2. **Katryna Starks's mobile point is unaddressed in the current draft** and
   is incorporated in §4. Confirm the framing is what she meant.
3. **Decide whether to cite ESA 2026 at all**, given the project does not hold
   it. Either ingest it into the corpus and the Zotero library, or retreat to
   the 2025 edition the project does hold and report 205.1M / 64% / age 36
   consistently. Mixing editions, as the draft now does, is the one defect
   here that is unambiguously an error rather than a matter of framing.
4. **Resolve the duplicate Statista record** (EML4WF22 / 6EJVPA4N) and the
   `statistaunknown` citation string before the next corpus count is published.
