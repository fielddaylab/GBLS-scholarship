# Practitioner constraints: insertable guidance for five unaddressed preconditions

Prepared 2026-12-11 for the GBLS living literature review. Addresses reviewer comments
on privacy/data governance, licensing/EULAs, sustainability/funding, onboarding burden,
and the archival-vs-circulating tension.

**Sources used.** `3_outputs/manuscript.md` (820 lines; body L1–L515, references L516–L820);
`data/raw/draft_comments/comment_dossier.md` (188 comments, 66 replies);
`data/raw/draft_comments/contributor_table.csv` (verified roles);
`data/raw/meeting_notes/Room 2 — Infrastructure and evidence` and `Room 1.txt`;
348 coded article JSON files in `site/public/data/articles/` (342 distinct works after
deduplicating 5 citation groups — note this is **348 files, not 337**, and the
duplicates are 3× Seay 2019, 2× Seay 2018 ×2 variants, 2× Vanden Elzen & Roush 2013,
2× Dahya et al. 2021).

Every legal and policy claim below carries its source. Claims I could not verify are
marked **NEEDS VERIFICATION** inline and are not stated as fact.

---

## 0. One correction to make before using these quotes

The constraint comments are real, first-hand and credibility-critical, but the
attribution in the briefing I was given does not match the project's own verified
contributor table (`data/raw/draft_comments/contributor_table.csv`, which records an
`affiliation_evidence` string and a `verified` flag per row). Getting this right matters
precisely because the argument is "practitioners are telling you this."

| Pseudonym | Name | Verified role | Verified by |
|---|---|---|---|
| C002 | David McHugh | LIS faculty — Teaching Faculty III & Instruction Manager, iSchool; holds MLIS | institutional staff page |
| C007 | Diane Robson | **Practising librarian (games specialist)** — Games and Education Librarian, university media library; MLIS | university faculty profile; ALA GameRT spotlight |
| C015 | Christopher Baker | **State library agency** — Public Library Consultant, Games and Learning Consultant | state DPI staff listing |
| C003 | M. Strittmater | **Practising librarian** — Adult Programming & Outreach Librarian, public library | staff directory; board minutes |
| C013 | Simon | **Practising librarian** — Youth Librarian / Head of Youth Services, public library | municipal staff page |
| C004 | Sara White | **State library agency** — Youth Services Consultant | state library programme pages |
| C006 | Spencer Micka | Information science student (BS English & Information Science) | university graduation programme |
| C008 | Anonymous (signs "Laura Turpin") | **Not resolvable via the Drive API; role unverified** | — |

Four of the five constraint quotes the review most needs — privacy, licensing,
sustainability, onboarding — come from the **LIS-faculty reviewer (McHugh)**, who wrote
101–102 of 188 comments (54%). The archival-vs-circulating tension is the one raised by
a verified practising games librarian (Robson) and seconded by McHugh. The grant-cliff
reply is from the unresolvable anonymous commenter.

So the honest framing is: *"these constraints were named repeatedly across the review,
most often by the reviewer who teaches games-based librarianship and by a practising
games librarian, and were ratified by the Room 2 breakout group as a decision the paper
owes its readers."* That is still the strongest claim in the comment set. It is not
"nine practising librarians independently said this," and the review should not say so —
one reviewer's volume dominates the corpus, and overstating independent agreement is
exactly the error reviewers flagged about the opening numbers.

The Room 2 charge sheet is the better warrant anyway. Room 2's own framing, written
before the meeting, lists as decision (d): **"how we resolve the equity-data vs
minimal-patron-data collision"** (Room 2 doc, L5). That is a group commitment, not one
reviewer's opinion.

---

## 1. PRIVACY AND DATA GOVERNANCE

### 1.1 The constraint, stated precisely

Library professional ethics and state law do not merely discourage patron-level tracking;
they make the default answer *no*, and they place the burden of justification on the
library. The review currently recommends evaluation designs that cannot be executed under
that default.

The LIS-faculty reviewer, commenting on **National Survey and Needs-Assessment Agenda**
(dossier C060):

> "this is tough to collect in library settings and library records collection
> conventions skew towards minimal patron data collection (privacy is a core value).
> So... what are we realistically recommending here?"

The same reviewer, on **Build Institutional Capacity and Sustainable Service Models**
(C021), supplied the fix as well as the complaint:

> "ALA should have some relevant resources, values, etc. on privacy, some of which would
> be relevant here."

An information science student reviewer pressed the methodological consequence on
**Comparative, Longitudinal, and Implementation Research** (C007):

> "If we recommend Longitudinal research as a possibility, we need to specify how this
> can be achieved within the constraints of librarianship in regard to privacy, data
> retention, and necessary compatibilities future research should consider and account
> for... How are patrons uniquely identified for the purposes of longitudinal research
> integrity, while also protecting their privacy from triangulation (i.e. patron
> re-identification)."

and on **Evaluate, Adapt, and Decide What to Sustain** (C150):

> "a significant barrier to the collection, retention, and evaluation of such data is not
> only a consequence of competing institutional factors related to patron data privacy
> measures, but also guidance on a framework-based implementation exemplar... if there is
> not already study (or studies) published with empirical or proposed framework exemplars
> for collecting such evidence, I would suggest it be explicitly noted as such."

The Nov 16 meeting summary records the group reaching the same conclusion and treating it
as a feature rather than only a limitation:

> "Privacy is a tenet of librarianship, so we will never have Steam-style aggregate data
> — and that is partly a benefit."

### 1.2 Why the current text fails

The review asks for patron-level attributes in four separate places and never once names
the ethical or statutory constraint, never distinguishes aggregate from individual data,
and never uses the words *consent*, *anonymous*, *de-identified*, *opt-in*, *IRB*, or
*ALA Code of Ethics*. Verified by string search of `manuscript.md`: "privacy" appears 16
times, **all** in operational or incidental senses (headset accounts, console profile
logout, noise and sightlines, "technology and privacy policy" in a capacity list);
"consent" appears once (L356) in an unrelated VR safety context; "aggregate" appears once
(L441) meaning "aggregate judgments"; "EULA", "first sale", "Code of Ethics",
"confidential", "anonymous", "de-identified" and "IRB" appear zero times in the body.

The specific failing passages:

**L468, Equity, Accessibility, and Participation Gaps** — the passage McHugh was
commenting on:

> "The literature gives substantially more attention to offering access than to measuring
> who can use it. Studies rarely report disability, language, income, transportation,
> technology ownership, caregiving obligations, or previous gaming experience in enough
> detail to explain participation."

Eight patron attributes, four of them protected-class or near-protected-class, requested
with no account of how a public library could lawfully collect, retain or link them.

**L445, Evaluate, Adapt, and Decide What to Sustain:**

> "Completion, repeat attendance, observation, interviews, facilitator records,
> accessibility barriers, technical failures, who declines or leaves, and whether a
> program reaches beyond already confident players can explain why outcomes vary.
> Low-burden approaches may combine attendance and demographic information with a small
> number of outcome-aligned questions, structured observation, participant reflection,
> and follow-up where retention or sustained relationships matter."

"Completion", "repeat attendance", "who declines or leaves" and "follow-up" are all
individual-level longitudinal constructs. Each requires a persistent identifier linking a
named patron across visits. "Demographic information" linked to attendance is
personally identifiable information in a small branch regardless of intent.

**L494, Comparative, Longitudinal, and Implementation Research:**

> "Longitudinal research could examine whether participants return, form relationships,
> use other services, retain knowledge, take leadership roles, or continue creative and
> information practices beyond the intervention."

This is the single most data-hungry sentence in the review. "Use other services" means
joining a programme roster to a circulation record — the exact linkage most state
statutes exist to prevent.

**L502, National Survey and Needs-Assessment Agenda:**

> "Patron data are needed on awareness, use, unmet demand, barriers, format preferences,
> cultural relevance, and desired roles as players, creators, facilitators, or advisors."

### 1.3 Ready-to-insert prose

> **Constraints and preconditions: patron data.** Evaluation recommendations in this
> review are bounded by professional ethics and state law, not only by staff capacity.
> Article III of the ALA *Code of Ethics* (amended 2021) commits library workers to
> protect "each library user's right to privacy and confidentiality with respect to
> information sought or received and resources consulted, borrowed, acquired or
> transmitted," and Article VII of the *Library Bill of Rights* extends that right to all
> users regardless of age. *Privacy: An Interpretation of the Library Bill of Rights*
> (adopted 2002, amended 2025) states the operative rule for assessment directly: "Any
> data collected for analysis should be anonymous or aggregated, it should never be linked
> to personal information," all nonessential collection should be off by default, users
> should always be able to opt in and later opt out, and libraries should follow purpose
> limitation, storage limitation and data minimisation. Forty-eight states and the
> District of Columbia additionally protect the confidentiality of library records by
> statute, with attorney-general opinions supplying the protection in Kentucky and Hawaii
> (American Library Association, 2021). Several statutes are explicit about the boundary
> that matters here: Wisconsin bars disclosure of records "indicating the identity of any
> individual who borrows or uses the library's documents or other materials, resources, or
> services" except by court order, to staff acting in library administration, or to persons
> the individual has authorised (Wis. Stat. § 43.30(1m)); Michigan requires the written
> consent of the person liable for the record (Mich. Comp. Laws § 397.603(2)); and Arkansas
> states affirmatively that "[a]ggregate statistics shown from registration and circulation
> records with all personal identification removed may be released or used by a library or
> library system for research or planning purposes" (Ark. Code § 13-2-705(b)).
>
> These rules do not forbid evaluation. They determine its shape. Four classes of evidence
> are available to essentially every library without new authority: aggregate circulation
> and turnover counts by title, format, platform and collection, reported as totals rather
> than per borrower; programme attendance tallies, including repeat-session headcounts
> recorded as counts rather than rosters; anonymous exit instruments administered at the
> point of return or at the end of a session, with no identifier and no demographic item
> fine enough to re-identify a participant in a small community; and staff-side
> observation and facilitation records, which document the service rather than the patron
> — set-up time, technical failures, rule-teaching load, accessibility accommodations
> made, components lost, who was turned away and why. A fifth class is available with
> explicit, revocable, opt-in consent obtained separately from the service itself and with
> a stated retention period: named sub-studies with interviews, co-design panels, or
> consented follow-up, which the review's own corpus shows libraries already run under
> institutional review (Giles et al., 2019; Myers, 2025).
>
> Three commonly recommended designs are therefore not available as routine practice, and
> this review does not recommend them. Linking programme participation to an individual's
> circulation history to test whether game users "go on to use other library services"
> requires exactly the record linkage that state confidentiality statutes restrict and the
> ALA interpretation advises against. Cohort tracking of named patrons across months or
> years to measure retention, knowledge or leadership uptake requires a persistent patron
> identifier retained beyond operational need, which conflicts with storage limitation and
> data minimisation. Collecting disability, income, immigration status, housing status or
> caregiving data attached to attendance is both a re-identification hazard in small
> communities and, under the ALA interpretation, a practice libraries should not adopt as a
> condition of participation. Where such evidence is genuinely necessary — and for equity
> questions it sometimes is — it should be gathered through a consented, time-limited,
> separately governed study with review-board oversight and a published retention and
> destruction schedule, not folded into ordinary service statistics.

### 1.4 The specific suggestion

Replace the undifferentiated "patron data are needed" framing with a **three-tier data
model** that the review states once and then references, and name the instrument the field
is missing.

1. **Tier 1 — collect by default, no consent needed, no identifiers.** Aggregate
   circulation and turnover by title/format/platform; programme attendance counts;
   anonymous exit cards; staff facilitation logs; waitlist and hold-queue depth; items
   repaired or replaced. This is the minimum every GBLS service should report, and the
   review should say so as a positive recommendation rather than a concession.
2. **Tier 2 — collect with notice and opt-out, aggregate-only reporting.** Branch-level or
   site-level comparisons; coarse-grained voluntary demographics with a floor on cell size
   (suppress any cell below a stated n, which the review should set — 10 is the common
   public-health convention; **NEEDS VERIFICATION** that an LIS-specific threshold exists);
   repeat-attendance counts without rosters.
3. **Tier 3 — collect only under explicit opt-in consent with review-board oversight and a
   published retention schedule.** Named cohorts, interviews, longitudinal follow-up,
   linkage to any other library record, anything touching a protected characteristic.

Then make the concrete ask the student reviewer actually requested and which the corpus
cannot currently satisfy: **the field needs a published, privacy-compatible GBLS
evaluation instrument, and the review should say plainly that none exists.** The NGLP's own
toolkit deliverable is the natural home for it (IMLS National Leadership Grant
LG-256639-OLS-24, Wisconsin DPI and Washington State Library, ~$250,000 over three years;
games-in-libraries.org). The review should name that gap and point at the toolkit, which
also answers C150's request that the absence "be explicitly noted as such."

For the sibling report: Baker's (2024) needs-assessment proposal in this corpus already
commits to "voluntary participation, anonymity, secure data storage, and the use of
aggregated data in reporting." The review should cite that as the model it recommends,
because it demonstrates the design is achievable at national scale.

### 1.5 The evaluation-design consequence

This is the part of the rewrite that changes the review's argument rather than adding a
caveat. If Tier 3 data are the exception rather than the norm, then most of the designs
that would produce strong causal evidence about GBLS are permanently out of reach for
routine practice, and the review's future-research agenda in L449–L503 currently assumes
otherwise.

**What remains viable, and is genuinely strong:**

- **Aggregate interrupted time-series on circulation.** Monthly circulation and turnover
  before and after a collection change, with non-game collections as a comparison series.
  The corpus already contains a natural experiment of exactly this form: moving a
  circulating board game collection from behind a service desk to a browsable shelf raised
  checkouts from 129 (June 2016–January 2017) to 873 (February 2017–April 2018), with
  location as "the only difference between those two years" (Owens and Staub, in Crowe &
  Sclippa, 2020). That is a defensible effect estimate drawn entirely from Tier 1 data.
- **Programme-attendance trend analysis with seasonal controls.** Counts, not people.
  Detects decay, which is what sustainability questions actually need.
- **Cluster-level comparison between branches or campuses.** Assign the intervention to
  sites, not patrons. Branch is the unit of analysis, so no patron identifier exists to
  protect. This is the single most underused design in the GBLS literature and the review
  should recommend it by name.
- **Structured staff-reported observation protocols.** Rule-teaching time, newcomer
  integration, who leaves mid-session, accommodations requested. Observational, not
  personal; and it measures facilitation, which the review already identifies as the
  active ingredient.
- **Consented opt-in sub-studies.** Small, deep, review-board-governed. Appropriate for
  mechanism and meaning, not for prevalence.
- **Service-side cost and labour accounting.** Processing minutes per item, staff hours
  per session, replacement rates. No patron data at all. The corpus shows this is both
  feasible and decision-relevant: Robson, Phillips and Guerrero (2018) measured roughly
  26 hours to fully process one copy of *Betrayal at House on the Hill* against seven
  minutes for minimal processing, and found loss below 1% regardless of treatment.

**What the field therefore cannot have, and must stop implying it will get:**

- Individual-level causal estimates of library game participation on later library use,
  educational attainment, employment or wellbeing. No linkage, no estimate.
- Patron-level dose-response (does more play produce more of the outcome).
- Attrition analysis that distinguishes who stopped coming from who simply came less.
- Equity estimates stratified by disability, income or immigration status at the
  precision the review's L468 passage asks for, outside consented sub-studies.

**The ceiling, stated honestly.** GBLS evidence will plateau at
cluster-randomised-or-quasi-experimental, aggregate-outcome, mechanism-rich. In the
hierarchy the review implicitly invokes when it calls for "stronger comparison, longer
timeframes, or validated measures" (L445), the field can reach robust claims about
*service-level* effects — this collection circulates, this programme retains groups, this
branch saw a step change — and will remain unable to make individually attributed
learning or wellbeing claims of the kind education and health research produce. The review
should say that in the Gaps section rather than leaving readers to discover it. Two
consequences follow, and both are arguments for the field rather than against it. First,
GBLS should be held to the evidence standard its data regime permits, which is the Nov 16
meeting's position: libraries must "not slip into what schools do: holding games to an
obscenely high evidence standard never applied to any other medium or learning activity."
No library has ever been asked to demonstrate individually attributed reading gains from
its fiction collection. Second, the ceiling is a reason to invest in cluster and
time-series designs now, because those are the strongest designs the field will ever be
permitted, and almost none of the 342 works in this corpus use them.

A concrete rewrite target: the review should add one sentence to L494 reading that
longitudinal GBLS research must be designed at the site or cohort-aggregate level because
patron-level tracking is foreclosed, and should cut or qualify "use other services,"
which cannot be measured as written.

### 1.6 What the corpus supports

Thin to the point of being a finding in its own right. Of 342 distinct works, **one**
engages library privacy doctrine as it bears on game services: Buller (2017), on console
lending at the University of Denver, which describes verifying "that all user profiles were
logged out upon return, a process that slowed circulation but ensured system integrity and
patron privacy." Baker et al. (n.d., University of Oregon) report configuring consoles "to
retain as little patron data as possible," then conclude consoles "should simply be treated
like publicly accessible workstations" — an operational privacy decision, not an evaluation
one. Adeyemi (2025) is the nearest thing to an ethics treatment, listing "privacy and
surveillance" and "librarians' autonomy and privacy" among the ethical issues in gamified
library services, but it is a narrative review of gamification with no primary data and no
engagement with the ALA framework or state statutes. Berland and Garcia (2024) supply a
usable conceptual tool the review could borrow — the AnSpec anonymity spectrum, with
quadrants for Anonymous Grouped, Identifiable Grouped, Identifiable Individualized and
Anonymous Individualized — but it is about education data generally, not libraries.

**Zero works in the corpus cite the ALA Code of Ethics, the Library Bill of Rights privacy
interpretation, or any state library confidentiality statute in connection with evaluating
a game service.** That absence is the finding: the GBLS literature recommends measurement
without having worked out what libraries are permitted to measure. The review should state
it in the Gaps section, because it is the strongest available answer to C150's request.

---

## 2. LICENSING AND EULAs

### 2.1 The constraint, stated precisely

Consumer digital-game licences prohibit the institutional lending and shared-account use
that some libraries are improvising, and there is no library-market licensing channel to
substitute. Libraries sharing a consumer account are in breach of contract and, on some
platforms, exposed to account and device termination.

The LIS-faculty reviewer, on **Build Institutional Capacity and Sustainable Service
Models** (dossier C089):

> "lots of common misconceptions about how accounts or other digital copies can/can't be
> used legally. e.g., places that experiment with shared accounts for access, which seems
> legally fraught."

A public-library youth librarian raised the adjacent IP problem on **Games as Cultural
Media and Heritage** (C166):

> "This might be a good section to mention the issues with access, emulation and legality
> in games. Further than physical and staff resources, some games and other experiences
> lay effectively lost behind IP, copyright and distribution laws."

The state library consultant made the field-level demand on **Infrastructure, Metadata,
Licensing, and Preservation Gaps** (C174):

> "We NEED to develop a digital games-borrowing solution for public and academic libraries
> ASAP. There have been conversations involving GOG, EFGAMP, the VGHF, and others, but
> it's very slow-moving... communications and project work is decentralized."

The LIS-faculty reviewer also flagged the analog version in Room 2 — reusable legacy games
and photocopied high-use cards, "though I'm guessing not in fully copyright compliant
ways... e.g., is it best practice to make copies of the rules or high-use cards?"

### 2.2 Why the current text fails

The review names licensing as an obstacle five times and never tells a practitioner what
is or is not permitted.

**L434, Build Institutional Capacity** — the passage C089 sits on:

> "Digital games introduce accounts, authentication, licensing, downloadable content,
> patches, servers, platform generations, privacy, and disappearing storefronts."

A nine-item list of nouns. No statement that consumer EULAs prohibit institutional
lending; no distinction between owning a copy and licensing access; no guidance.

**L490, Infrastructure, Metadata, Licensing, and Preservation Gaps:**

> "Proprietary platforms can change authentication, remove content, end server support,
> prohibit lending, or make local preservation legally and technically difficult. ...
> Research is needed on licensing models, emulation, software maintenance, accessibility
> updates, privacy, server operations, and cooperative preservation."

"Prohibit lending" is the whole constraint, stated in two words inside a list, and then
converted into a call for future research. A librarian deciding this month whether to buy
a shared Steam account gets nothing.

**L310, Circulating and In-Library Game Collections** — the one place the review gets
close, attributed entirely to one 2015 case study:

> "PC/indie games may require lab access because digital rights management (DRM) and
> non-transferable licenses break ordinary lending, massively multiplayer online games
> (MMOs) patrons to establish accounts, and mobile games may not fit library access at
> all."

(The sentence is also grammatically broken — "massively multiplayer online games (MMOs)
patrons to establish accounts" is missing its verb. Flag for the copy pass.)

**L409, Select, Describe, and Provide Access:** lists "licenses" among the attributes that
"vary widely" and moves on.

**L510, Conclusion:** "Digital services can expand access while imposing accounts,
surveillance, licensing, and platform dependence." Correct and inert.

**The most serious failure is a citation one.** The corpus contains the single most
relevant empirical study on this exact question — Post, Reed and Lanham (2024),
*Considerations and challenges for collecting digital games in academic libraries*,
interviewing librarians at 13 US academic libraries specifically about what a digital game
licensing framework would need — and **the manuscript does not cite it.** The body's one
"Post" citation (L207) is a different paper, Post, Henry, Nunnally and Lanham (2023) on
indie game cataloguing. Verified: "Lanham" appears in the reference list only in the 2023
entry; Post, Reed and Lanham (2024) appears nowhere in body or references. The review is
calling for research that one of its own coded sources already did.

### 2.3 Ready-to-insert prose

> **Constraints and preconditions: licences and lending rights.** The legal position for
> physical and digital games differs sharply, and the difference determines what a library
> can offer. For a lawfully owned physical copy, the first-sale doctrine permits lending:
> 17 U.S.C. § 109(a) entitles the owner of a lawfully made copy to dispose of it, and the
> House Report accompanying the 1976 Act states that "[a] library that has acquired
> ownership of a copy is entitled to lend it under any conditions it chooses to impose."
> The Computer Software Rental Amendments Act of 1990 restricts commercial software
> rental, but § 109(b)(2)(A) exempts "the lending of a computer program for nonprofit
> purposes by a nonprofit library" provided the statutory copyright warning is affixed to
> the packaging, in the form prescribed at 37 C.F.R. § 201.24; and § 109(b)(1)(B)(ii)
> places outside the rental restriction entirely any computer program "embodied in or used
> in conjunction with a limited purpose computer that is designed for playing video
> games." Console and cartridge games on physical media, and boxed tabletop games, are
> therefore lendable as a matter of federal copyright law, and libraries lending disc- or
> cartridge-based software should affix the § 201.24 warning as a matter of routine
> processing.
>
> None of this extends to digitally distributed games, because the library never acquires
> ownership of a copy. Consumer platform agreements grant a personal, non-transferable,
> non-commercial licence and expressly forbid lending. Nintendo's *Nintendo Account User
> Agreement* (effective May 2025, § 2) grants "a non-exclusive, non-transferable,
> revocable license to use the Nintendo Account Services solely for your personal and
> non-commercial use," bars the licensee from "lease, rent... [or] distribute" any portion
> of the services, limits each person to one account, and reserves the right to "render
> the Nintendo Account Services and/or the applicable Nintendo device permanently unusable
> in whole or in part" for non-compliance. Individual titles distributed through GOG carry
> per-title end-user licences granting "a limited, non-exclusive, non-transferable,
> non-sublicensable, revocable license to use one copy of the Game... solely for your
> personal, non-commercial use." Post, Reed and Lanham (2024) establish the market
> consequence: no vendor or platform currently licenses digital games to libraries the way
> ebook and streaming-video vendors do, and the authors describe the industry's
> indifference to libraries as a market as the existential obstacle, with publishers
> doubted to be willing to sell to libraries at all and Steam's commercial programme
> priced and scoped for commercial venues.
>
> Two practical conclusions follow. First, **a library should not operate a shared consumer
> account as a lending mechanism.** It breaches the platform agreement on its face, it
> exposes the institution to account termination and, on at least one platform, to device
> bricking, it concentrates payment credentials and purchase authority in a shared
> credential, and it offers the library no recourse when access is withdrawn. Where
> libraries nonetheless need to provide digital titles, the defensible routes are physical
> media on platforms that still ship it, on-site play on library-owned hardware under a
> licence that permits public or institutional use, DRM-free titles whose own licence
> permits institutional installation, and direct agreements with independent developers,
> whom Post, Reed and Lanham found markedly more receptive than major publishers. Second,
> **the on-site gaming lab is a legal structure, not a fallback.** Carleton University
> Library's decision to provide PC games through a bookable gaming lab rather than
> circulation was a response to non-transferable licences, not a budget compromise (Cross,
> Mould & Smith, 2015; Ferguson, 2016 reports the same pattern across several US academic
> collections). Myers (2025) makes the same move in cataloguing policy, scoping a public
> library video game metadata schema to physical media only and citing "low transferable
> value, restrictive EULAs, and marketplace shutdowns" for digitally distributed titles.
>
> Preservation sits under a separate and narrower regime that libraries should not confuse
> with lending. The current DMCA anti-circumvention exemption at 37 C.F.R. § 201.40(b)(19)
> permits an eligible library, archives or museum to circumvent technological protection
> measures to preserve a playable video game whose authentication server has been shut
> down, or which never required a server and is no longer reasonably available
> commercially — but only without commercial advantage and only where "the video game is
> not distributed or made available outside of the physical premises of the eligible
> library, archives, or museum." In the 2024 triennial rulemaking the Software Preservation
> Network and Library Copyright Alliance petitioned to remove that premises limitation for
> video games; the limitation was retained. Non-game computer programs fare better: the
> parallel exemption at § 201.40(b)(20) permits limited off-premises access on a
> one-user-at-a-time basis, and explicitly excludes video games. Preserved games are
> therefore playable only inside the building, and remote access to a preserved game is not
> currently lawful under the exemption.
>
> The analog equivalents are also narrower than practice assumes. Reproducing high-use
> cards, rulebooks or legacy-game components to extend a circulating copy's life is
> reproduction, not lending, and is not covered by first sale; libraries should treat it as
> requiring a fair-use analysis or publisher permission rather than as routine
> preservation. "Open" tabletop licences deserve similar caution: Midget (2025) argues
> that open gaming licences in the TTRPG industry "promote a false image of accessibility,"
> with publishers using the language of openness while asserting control over rules and
> mechanics that are not protectable under copyright in the first place.

### 2.4 The specific suggestion

Recommend, in priority order, and name the platforms:

1. **Buy physical media wherever it exists.** It is the only acquisition route that confers
   ownership, triggers first sale, and therefore permits circulation without negotiation.
   For console games this is still most of the market. This is a *recommendation*, not a
   limitation, and the review should state it as one.
2. **Never share a consumer account.** State it flatly. Cite Nintendo § 2 as the worked
   example because the device-bricking clause makes the exposure concrete.
3. **Use a site/commercial licence where one exists, and say exactly what that means.**
   The **Steam PC Café Program** is the one named, documented institutional channel I could
   verify: Valve describes it as "the official way to operate Steam games, VR experiences,
   and software within your café, school, museum, showroom, or other public performance
   venue." Three things a librarian must know before pursuing it, all from Valve's own
   Steamworks documentation: it requires a legal entity to sign an NDA and the PC Café
   Agreement; it requires a **brand-new Steam account that has never purchased or activated
   any Steam product**, because the account becomes a commercial Master Account; and once
   converted, that account "will no longer be able to purchase any regular end user games
   and can only be used as a commercial account." So a library cannot convert its existing
   staff or programme account.
   - **NEEDS VERIFICATION:** whether a US public library qualifies under Valve's company-type
     and venue definitions (libraries are not named in the venue list, though "school" and
     "museum" are), and which publishers make commercial licences available for which
     titles. Catalogue coverage under the programme depends on per-title publisher opt-in;
     I could not verify the scope of that catalogue from Valve's public documentation. Do
     not assert a title count or a library eligibility determination without writing to
     Valve.
   - **NEEDS VERIFICATION:** whether Nintendo, Sony, Microsoft/Xbox, or Epic operate any
     institutional, educational or site-licence programme for game titles. I found no such
     programme for any of them. The honest statement is "no institutional licensing channel
     is publicly documented for the major console platforms," not "they prohibit it,"
     because absence of a published programme is what I verified.
   - **GOG:** licences are personal, non-commercial and non-transferable; the platform's
     DRM-free offline installers make local retention technically possible but do not
     confer lending rights. Baker's comment identifies GOG as a conversation partner for a
     future solution, not as a current channel.
4. **Go direct to independent developers and local creators.** Post, Reed and Lanham (2024)
   found indie developers and student creators "more receptive," and found that seven of
   thirteen libraries saw value in locally managed collections tied to institutional
   priorities such as games by local faculty, students or community developers. This is the
   one digital acquisition route that is currently open, and the review should recommend it.
5. **Affix the 37 C.F.R. § 201.24 copyright warning** to circulating software packaging. It
   is a two-line processing step, it is the statutory precondition for the § 109(b)(2)(A)
   nonprofit library lending exception, and it does not appear anywhere in the review's
   processing guidance. Add it to the processing recommendations alongside the single
   barcode and component bagging that Robson, Phillips and Guerrero (2018) recommend.
6. **Issue the convening recommendation Room 2 was asked to decide.** Room 2's decision (a)
   was "does the paper call for a convening function on digital games borrowing, and in what
   language." The answer should be yes, and the review can be specific about the ask without
   overclaiming: a library-side negotiating body does not exist, and the Nov 16 group was
   explicit that it has "individual connections at Steam, GOG, Xbox, but nothing
   coordinated." Post, Reed and Lanham independently confirm the gap, finding "the absence
   of any advocacy group for academic library gaming needs" and that ALA GameRT "skews
   toward public libraries and physical collections." Two converging sources — one
   peer-reviewed, one the community's own meeting — is enough to support a recommendation
   that the field establish a coordinated licensing negotiation function, and to set the
   terms the Nov 16 group already agreed: not more expensive than consumer price for
   single-machine use, no new middleman, no Hoopla-or-Kanopy-of-games, abandonware and
   non-competing back-catalogue titles first.

### 2.5 The evaluation-design consequence

Licensing constrains evidence as well as access, in a way the review does not note. If
digital games are playable only on-site under a commercial site licence or a preservation
exemption that forbids off-premises access, then **all digital-game GBLS evidence is
in-building evidence**, and the review cannot compare digital and analog collections on
circulation at all — one circulates and one cannot. Three consequences:

- Circulation-based outcome measures apply to physical collections only. Digital access must
  be measured as session counts, station occupancy or lab bookings, which are not
  commensurable with checkouts. The review currently treats "collections" as one category
  across L164–L187 and L302–L311 and should not.
- Comparative studies of digital versus analog game services are confounded by access mode.
  Any observed difference may be a licensing artefact.
- Post, Reed and Lanham found that **nine of thirteen libraries resisted licence language
  distinguishing "scholarly" from "recreational" use**, arguing such terms are unenforceable
  and that monitoring patron motivation conflicts with professional values, and that
  libraries resisted "policing or sharing patron data." This is the licensing constraint and
  the privacy constraint colliding: vendors' usage-reporting requirements are a
  patron-surveillance demand, and libraries have already said they will refuse. Any future
  digital lending platform the review calls for must be specified as *not* requiring
  patron-level usage reporting, or the field will have traded one constraint for another.
  The review should put that in the convening recommendation as a named requirement.

### 2.6 What the corpus supports

Better than for privacy, and under-exploited. Of 342 distinct works, **two** engage EULA or
institutional licence terms substantively:

- **Post, Reed & Lanham (2024)**, *Journal of Academic Librarianship* 50:102931 — 13
  academic libraries, semi-structured interviews on hypothetical digital game licences,
  covering access models, usage rights, simultaneity, cataloguing, ILL, backup rights,
  preservation responsibility, patches, usage statistics, accessibility, pricing and
  acquisition models. **This is the review's missing citation and should be added to
  Infrastructure, Metadata, Licensing, and Preservation Gaps, to Build Institutional
  Capacity, and to Circulating and In-Library Game Collections.**
- **Myers (2025)**, *Cataloging & Classification Quarterly* 63(2–3):106–186 — scopes a
  public-library video game metadata schema to physical media only, citing restrictive
  EULAs and marketplace shutdowns. Not currently cited.

Four more are adjacent and usable:

- **Cross, Mould & Smith (2015)** — DRM breaks lending; gaming lab as the response. Already
  cited at L310, but only descriptively.
- **Ferguson (2016)**, *Serials Review* 42(1) — "PC games often carry non-transferable
  licenses registered permanently to a single user, making lending impossible." Not cited
  anywhere in the manuscript.
- **Rekas & Voigts (2025)**, DiGRA — copyright and games preservation; the shift "from
  physical media toward digital licenses and 'service' business models" leaves libraries
  with no long-term rights to licensed material, and the DMCA triennial outcome confines
  institutional access largely to on-site engagement. Not cited.
- **Midget (2025)**, 48 *Seattle University Law Review* 1129 — open gaming licences assert
  control over unprotectable rules and mechanics. Not cited. Directly answers the Room 2
  legacy-game and rules-copying question.

**No work in the corpus reports an actual institutional licence a library has obtained for
digital games, and none analyses a specific platform's terms against library lending
practice.** The literature knows the problem and has not solved it — which is exactly why
the convening recommendation is the right output, and the review can say so with evidence
rather than enthusiasm.

---

## 3. SUSTAINABILITY AND THE GRANT CLIFF

### 3.1 The constraint, stated precisely

GBLS services fail in three documented, distinguishable ways: the champion leaves, the
grant ends without transition into base budget, or the collection stagnates until it is
no longer worth borrowing. These are different failures with different preventions, and
the review treats only the first, and only as a staff-training problem.

The LIS-faculty reviewer, on **Circulating and In-Library Game Collections** (dossier C063):

> "not sure if we touch on unsustainable funding models, but those sound common in games
> collections. started as one person's passion project, they fizzle if that person
> leaves, as games age, as the collection stagnates, etc."

Reply from the anonymous reviewer who signs as Laura Turpin (role unverified):

> "or when grant money runs out and games aren't incorporated into the library's regular
> collection development budget because they're seen as ancillary by administration."

A practising academic games librarian added the cross-unit dimension on **Build
Institutional Capacity** (C152):

> "bringing down silos and building a community of gaming across campus and out into the
> community is key to sustainability for some special collections... I don't have a
> scholarly source for this at this time though."

### 3.2 Why the current text fails

The review's sustainability section names the champion problem in its first sentence and
then spends three paragraphs on LIS curriculum and partnerships without ever mentioning
money.

**L430, Build Institutional Capacity and Sustainable Service Models** — opening:

> "GBLS remains vulnerable when expertise and continuity depend on one employee's hobby
> knowledge."

Correct. The remainder of the paragraph is about LIS education, educator surveys and
workshop confidence gains. The diagnosis is institutional; the prescription is curricular.

**L436** — the paragraph that should carry the budget recommendation:

> "Sustainable models clarify responsibilities, document procedures, compensate or
> recognize labor where appropriate, plan for turnover, and preserve enough institutional
> knowledge for a service to continue, adapt, or conclude responsibly."

Five verbs, no recurring budget line, no written collection development policy, no minimum
number of trained staff, no grant-exit plan. "Plan for turnover" is the whole succession
recommendation.

**L434:** "These are not reasons to reject GBLS; they are recurrent service costs that
should be considered when choosing scope and deciding whether a model can persist." —
"should be considered" is the strongest statement the review makes about funding.

**L512, Conclusion:** "building enough institutional knowledge that a service does not
depend on one enthusiast." Again the champion, again no mechanism.

Verified: "budget" appears four times in the body (L340 programme cost ranges, L398 and
L430 as a barrier in survey findings, L502 as a survey topic) and **never** as a
recommendation. "Collection development policy" appears zero times in the body. The review
recommends a sustainable service model without naming a single instrument that makes one.

**L306** also understates a usable finding. The review reports Robson, Phillips and
Guerrero's processing result but omits the number that makes it actionable: 26 hours versus
7 minutes, with loss below 1% either way.

### 3.3 Ready-to-insert prose

> **Constraints and preconditions: funding and continuity.** The literature documents three
> distinct failure modes for games-based services, and distinguishing them matters because
> each has a different remedy. The first is champion dependency. Swiatek and Gorsse (2016),
> surveying French academic libraries through roughly twenty interviews, found that gaming
> activities "often lack formal institutional status," that few libraries include gaming in
> their functional charts or allocate dedicated budgets, and that the work is "frequently
> driven by the personal conviction of individual librarians, making them vulnerable to
> staff turnover and inconsistent application." The second is the grant cliff. Scordato and
> Forsyth's (2014) account of Charlotte Mecklenburg Library traces a system-wide teen gaming
> service built on a $69,000 LSTA grant in 2006 through subsequent budget cuts, equipment
> centralisation and realignment to funder priorities. The third is collection stagnation
> and operational attrition. Morning's (2020) account of Oxford College Library describes a
> collection launched with $2,000 of one-time dean's funding and sustained thereafter on
> demand-driven acquisition with "no designated ongoing budget"; Ip (2024) reports a
> University of Alberta video game collection of 122 titles on an annual budget of roughly
> CAD 1,000 averaging 2.08 checkouts per game, with nineteen items — over 15% of the
> collection — never circulating at all, which he attributes substantially to placement and
> promotion rather than to demand. Crowe and Sclippa's (2020) contributors are candid about
> the resulting discontinuations: monthly board game nights ended "because of low attendance
> and high staff time," a console event drew a single student, a student-club partnership
> collapsed.
>
> These are not arguments against GBLS. They are an argument that a games service is
> sustained by the same institutional instruments as any other collection, and that
> enthusiasm is not one of them. Four preconditions recur across the successful cases.
> First, **the games collection should be named in a written collection development policy**
> covering scope, selection criteria, format boundaries, replacement and repair thresholds,
> weeding, donation acceptance and challenged-materials procedure. The cases that survived
> administrative scepticism and content challenges are the ones that had the policy in hand
> first: Cross, Mould and Smith (2015) report that "education and clear collection policies
> helped mitigate" staff resistance and that a formal challenge prompted review of the
> challenged-materials policy; Werner (2013) advises establishing collection development
> policies specifically to pre-empt parental challenges over game content. Second, **a
> recurring budget line, however small.** Ip's CAD 1,000 annual line sustained a collection
> that a one-time grant would not have, and the Public Library Association's 2023 Public
> Library Technology Survey records that 60.8% of responding libraries maintain dedicated
> budget lines for public access technology, which establishes that the instrument is
> ordinary rather than exceptional. Third, **more than one trained staff member.** A service
> whose facilitation, selection and troubleshooting knowledge sits with one person has a
> single point of failure, and the literature's recurring remedies — cross-training, shared
> scripts and documentation, teen or student co-facilitators, communities of practice — are
> all ways of raising that number above one. Fourth, **a written grant-exit plan at the time
> of application,** stating which recurring costs will transfer to the base budget at
> grant end, at what amount, and on whose authority. Grant-funded GBLS that has not secured
> that commitment in writing before the money arrives should be understood as a pilot with a
> known end date, and reported to its community as such.

### 3.4 The specific suggestion

Recommend a named, four-part **minimum sustainability package**, and recommend the review
distinguish grant-funded pilots from services:

1. **A written collection development policy that names games.** Specify the contents:
   formats in and out of scope; selection criteria and review sources; replacement versus
   repair thresholds; weeding criteria (including a platform-obsolescence trigger —
   see §5); donation policy (Morning declined donations because donated games "are often
   worn or incomplete"); and a challenged-materials procedure, because game content
   challenges are documented in the corpus and arrive without warning.
2. **A recurring materials line in the base budget, with a floor rather than an aspiration.**
   The corpus supports naming a real figure: CAD ~1,000/year sustained a 122-title academic
   video game collection (Ip, 2024); Forsythe (2019) recommends TTRPG programme budgets of
   roughly $200, $1,000 and above by tier; Vos (2012) and Kerstetter (2025) both put D&D
   entry cost at a $19.99 starter set, with core rulebooks at roughly $65–105. The review can
   therefore say that a credible entry-level recurring line is in the low hundreds of dollars
   annually, which is a far more useful sentence for an administrator than "consider
   recurrent service costs."
3. **Two trained staff minimum, named in writing.** Not "cross-train where possible." The
   review should state that a GBLS service with one trained facilitator is not a service,
   and that the second trained person is the cheapest sustainability investment available.
   Anderson's (2022) D&D framework in the corpus already assumes "at least one staff member
   or librarian can act as DM for the game for every 3-5 young adults," which is a staffing
   ratio the review can cite.
4. **A grant-exit clause written at application time.** State the recurring amount, the
   budget it transfers to, and the approving authority. If it cannot be obtained, call the
   work a pilot.

And one framing change: the review should **stop treating sustainability as a capacity-and-
training problem and recategorise it as a collection-management problem.** The reason
administrators treat games as ancillary — the anonymous reviewer's point — is that in most
libraries games genuinely are outside the collection development apparatus: Slobuski, Robson
and Bentley (2017) found that only 31% of 119 surveyed libraries create bibliographic records
for tabletop games and 51% do not catalogue them at all. A collection that is not catalogued
is not in the collection, and a collection that is not in the collection does not get a
budget line. Cataloguing is a sustainability intervention, and the review should say so —
it connects the Description and Discovery section (L188–L212) to the sustainability section
(L428–L437), which currently do not speak to each other.

### 3.5 The evaluation-design consequence

Sustainability is the one GBLS research question that is **fully answerable within the
privacy-permitted data tiers**, and the review should say so, because it reframes the
constraint as an opportunity.

Service survival, budget persistence, catalogue currency, circulation decay and
discontinuation are all institution-level facts. They require no patron data at all.
Viable designs:

- **Retrospective survival analysis of GBLS services.** Time from launch to
  discontinuation, with covariates the field can actually collect: funding source
  (one-time versus recurring), presence of a written policy, number of trained staff,
  catalogued versus uncatalogued, library type, size. This is the single highest-value
  study the field could run, it is ethically unencumbered, and nothing like it exists in
  this corpus.
- **Aggregate circulation decay curves** by acquisition cohort, which operationalise
  "collection stagnation" as a measurable quantity rather than an anecdote. Ip's 2.08
  mean checkouts and 15% never-circulated figure show the data exist in ordinary ILS
  reports.
- **Budget-line persistence tracking** in a repeated national survey — does the line
  survive the grant, and for how long. The NGLP survey is positioned to ask this.
- **Cost-per-circulation and processing-cost accounting**, following Robson, Phillips and
  Guerrero's (2018) method.

The ceiling here is low and worth naming: **publication bias is the binding constraint,
not data access.** The review already acknowledges that "[p]ublication also favors
successful or novel implementations, leaving failed pilots, discontinued services, and
ordinary maintenance underreported" (L119). For sustainability specifically this is fatal,
because the outcome of interest *is* failure. A field that publishes only survivors cannot
estimate survival. The remedy is not a better design but a different publication norm, and
the review should make the explicit call: **GBLS reporting should treat discontinuation as a
publishable finding,** and a national survey should ask directly about services that ended.
Crowe and Sclippa's volume is cited in this corpus precisely because it is candid about
failure; that candour is rare enough to be notable, which is itself the problem.

### 3.6 What the corpus supports

Better than privacy or licensing, and almost entirely uncited in the manuscript.

- **Swiatek & Gorsse (2016)**, *LIBER Quarterly* 26(2):83–101 — the corpus's only direct
  treatment of champion dependency and absent dedicated budgets. It is **in the reference
  list but never cited in the body** (verified: "Swiatek" and "Gorsse" appear in L516–L820
  only). This is the review's second missing citation, and it is the one that answers C063
  most exactly.
- **Crowe & Sclippa (2020)** — documented discontinuations with stated causes, plus the
  129→873 shelving natural experiment. Cited in the body only via Mattson's (2021) review
  of it at L121, as "a map of professional discourse." The underlying failure cases are
  not used.
- **Ip (2024)** — recurring annual line, mean checkouts, never-circulated proportion. Not
  cited.
- **Morning (2020)** / **Baron (2020)** (Oxford College Library; the corpus holds two
  records of the same chapter under different first-author attributions — worth resolving)
  — $2,000 one-time, "no ongoing budget," donations declined. Not cited.
- **Scordato & Forsyth (2014)** — the $69,000 LSTA grant and its aftermath; also the one
  corpus case showing a grant-funded programme that *did* transition, replicated countywide
  with a full-time project manager. Both halves are useful. Not cited.
- **Public Library Association (2023/2024)** — 60.8% with dedicated public-access-technology
  budget lines; 86% citing subscription costs as the top constraint on digital content; 61.9%
  grant-funded and 48.9% local-government-funded. Cited in the manuscript, but not in the
  sustainability section.
- **Vrbancic & Byerley (2018)** — staff-labour cost of a game orientation taken seriously
  enough to trigger a discontinuation discussion, resolved by redesign rather than
  cancellation. Not cited.
- **Nicholson** (history of games and toys in North American libraries) — libraries
  discontinued toy and game services "due to resource constraints," establishing that the
  failure mode is a century old. Cited at L60 for historical continuity, not for this.

Strict-match counts across 342 distinct works: **6** mention a dedicated or recurring budget
line; **4** mention a written collection development policy; **1** (Swiatek & Gorsse) names
champion-departure risk; **2** quantify staff time against cost. **No work in the corpus
reports a GBLS service that was discontinued and then analysed as a case**, and none follows
a grant-funded service across the grant boundary. The field has no survival data. That is
the finding, and it is a direct answer to the anonymous reviewer's comment.

---

## 4. ONBOARDING BURDEN

### 4.1 The constraint, stated precisely

The review's selection guidance presents a nine-factor evaluation that requires hands-on
play to perform, and hands-on play is unbudgeted staff labour. The effect is to make
starting look harder than it is, which suppresses exactly the adoption the review wants.

The LIS-faculty reviewer, on **Select, Describe, and Provide Access to Appropriate Games**
(dossier C068):

> "this is an intimidating barrier to getting started! those are a lot of factors to
> consider, and not always easy to look up. often requires hands-on experience to know if
> a game is a good fit."

### 4.2 Why the current text fails

**L409, Select, Describe, and Provide Access to Appropriate Games** — the exact sentence
the comment is anchored to:

> "Across school, public, and academic accounts, selection is shaped by audience, play
> time, player count, curricular or service fit, durability, replacement cost, technical
> support, age and content information, and whether a game works as an engaging experience
> before it is asked to perform an instructional function (Copeland et al., 2013)."

Nine criteria in one sentence, and the ninth — "whether a game works as an engaging
experience" — is only determinable by playing the game. The paragraph closes by asserting
that this list is "a stronger basis for planning than popularity alone," which is true and
which also tells a new selector that the shortcut they were considering is inadequate
without offering a replacement.

**L411** adds a second, longer list — "visual, physical, cognitive, communicative,
emotional, socioeconomic, and intersectional demands involving contrast, component size,
memory, hidden information, language, time pressure, elimination, cost, and hobby
familiarity" (Heron et al., 2018) — then says this should "guide preliminary appraisal and
accommodation rather than substitute for participation by disabled patrons in collection
and program design." Correct, and it adds a consultation requirement on top of a
seventeen-item checklist.

**L415** offers the closest thing to relief: "A small circulating collection needs reliable
core information about playability, audience, components, dependencies, and accessibility."
Five more criteria, no titles, no number, no time budget.

Across L407–L416 the review names **no specific published core list, no starting title
count, and no staff time allocation.** The Cross-Cutting Conditions section says to "begin
at a scale the institution can support" (L405) without saying what that scale is. There is
no minimum viable start anywhere in the review.

### 4.3 Ready-to-insert prose

> **Constraints and preconditions: selection labour and getting started.** The selection
> criteria above describe mature practice, not a precondition for beginning, and presenting
> them as a checklist understates how cheaply a defensible collection can start.
> Hands-on familiarity genuinely does inform selection — it is the reason practitioner
> knowledge recurs so strongly in this literature — but it is also unbudgeted staff labour,
> and a library that waits until staff have played enough games to apply nine criteria
> confidently will not start. Two findings in this literature reduce the burden
> substantially. First, the risk of starting is low. Slobuski, Robson and Bentley (2017),
> surveying 119 libraries, found that loss and damage to circulating tabletop collections
> were "generally less severe than expected," and concluded that libraries can pilot
> discoverable and borrowable collections while professional standards continue to mature.
> Robson, Phillips and Guerrero (2018) put numbers to it: across an eight-month circulation
> experiment on differently processed copies, piece loss stayed below 1% regardless of
> treatment, no copy became unusable, and full preservation processing consumed roughly 26
> hours per title against about seven minutes for minimal processing — so minimal processing
> is both cheaper and, on their evidence, sufficient. Second, selection knowledge is
> available without first-hand play. Published award lists curated by practitioners for
> library use, community rating and player-count data from BoardGameGeek and RPGGeek, and
> vendor and review sources already structure the first decisions, and the cases in this
> literature used them: Forsythe (2021) selected on BoardGameGeek ratings, language
> independence and play times under 45 minutes; Ip (2024) proposes industry award categories
> as an approval-plan analogue because "the game industry rarely approaches academic
> libraries with curated, education-oriented title lists."
>
> A library beginning a games collection should therefore start from a published,
> practitioner-curated core list rather than from a criteria checklist, budget a small,
> explicit block of staff play time, and use the circulation data from its own first year
> as the selection evidence for its second. Bruno (2018) reaches the same conclusion from
> practitioner experience, arguing that success "depends less on budget than on knowing one's
> own library and community, training staff, starting small, and assessing honestly."

### 4.4 The specific suggestion

Recommend an explicit **minimum viable start**, with a named list, a title count, a cost
range and a staff-time figure. All four are verifiable; none currently appears in the review.

**The named list: the ALA Games & Gaming Round Table Platinum Play Award ("the Platys").**
This is the right source because it is practitioner-nominated, library-use-specific, and
ALA-published. Verified from ALA's 4 November 2026 release and the GameRT award page: games
are "nominated by librarians and chosen by a selection committee from the Games and Gaming
Round Table, with a cohort of new titles annually," covering games released in the last 2–10
years, and each entry carries player count, play time, minimum age and a librarian's note on
how the game is used in a library setting. Three classes have been inducted (2024, 2025,
2026), comprising **17 board and card games, 7 TTRPGs and 2 video games** — 26 titles with
library-use annotations attached. A companion Platinum Play Classics list is published
separately, with the next inductees due at the GameRT March Mini-Con in March 2027.

**The recommendation, concretely:**

> Begin with **10–12 titles drawn from the current ALA GameRT Platinum Play lists**, chosen
> for play times under 45 minutes, player counts of 2–6, and a minimum age at or below the
> youngest intended audience — three filters a selector can apply from the published list
> without playing anything. Budget **8 hours of staff play time** (roughly one hour per
> title for a short game, which is enough to teach it) as a named line in the project plan,
> not as discretionary time, and have a second staff member present for at least half of it
> so the service has two trained facilitators from the start. Process minimally — one
> barcode on the box, components bagged, card sleeves only for high-use or vulnerable
> titles (Robson, Phillips & Guerrero, 2018) — and catalogue the titles from the outset,
> since a collection absent from the catalogue is also absent from the collection budget.
> Use first-year circulation to drive the second year's selection. Total entry cost at this
> scale is on the order of several hundred dollars in materials plus one staff day.

For TTRPG programmes the equivalent minimum viable start is already in the corpus and
should be cited: a **$19.99 starter set** (Vos, 2012; Kerstetter, 2025 confirms starter
sets at $19.99–$49.99 and notes free Basic Rules permitting zero-cost play), one staff
facilitator per 3–5 participants (Anderson, 2022), and a rules-light system rather than a
rules-heavy one for a new facilitator (Forsythe, 2019). Forsythe's budget tiers of roughly
$200 and $1,000 give the next two rungs.

Two cautions to include, both verified:

- The Platys list is current and annually refreshed, but it is **not comprehensive and not
  a substitute for local judgement** — it is 26 titles, selected by a committee, weighted
  toward board and card games. The review should present it as a credible starting point,
  not a canon. The review should also not imply ALA endorses the titles for every context;
  the award recognises "excellence in a library setting."
- **NEEDS VERIFICATION:** a GameRT "list of available games" has been described publicly as
  "somewhat dated, listing titles that were popular a few years ago." I could not determine
  which GameRT resource that refers to, or whether it is distinct from the Platys. Before
  the review names any GameRT resource other than the Platinum Play lists, check its
  revision date.

### 4.5 The evaluation-design consequence

Onboarding burden is measurable and nobody has measured it, and the omission distorts every
cost comparison the review makes.

- **Staff play time per title acquired** is a collectable, patron-free quantity. No study in
  this corpus reports it. Until someone does, the review cannot say whether its own selection
  guidance is affordable, and recommendations like "hands-on experience" remain unpriced.
- **Time-to-first-circulation** after acquisition is an ILS-derivable onboarding metric that
  captures cataloguing, processing and promotion lag together. Ip's finding that 15% of a
  collection never circulated, attributed partly to placement and promotion, is a
  time-to-first-circulation failure, and the construct deserves a name.
- **Facilitator-readiness as a cluster-level covariate.** Whether a site had one or two
  trained staff is a site attribute, so it can enter a branch-level comparison without any
  patron data. Given how consistently this literature identifies facilitation as the active
  ingredient (L417–L427), it is the obvious moderator to test, and it is testable within
  Tier 1.
- Comparative studies should report **staff hours per participant**, not just attendance.
  The review already asks future work to "document adaptation, fidelity, staff time, direct
  and indirect costs" (L496); it should say that staff time is the measure most often
  missing and the one most decision-relevant for a small library, and that it is also the
  measure least encumbered by privacy constraints — which makes its absence from the
  literature harder to excuse.

### 4.6 What the corpus supports

Reasonably well, and more practically than the review currently conveys.

Supporting a low-risk start: **Slobuski, Robson & Bentley (2017)** (loss less severe than
expected; pilot now) and **Robson, Phillips & Guerrero (2018)** (<1% loss, 26h vs 7min,
minimal processing sufficient) — both already cited at L306, but the review uses them for
processing practice rather than as permission to begin.

Supporting list-based and data-based selection without first-hand play: **Forsythe (2021)**
(BoardGameGeek ratings, language independence, <45-minute play times); **Ip (2024)**
(industry awards as an approval-plan analogue, with categories including Innovation in
Accessibility); **Gick (2008)** (Metacritic, Game Developers Choice, BAFTA, *School Library
Journal* as monitoring sources); **Schwarzwalder (2007)** (BoardGameGeek and local hobby-shop
demo games); **Bruno (2018)** (friendly local game store, donations, patron loans under clear
terms, free print-and-play titles, and "new games are not always necessary"); **Morning
(2020)** (researched other academic collections, consulted BoardGameGeek, polled students at
a game night before proposing).

Supporting costed TTRPG entry: **Vos (2012)**, **Kerstetter (2025)**, **Forsythe (2019)**,
**Anderson (2022)**, **Maxwell (2023)**.

On accessibility screening without full user testing, **Heron et al. (2018)** explicitly
position the Meeple Centred Design toolkit as "a preliminary screening tool... to identify
accessibility issues before costly user testing" — i.e. as a burden *reducer*. The review
cites it at L411 in a way that reads as an additional requirement. Reframing that citation
to match the authors' own stated purpose is a one-sentence fix with a real effect on how
intimidating the section feels.

**Gap:** no work in this corpus reports staff hours spent learning games, and none evaluates
whether list-based selection produces different circulation outcomes than play-based
selection. The review's insistence on hands-on familiarity is practitioner consensus, not
evidence, and should be labelled as such — which is also the most reassuring thing the
review could tell a new selector.

---

## 5. ARCHIVAL VERSUS CIRCULATING: THE INCOMPATIBLE SUCCESS CONDITIONS

### 5.1 The constraint, stated precisely

A circulating game collection succeeds when its items are used until they fail. A
preservation collection succeeds when its items do not change. These are opposite success
conditions on the same shelf, and no library can optimise both in one copy. The review
discusses collection and preservation in the same breath throughout without ever noting
that the two mandates conflict.

The LIS-faculty reviewer, on **Infrastructure, Metadata, Licensing, and Preservation Gaps**
(Room 2 doc, Theme 4):

> "may be worth noting that usable collections and preservation-focused ones are usually
> opposite. A high circ collection may aspire to the games to be played to their last ounce
> of usability (til one too many card rips)."

A practising academic games librarian, replying in the same thread:

> "There comes a time in every game collection where the library has decided if they will
> preserve games or not. When does your new game collection become a retro game collection?
> If you have a Wii console, it's retro. Do you play it until it breaks? Pull it back into a
> retro collection? There are lots of questions and few answers for libraries who aren't
> archives but have game collections that age quite rapidly."

A state library consultant supplied the field-level stakes: "Only ~13% of video games
(throughout all of history) are technically playable. There is an archiving / preservation /
access crisis on our hands." (Room 2; the underlying figure is attributed to
gamehistory.org/87percent — **the review should cite the Video Game History Foundation study
directly rather than the percentage second-hand**, which is also what dossier comment C055
asks: "should we cite that 87% missing number?")

Room 1 closed with this as a recorded open issue (Room 1, L155):

> "Archival games vs. games to be 'used' (grubby). Quality assurance for different formats
> of games is a crucial topic to define. Also how to decide when/what to repair vs.
> replace."

### 5.2 Why the current text fails

The review repeatedly places preservation and circulation in the same sentence as
compatible goals.

**L409, Select, Describe, and Provide Access:**

> "Libraries must select, acquire, describe, house, circulate, maintain, interpret, and
> sometimes preserve materials whose costs, components, platforms, licenses, learning
> curves, and social demands vary widely."

"Circulate... and sometimes preserve" reads as a list of compatible verbs. It is a list
containing a contradiction.

**L415:**

> "A small circulating collection needs reliable core information about playability,
> audience, components, dependencies, and accessibility. Larger research and heritage
> collections need version, relationship, provenance, creator, development, and preservation
> metadata."

This is the closest the review comes to the distinction, and it frames the difference as one
of *metadata depth* and *collection size* rather than of incompatible mandate. A small
library with a 2008 console faces the archival question regardless of its size.

**L186** repeats the framing: "Even modest collections benefit from consistent data on
player count... Research and heritage collections require deeper version, relationship,
provenance, creator, development, and preservation metadata."

**L434** lists "repair, sanitation, replacement" as operational costs with no decision rule
for choosing among them — the exact gap Room 1 recorded.

**L490** treats preservation as an infrastructure gap for future research rather than a
collection-policy decision a library must make now.

The review has no section, paragraph or sentence that tells a librarian how to decide
whether a given title is a circulating item or a preserved one, when that status should
change, or what to do with a console generation that has become historical while still
circulating. Room 1 flagged it as deferred; it remains deferred in the manuscript.

### 5.3 Ready-to-insert prose

> **Constraints and preconditions: use versus preservation.** Circulating and preservation
> collections pursue incompatible success conditions, and a library holding games will
> eventually have to choose per item. A circulating collection is working when its items are
> borrowed until they wear out: wear is evidence of value, and the appropriate response to a
> worn copy is repair or replacement. A preservation collection is working when its items
> remain in a stable, documented, playable state: wear is loss, and the appropriate response
> is restricted handling. The same copy cannot satisfy both standards, and the literature
> reflects the split rather than resolving it. Robson, Phillips and Guerrero (2018) resolved
> it decisively in favour of use, finding that full preservation processing cost roughly 26
> hours per title against seven minutes for minimal processing while piece loss stayed below
> 1% either way, and recommending minimal processing with targeted sleeving for high-use
> titles. The University of Michigan's Computer and Video Game Archive resolved it the other
> way and then softened it, holding some 8,000 titles across seventy systems under an "open
> play" model with twenty on-site stations, "acknowledging that wear and tear are inevitable
> but manageable through repair techniques and replacement caches" (Wood & Carter, 2018).
> Post, Reed and Lanham (2024) report that participating academic libraries valued
> preservation in principle but that eight of thirteen argued museums and
> preservation-focused research libraries should lead it, given continual updates, emulation
> requirements and copyright constraints.
>
> Three practical implications follow. First, **a library that is not an archive should
> declare that it is not**, in its collection development policy, and should classify game
> holdings explicitly as circulating, in-library-use, or preserved, with a stated rule for
> moving an item between classes. Second, **digital and hardware-dependent items age on a
> platform clock rather than a condition clock**, so the trigger for reclassification is
> usually the end of commercial availability of replacement hardware or of publisher server
> support, not visible wear. A library whose policy reclassifies on condition alone will
> discover its console generation is unreplaceable only after the last unit fails. Third,
> **preservation of digital games is legally bounded in ways circulation is not.** The
> anti-circumvention exemption at 37 C.F.R. § 201.40(b)(19) permits an eligible library to
> circumvent protection measures to keep a server-dependent or commercially unavailable
> game playable, but only on the institution's physical premises; the parallel exemption for
> non-game computer programs at § 201.40(b)(20) allows limited off-premises access and
> expressly excludes video games. A preserved game is consequently an on-site-only service,
> and a library choosing preservation is choosing in-library use rather than circulation as
> a matter of law as well as of stewardship.

### 5.4 The specific suggestion

Answer Room 1's deferred question with a **three-class model and two named triggers**, so
the review ships a decision rule rather than a tension.

**Three classes, declared per item in the collection development policy:**

| Class | Success condition | Processing | Response to wear | Access |
|---|---|---|---|---|
| **Circulating** | played until it fails | minimal: one barcode, components bagged, sleeves for high-use titles | repair, then replace; discard when replacement is unavailable and the item is unplayable | borrowable |
| **In-library use** | played under supervision, components verified at return | moderate; component checklist | repair; replace when economic | on-site only |
| **Preserved** | remains playable and documented | full; provenance and version metadata; replacement cache | restrict handling; do not repair in ways that alter the artefact | on-site only, by request, and for digital titles on-premises as a matter of law |

**Two reclassification triggers, stated as policy defaults:**

1. **Replacement-unavailability trigger.** When a replacement copy or replacement hardware
   can no longer be obtained at a reasonable price, the item stops being a circulating item.
   The library then either moves the last good copy to in-library use or preservation, or
   accepts that the title will leave the collection when the copy fails, and records which.
   This is the question Robson asked — "Do you play it until it breaks? Pull it back into a
   retro collection?" — and either answer is defensible, but it should be a written default
   rather than an improvisation at the point of failure.
2. **Server-dependency trigger.** When publisher authentication or online services for a
   digital title end, the title is no longer reliably playable as a circulating item, and
   preservation becomes the only remaining access route — bounded by the on-premises
   limitation above.

**Recommend a federated division of labour rather than universal preservation.** Post, Reed
and Lanham's finding that most participating libraries thought preservation belonged to
museums and preservation-focused research libraries is the realistic answer for the great
majority of the review's audience, and the review should say so: most libraries should run
circulating and in-library collections well, declare that they are not preserving, and
contribute to preservation by routing significant local or regional material — games by
local developers, student work, community-made games — to institutions that are preserving.
That is a positive role for a small library in the preservation crisis, and it is
achievable.

**Also recommend retiring "retro" as a collection category until it is defined.** Room 1
left "Retro collections: ______" as an open glossary slot. Robson's observation that a Wii
is already retro shows the term is doing age, availability and stewardship work at once. The
review should either define it by the replacement-unavailability trigger above — a retro
collection is one whose items cannot be replaced — or avoid the word.

**NEEDS VERIFICATION** before the review states the preservation-crisis figure: the ~13%
playable / 87% unavailable claim should be cited to the Video Game History Foundation's own
study and its stated scope and method, not to the percentage as circulated. Dossier C055
raises the same concern. I did not verify the figure or its methodology.

### 5.5 The evaluation-design consequence

The archival/circulating split is not only a policy problem; it determines what counts as
success, and therefore what the field should measure. Getting this wrong is the clearest
case in the review of measuring the available thing rather than the meaningful one — the
error the Nov 16 group warned against ("only measure what matters; don't elevate what you
can measure into what matters").

- **Circulating collections should be evaluated on turnover and wear.** High turnover and
  items reaching end-of-life are *positive* indicators. A circulating game collection
  reporting pristine condition after three years is reporting failure. The review's
  evaluation section contains nothing that would let a librarian draw that conclusion, and
  it should: Ip's 2.08 mean checkouts and 15% never-circulated figures are the warning
  sign, not the 1% loss rate.
- **Preservation collections cannot be evaluated on use at all**, and attempting it
  misreads the mandate. Their measures are coverage against a target scope, playability
  audits, and documentation completeness. None of these appear in the review's assessment
  discussion.
- **Mixed collections need disaggregated reporting**, or circulating-collection turnover
  will mask preservation stagnation and vice versa. Any national survey — including the
  NGLP instrument — should ask libraries to report game holdings by access class, not as a
  single count, or the resulting national picture will average two incompatible mandates
  into one meaningless number. This is a concrete, actionable request the review can put to
  the survey while the survey is still in the field.
- **Digital preservation outcomes are site-bound by law**, so no study can measure remote
  access to preserved games, because remote access is not permitted. Research questions
  about preserved-game access must be about on-site use.
- The one measure that spans both mandates and that the field should standardise is
  **cost per playable year**: acquisition plus processing plus repair plus replacement,
  divided by the years the item remained playable. It requires no patron data, it makes
  circulating and preserved items comparable on the only dimension they share, and
  Robson, Phillips and Guerrero (2018) already demonstrate every input is collectable.

### 5.6 What the corpus supports

This is the best-covered of the five constraints, and the review under-uses it. Thirteen of
342 works touch the use-versus-preservation relationship, and four address it squarely:

- **Robson, Phillips & Guerrero (2018)** — the empirical resolution in favour of use, with
  costs. Cited at L306; the 26-hour figure and the explicit use-over-preservation conclusion
  are not carried into the Select/Describe or sustainability sections where they belong.
- **Wood & Carter (2018)** — the University of Michigan CVGA's open-play archive: 8,000
  titles, 70 systems, 20 on-site stations, nearly 5,000 visitors and over 16,000 item uses
  in 2017, wear accepted and managed through repair and replacement caches. This is the
  corpus's one worked example of a collection deliberately holding both mandates at once,
  and it is the obvious case study for this section. Cited at L260 for "games as cultural
  artifacts," not for this.
- **Post, Reed & Lanham (2024)** — the federated division of labour; backup-copy rights
  sought by nine of thirteen libraries as platform-loss insurance. Not cited.
- **Rekas & Voigts (2025)** — why digital preservation resists the single-static-object
  assumption that both copyright law and heritage practice are built on: games "require
  copies, updates, patches, and DLC to remain usable and rarely exist in a definitive
  form." Not cited. This is the theoretical grounding the section needs.

Also usable: **Slobuski, Robson & Bentley (2017)** (65% of surveyed libraries restrict
tabletop games to in-house use, 34% circulate — the three-class split is already how the
field behaves, undocumented); **Ferguson (2016)** (UIUC's one-week circulation for new games
alongside a by-request vintage gaming archive — an existing two-class policy the review can
cite as a model); **Hobart (2024)** and **Cross, Mould & Smith (2015)** (special-collections
description and hardware obsolescence planning respectively); **Nicholson** (historical
precedent for discontinuation under resource pressure).

**Gap:** no work in the corpus provides a written reclassification rule, a repair-versus-
replace decision threshold, or a definition of "retro" for collection purposes. Room 1's
deferred question is deferred in the literature too, which means the review can make a
genuine contribution by answering it rather than merely noting the tension — and that
contribution costs nothing but a decision.

---

## 6. Summary of concrete edits requested

| # | Where | Edit |
|---|---|---|
| 1 | New subsection under **Review and Synthesis Approach** or **Cross-Cutting Conditions** | Insert the three-tier patron-data model (§1.4) once; reference it from each evaluation passage. |
| 2 | **L468**, Equity gaps | Add the privacy constraint paragraph (§1.3); qualify the eight-attribute request as requiring consented sub-studies. |
| 3 | **L494**, Comparative/Longitudinal | State that longitudinal GBLS research must be site- or cohort-aggregate; cut or qualify "use other services." |
| 4 | **L445**, Evaluate/Adapt | Replace "attendance and demographic information" with the Tier 1 list; note that completion and repeat attendance are counts, not rosters. |
| 5 | **L434 / L490**, Capacity and Infrastructure gaps | Add the licensing constraint paragraph (§2.3); replace "prohibit lending" buried in a list with the first-sale-versus-licence distinction. |
| 6 | **References + three body sections** | **Add Post, Reed & Lanham (2024).** It is in the corpus, it is the field's only empirical licensing study, and it is uncited. |
| 7 | **References + sustainability section** | **Cite Swiatek & Gorsse (2016) in the body.** Currently reference-list only; it is the corpus's only champion-dependency source. |
| 8 | **L436**, Build Institutional Capacity | Add the four-part minimum sustainability package (§3.4): named collection policy, recurring line, two trained staff, grant-exit clause. |
| 9 | **L409–L415**, Select/Describe | Add the minimum viable start (§4.4): 10–12 Platinum Play titles, 8 budgeted staff hours, minimal processing, catalogue from day one. |
| 10 | **L411** | Reframe the Heron et al. citation to match the authors' stated purpose as a pre-user-testing screening tool, i.e. a burden reducer. |
| 11 | **New subsection**, Collections or Cross-Cutting | Insert the three-class access model and two reclassification triggers (§5.4); answer Room 1's deferred question. |
| 12 | **Gaps section** | State explicitly that no published privacy-compatible GBLS evaluation instrument exists (answers C150), that no survival/discontinuation data exist, and that no corpus work cites library privacy doctrine in connection with evaluation. |
| 13 | **Gaps / Conclusion** | State the evidence ceiling honestly (§1.5) and the publication-norm change it implies: discontinuation is a publishable finding. |
| 14 | Copy pass | **L310** is grammatically broken: "massively multiplayer online games (MMOs) patrons to establish accounts" is missing its verb. |
| 15 | Fact-check queue | Verify before publication: Valve PC Café eligibility for US public libraries and its title catalogue; the VGHF 87%/13% figure and its scope; whether any console platform operates an institutional licence programme; a cell-size suppression threshold convention for LIS; the currency of any GameRT game list other than the Platys; and the duplicate Oxford College Library record (Morning 2020 / Baron 2020). |

---

## 7. Verification ledger

**Verified against primary sources (quoted above):**

- ALA *Code of Ethics*, Article III, amended 29 June 2021 — ala.org/tools/ethics
- ALA *Privacy: An Interpretation of the Library Bill of Rights*, adopted 2002, amended 1 July 2014, 24 June 2019, 29 June 2025 — aggregate/anonymous rule, opt-in default, data minimisation
- ALA, *State Privacy Laws Regarding Library Records*, updated November 2021 — 48 states + DC by statute; Kentucky and Hawaii by AG opinion
- Wis. Stat. § 43.30(1m) — full text read
- Mich. Comp. Laws § 397.603(2) — full text read
- Ark. Code § 13-2-705(b) — aggregate-statistics carve-out, full text read
- 17 U.S.C. § 109(a), (b)(1)(A), (b)(1)(B)(ii), (b)(2)(A), (d); House Report No. 94-1476 note on library lending — full text read
- 37 C.F.R. § 201.24 — software lending warning, full text read
- 37 C.F.R. § 201.40(b)(19), (b)(20) — current eCFR text; premises limitation retained for video games, off-premises single-user allowance for non-game software only
- 2024 ninth triennial rulemaking (89 FR, 28 Oct 2024) and the SPN/LCA Class 6(b) reply comment — confirms the premises-limitation removal was petitioned and not adopted
- Nintendo Account User Agreement, effective 05/2025, § 2 — full text read
- GOG per-title end-user licences hosted at items.gog.com — "personal, non-commercial use," non-transferable
- Steam PC Café Program, Steamworks documentation (`/doc/sitelicense`, `/doc/sitelicense/licensees/signup`) — venue scope, NDA + PC Café Agreement, clean-account requirement, commercial-only purchasing after conversion
- ALA GameRT Platinum Play Award — ALA press release 4 Nov 2026 and games.ala.org/the-platys; three induction classes enumerated and counted (17 board/card, 7 TTRPG, 2 video)
- NGLP — games-in-libraries.org: IMLS National Leadership Grant LG-256639-OLS-24, ~$250,000, three years, Wisconsin DPI + Washington State Library

**Verified against project files:** all manuscript line numbers and quotations; all reviewer
quotations and dossier comment IDs; all reviewer roles and verification evidence from
`contributor_table.csv`; all corpus counts, citation presence/absence checks, and the
Post-2023-versus-Post-2024 citation error.

**Explicitly not verified (marked NEEDS VERIFICATION in place):** Valve PC Café eligibility
for US public libraries and its per-title catalogue; existence of institutional licence
programmes at Nintendo, Sony, Microsoft or Epic (no public programme found, which is not the
same as prohibition); the VGHF 87%/13% figure and method; GOG user-agreement clause
numbering; any LIS-specific cell-size suppression threshold; the currency of GameRT game
lists other than the Platys.
