---
comments: true
---

# Needs resolution

Generated 2026-12-11 from `human-in-the-loop-study/data/integration/claim_placements.csv`.
Regenerated on every pipeline run, so it does not go stale.

These claims were extracted from newly summarised articles and then
**deliberately not applied** to the review. Each needs a decision that
only an author can make.

| class | claims | why the pipeline stopped |
| --- | --- | --- |
| contradicts | **3** | applying it would change what the review asserts |
| supersedes | **0** | newer evidence would displace an existing example |
| no fit | **54** | belongs nowhere in the current outline |
| new subtopic | 164 | fits a section but needs a new paragraph |

---

## 1. Contradicting evidence

The highest-priority items. Each one is new evidence that weakens or
opposes something the review currently states. Leaving them unresolved
means the review asserts something its own corpus disputes.

The pipeline escalates rather than applies these because the reliability
study established that models detect defects reliably but disagree with
experts about *severity* — and whether new evidence overturns a synthesis
claim is a severity judgement.

### 1. P0048 — Defining Key Terms

**Source:** York, J., deHaan, J., Childs, M. & Collins, M. (2022). How is gamification like being trapped in the Matrix? And what is the 'real-world' of game-based learning? *Digital Culture & Education*, 14(3),   
**Type:** unclassified · **Evidence:** argued · **Classifier confidence:** medium  
**Role:** `contradicts`

**The new claim:** Gameful design and gameful pedagogy, despite their self-determination-theory framing, function as structural gamification in softer clothing and can obscure rather than address control structures in educational settings.

**What the review currently says:** Designing an experience using the psychology and user experience of games — a richer approach than gamification, because it addresses intrinsic motivation (autonomy, competence, relatedness) rather than adding external markers.

**Why this is a contradiction:** The paragraph asserts gameful design is categorically richer than gamification, while York et al. argue (conceptually, not empirically) that the distinction collapses in practice; as an argued position it cannot settle the matter but it directly opposes the sentence and should be recorded as a disse

**Decision needed:** weaken the existing sentence, add the
qualification, reject the new claim as weaker evidence, or record
the disagreement explicitly in the text.

### 2. P0019 — Introduction: Why Games-Based Library Services Matter

**Source:** Barz, N., Benick, M., Dörrenbächer-Ulrich, L., & Perels, F. (2023). The Effect of Digital Game-Based Learning Interventions on Cognitive, Metacognitive, and Affective-Motivational Learning Outcomes in  
**Type:** unclassified · **Evidence:** measured · **Classifier confidence:** medium  
**Role:** `contradicts`

**The new claim:** In the same meta-analysis, none of the tested moderators—session count, playing mode, competition, dimensionality, visual realism, narrative, avatars, digital agents, age, gender, year, or country—significantly altered effect sizes, so specific game design features did not consistently enhance learning over others.

**What the review currently says:** Controlled syntheses generally report modest learning advantages, but effects depend on comparison conditions, scaffolding, repeated participation, collaboration, supplemental instruction, and the alignment of mechanics with learning goals; motivation does not improve reliably merely because an acti

**Why this is a contradiction:** Measured moderator analyses found no effect of session count (repeated participation), playing mode (collaboration), or competition, which weakens the paragraph's specific list of conditions, though the null results may reflect limited power (35 studies) and the paragraph's broader conditional stanc

**Decision needed:** weaken the existing sentence, add the
qualification, reject the new claim as weaker evidence, or record
the disagreement explicitly in the text.

### 3. P0138 — Service Purposes and Library Functions

**Source:** Vrbancic, Emilie K., and Suzanne L. Byerley. (2018). High-touch, low-tech: Investigating the value of an in-person library orientation game. *College & Undergraduate Libraries*, 25(1), 39–51. https://  
**Type:** unclassified · **Evidence:** measured · **Classifier confidence:** medium  
**Role:** `contradicts`

**The new claim:** Some orientation games are deliberately designed to be staff-intensive ('high-touch, low-tech') to reduce library anxiety through personal contact, and staff surveys show this trades student benefit against staff time, burnout, and lost productivity.

**What the review currently says:** Physical mysteries, card games, augmented-reality tours, and mobile location games have taught navigation, call numbers, service points, catalog use, and basic searching with relatively low staff burden.

**Why this is a contradiction:** A staff survey (13 of 20 respondents) documenting mixed feelings about time cost and burnout, alongside a design rationale grounded in Van Scoyoc's librarian-contact finding, weakens the generalization that orientation games carry low staff burden; it should be qualified to note that high-touch mode

**Decision needed:** weaken the existing sentence, add the
qualification, reject the new claim as weaker evidence, or record
the disagreement explicitly in the text.

---

## 2. Claims that fit nowhere in the current outline

54 claims from 42 articles.

**Read this as a finding, not a backlog.** The outline was built around
the articles already in the prose, so a cluster here is evidence that a
section is missing. Grouped by the section the classifier said would be
needed:

| claims | section that would be needed |
| --- | --- |
| **15** | Gaps in the Literature and Future Research Agenda |
| **10** | Cross-Cutting Conditions for Effective Games-Based Library Services |
| **7** | Service Purposes and Library Functions |
| **6** | Programming Formats and Service Models |
| **5** | (no section proposed) |
| **5** | Conceptual Terrain: Games, Play, and Library Service |
| **3** | Introduction: Why Games-Based Library Services Matter |
| **2** | Instruction, Orientation, and Information Literacy |
| **1** | Scope, Definition, and Review Approach |

### The claims themselves

#### Gaps in the Literature and Future Research Agenda — 15 claim(s)

- **Trace data from students' in-game planning behaviour can train plan-recognition models (LSTM, F≈0.45 for goal recognition) that could drive adaptive scaffolding, though performance is modest and limited by label imbalance and reliance on students' own plans as ground truth.**  
  `7DGIQRM9` · unclassified · measured · Goslen, A., Taub, M., Carpenter, D., Azevedo, R., Rowe, J., & Lester, J. (2025). Leveraging student planning in game-based learning environments for s  
  *Classifier:* This is a learning-analytics/machine-learning contribution with no bearing on any library service function, programming format, or research gap identified in the outline; it would require a section on learning analytics or adaptive educational games that the review does not and arguably should not c

- **Under the idea-expression, merger, and scènes-à-faire doctrines, TTRPG rules and mechanics are unprotectable by copyright, so 'open gaming licenses' such as the OGL may purport to license material already free to use, raising questions of consideration, assent, and copyright misuse.**  
  `8B9VDF6R` · unclassified · argued · Rosie Midget, "Intellectual Property or Modern Folklore? The Problem with Open Gaming Licenses in Tabletop Gaming," 48 Seattle University Law Review 1  
  *Classifier:* The review's licensing gap concerns library access and preservation licensing, not the publisher-to-creator IP regime governing homebrew and derivative TTRPG content; a legal-argument source on this would need a section on intellectual property conditions for participatory game creation (relevant to

- **Information-literacy instruction evaluations in community-college settings often rely on anonymous successive-cohort self-report surveys without control groups or pre-tests, limiting any inference about the instructional model's causal effect.**  
  `D3PQ5KEQ` · unclassified · descriptive · Henry, J., Glauner, D., & LeFoe, G. (2015). A Double Shot of Information Literacy Instruction at a Community College. *Community & Junior College Libr  
  *Classifier:* The design critique is sound but the article is not a games-based service, so placing it in the GBLS evidence-quality gap section would misrepresent the source base; it would only fit a section on non-game active-learning comparators or general IL assessment methodology, which the outline lacks.

- **Empirical higher-education game-based learning research is dominated by short (under eight weeks) experimental studies of affective and cognitive outcomes, leaving behavior change, collaboration, cognitive load, higher-order thinking, and long-term growth under-studied.**  
  `D6N5Q9E4` · unclassified · descriptive · Zheng, X.-L., Tu, Y.-F., Hwang, G.-J., Yu, J., & Huang, Y.-B. (2024). Interweaving of self‑regulated learning and game‑based learning in higher educat  
  *Classifier:* The claim concerns general game-based learning research, not library services, and the review's own exclusion criteria (P0087) rule out non-library-specific GBL research; a comparative subsection situating library gaps against the wider GBL evidence base would be needed to house it.

- **Digitization and preservation technologies applied to culturally situated knowledge risk watering down content and freezing knowledge that remains fluid across generations, so format and technology choices must be made in collaboration with community members rather than imposed by the institution.**  
  `JGGDN6F9` · unclassified · argued · Oyelude, A. A. (2023). Indigenous knowledge preservation as a sign of respect for culture: concerns of libraries, archives and museums. *Insights*, 36  
  *Classifier:* The existing preservation-gaps section concerns game software, metadata, and licensing, and this argued (non-empirical, non-game) claim about community-controlled preservation of living cultural knowledge would need a new subsection on Indigenous and culturally situated play heritage before it could

- **Heritage institutions typically lack the funding for repeated community visits and permission-seeking and the staff training needed to handle indigenous knowledge respectfully, making compensated employment of community members a precondition for ethical practice.**  
  `JGGDN6F9` · unclassified · argued · Oyelude, A. A. (2023). Indigenous knowledge preservation as a sign of respect for culture: concerns of libraries, archives and museums. *Insights*, 36  
  *Classifier:* This is an argued institutional-capacity claim about LAMs generally, not about games-based services; the Professional Practice and Rural/Tribal gaps paragraphs are game-specific and the article offers no game evidence, so forcing it there would misrepresent its scope—a section on cultural-ethics cap

- **Game-based learning effects are moderated by gender, with boys gaining on measured computational-thinking competency and girls gaining on self-efficacy, implying that inclusive facilitation may require extra practice time for girls to convert confidence into skill.**  
  `KDKQJPCS` · unclassified · measured · Pan, Y., Adams, E. L., Ketterlin-Geller, L. R., Larson, E. C., & Clark, C. (2024). Enhancing middle school students’ computational thinking competency  
  *Classifier:* No candidate paragraph addresses gender-differentiated outcomes of game-based learning; this small, uncontrolled, non-library study would belong in 'Equity, Accessibility, and Participation Gaps' or 'Facilitate Inclusive and Meaningful Participation' only as suggestive evidence pointing to a researc

- **An insider/outsider dynamic in library classification systems creates inequitable barriers to information access for users not trained in library conventions.**  
  `LZXZ98KR` · unclassified · argued · Langan, K. A. (2021). The Library Language Game: Information Literacy through the Lens of Wittgenstein's Language Games. Communications in Information  
  *Classifier:* The article's 'language game' is a Wittgensteinian metaphor, not a game-based service, and its equity argument concerns classification systems generally rather than games, so it belongs in a critical cataloging/equity-of-description section that the outline lacks.

- **Shifting an experiential game-based activity to remote delivery during the pandemic was associated with less consistent and lower survey responses, suggesting hands-on game-based learning is difficult to replicate in virtual environments.**  
  `MR2KV4NF` · unclassified · measured · Farkas, B., Shang, Y., & Alhourani, F. (2022). Teaching Tip: Teaching Business Process Concepts in an Introductory Information Systems Class: A Multi-  
  *Classifier:* The between-class difference is confounded by self-selection, delivery, and demographics as the authors acknowledge, and the context is a classroom not a library, so it cannot corroborate or extend any library-specific claim; a section on virtual/hybrid delivery of game-based programs would be neede

- **Library and information science professionals' expertise in organizing, filtering, and retrieving information is transferable to game development studios, where poor knowledge management (fragmented systems, indiscriminate access, disorganized shared drives) contributes to wasted work and stalled creativity.**  
  `NKFASIAW` · unclassified · argued · Ludgate, S. (2012). The Solution to Stagnant Games? Librarians! Game Developer (formerly Gamasutra).  
  *Classifier:* The piece is an advocacy blog resting on the author's anecdotes and one quoted post-mortem, and it concerns librarians working inside the games industry rather than games-based services delivered by libraries; the review has no section on LIS skills transfer to or professional roles within the games

- **Ludic knowledge should not be treated as merely experiential but requires theoretical and conceptual grounding in initial university training, since educators are not born knowing how to play.**  
  `QTJW93UX` · unclassified · argued · Moukachar, Merie B., and Santos, Regina Rosa L. dos. (2020). Toy library: Possibilities of Actions in the Education of Pedagogues. *Education Quarterl  
  *Classifier:* This is a theoretical argument (drawing on Fortuna) about teacher education rather than librarian or LIS preparation, and no section currently addresses toy libraries/ludotheques or adjacent play-based institutions as training sites; it would need a subsection on toy libraries and allied play instit

- **Commercial TTRPG play studios (as documented ethnographically in Singapore) shape who participates and how players negotiate Eurocentric game discourses, offering a non-library comparator for institutional play venues.**  
  `UZAMI5IB` · unclassified · descriptive · Walton, Jo Lindsay (ed.). *Utopia on the Tabletop*. Brighton, UK: Ping Press, 2024. ISBN: 978-1-912802-92-0.  
  *Classifier:* The review has no section on non-library or commercial play venues as comparators, nor on international/non-Western TTRPG contexts; a subsection on comparative venue studies or international context (near 'Library Context, Community Demographics, and Rural Representation') would be needed, and the e

- **The potential of learning analytics for adaptive personalisation and predictive intervention in game-based learning remains underexplored, with most studies stopping at descriptive dashboards and formative/summative assessment.**  
  `WNZ7L4A2` · unclassified · descriptive · Banihashem, S. K., Dehghanzadeh, H., Clark, D., Noroozi, O., & Biemans, H. J. A. (2024). Learning analytics for online game-Based learning: a systemat  
  *Classifier:* This is a gap finding about the adjacent educational-technology field, not about library services; the review's gap sections concern library evidence quality, equity, infrastructure and practice, and no section currently frames adjacent GBL/learning-analytics research agendas, so a section such as '

- **Professional bodies such as ALA's GameRT use live-streamed play sessions as informal peer professional development, modelling rules teaching, play-alike recommendations, and programming discussion for librarians.**  
  `XJ445K2P` · unclassified · anecdotal · Summer Break! by @gnomedic (2024)  
  *Classifier:* The outline has no section on professional associations or peer-to-peer training channels for games programming; the Professional Practice gaps section describes absences rather than existing practice, so forcing this descriptive, non-scholarly example there would be a misplacement.

- **An adaptive computer agent that switches between teacher, peer, and student roles based on real-time learner behaviour produced significantly higher English achievement, higher self-efficacy, and lower language anxiety than a static-agent version of the same game among 56 Taiwanese junior high EFL students.**  
  `XVMADALR` · unclassified · measured · Hwang, G.-J., & Zhang, D. (2024). Effects of an adaptive computer agent‑based digital game on EFL students’ English learning outcomes. Education Tech   
  *Classifier:* This is a school-classroom EFL study with no library actor, setting, or service, so despite its quasi-experimental design it falls outside the review's games-based library services scope; it would only fit a section on transferable design evidence from non-library educational game research, which th

#### Cross-Cutting Conditions for Effective Games-Based Library Services — 10 claim(s)

- **Instructor-approved mastery quests generated unsustainable instructor workload and made 'waiting on feedback' the most frequently cited learner challenge (n=27), prompting recommendations to automate low-stakes approvals, use self/peer review, and reduce quest prerequisites.**  
  `398DACLK` · unclassified · descriptive · Kingsley, T., & Grabner-Hagen, M. M. (2023). It's a Winning Condition! Examining the Impact of Meaningful Gamification with Preservice Teachers. *Coll  
  *Classifier:* This is a transferable but descriptive, non-library implementation lesson about feedback latency and staff capacity in gamified instruction; no existing paragraph on library capacity or instruction addresses gamified-course workload, and importing it would require a paragraph explicitly framing less

- **ALA Round Tables (GameRT, GNCRT, FMRT, MAGIRT) collaboratively produce curated lists of queer-inclusive games, comics, films, and maps (e.g., Celeste, Thirsty Sword Lesbians, Yazeba's Bed & Breakfast) as practical selection aids for library collection development.**  
  `4UDVWW6X` · unclassified · descriptive · Queertacular Resource List 2024 (American Library Association Round Tables)  
  *Classifier:* This is a crowd-sourced resource list with no evaluative or empirical content, and the review's own inclusion criteria (P0087) exclude resource lists; it could at most be cited as an example of professional-association selection tools under 'Select, Describe, and Provide Access to Appropriate Games'

- **Educators' perceived usefulness and perceived ease of use significantly predict their intention to adopt gamification and game-based learning.**  
  `A4T69V37` · unclassified · measured · Lester, D., Skulmoski, G. J., Fisher, D. P., Mehrotra, V., Lim, I., Lang, A., & Keogh, J. W. L. (2023). Drivers and barriers to the utilisation of gam  
  *Classifier:* This is a synthesized quantitative (technology-acceptance) finding about university instructors, not library staff; the review's own scope (P0087) excludes non-library instructional research, and no paragraph addresses staff adoption determinants, so placement would require either a new paragraph on

- **ALA round tables function as professional infrastructure for GBLS by hosting virtual (Twitch/Zoom) peer-sharing events and recruiting members, supporting informal continuing education and community among game-focused library staff.**  
  `AJ7WNY5I` · unclassified · anecdotal · April Showers Bring Superpowers: A Crowd-Sourced Media Recommendation List by FMRT, GameRT, and GNCRT (2023)  
  *Classifier:* The outline has a 'Build Institutional Capacity and Sustainable Service Models' subsection but no candidate paragraph on professional associations or round tables as capacity-building structures, and this single event announcement is too thin to anchor a new paragraph on its own; a paragraph on prof

- **Professional library round tables (GNCRT and GameRT) advise that a robust collection development plan, community outreach, public support, and lobbying of officials are the primary defenses when game and graphic-novel collections face challenges.**  
  `EKQ3AVH9` · unclassified · anecdotal · Lanter, J., Norton, S., Wright, A., Porter, M., & Costello, D. (2023). Round Table: Addressing Censorship. *GameRT/GNCRT Publication*.  
  *Classifier:* No section of the outline addresses intellectual freedom, challenges, or censorship of game collections; a new subsection on 'Challenges, Censorship, and Intellectual Freedom' would be needed, and note the review's own criteria (P0087) exclude resource lists, so this source may only merit a mention 

- **Lore-based educational design demands high upfront production cost to embed all learning paths but thereafter operates in an 'unattended' mode that reduces ongoing instructor workload and allows simultaneous multi-learner access, a barrier AI may lower.**  
  `EMNRPJCG` · unclassified · argued · Sánchez-Cabrero, R. (2024). Conexiones en las nuevas metodologías educativas del Lore como recurso educativo. Educación y Humanismo, 26(46), 126-153.   
  *Classifier:* This is an argued cost/sustainability trade-off framed for formal classroom education, not library services; it would need a paragraph on narrative- or lore-based embedded learning design (e.g., under Build Institutional Capacity or Library Services Inside Games) that the outline currently lacks, an

- **Library services for marginalised communities should be designed by first listening to end users and through action-research, because transplanting an existing library model into special circumstances ('strange transplants are meant to fail') does not work.**  
  `H393P9Q4` · unclassified · argued · Civallero, E. (2007). Libraries, indigenous peoples, identity & inclusion. Paper presented at the 73rd IFLA General Conference and Council, Durban, So  
  *Classifier:* The argument is about indigenous library services generally and not about games, so placing it in a games-specific design-principles paragraph (e.g., P0213) would be a forced analogy; a section on community-led or decolonial service design principles applicable to GBLS would be needed.

- **Engagement in game-based learning is multidimensional and not stable over a programme: satisfaction and aesthetic appeal can stay high while perceived usability declines significantly as task difficulty increases.**  
  `KDKQJPCS` · unclassified · measured · Pan, Y., Adams, E. L., Ketterlin-Geller, L. R., Larson, E. C., & Clark, C. (2024). Enhancing middle school students’ computational thinking competency  
  *Classifier:* Repeated User Engagement Scale measures (usability decline p=.046) are a modest, non-library finding about how engagement should be measured over time; it would fit 'Evaluate, Adapt, and Decide What to Sustain' but no candidate paragraph there was supplied, so placement cannot be confirmed.

- **Goddard argues that pandemic-era virtual and curbside services should become a permanent hybrid 'new normal' sustained through federal advocacy (e.g., the $50M CARES Act allocation and the proposed Library Stabilization Fund Act).**  
  `LXYNXFMH` · unclassified · argued · Goddard, J. (2020). Public Libraries Respond to the COVID-19 Pandemic, Creating a New Service Model. Information Technology and Libraries, 39(4), 1–4.  
  *Classifier:* This is an advocacy position in an editorial, not evidence about games-based services, and the 'Build Institutional Capacity and Sustainable Service Models' subsection would need an explicit strand on hybrid/virtual service sustainability and external funding before it could be cited even as context

- **Participatory design that shares power with Native American students as co-designers surfaced library intimidation as a first-year barrier and yielded self-reported gains in comfort, confidence, belonging, and library use, but the project was not games-based and its outcomes rest on informal self-evaluation.**  
  `PQUI4EBZ` · unclassified · anecdotal · Young, S. W. H., & Brownotter, C. (2018). Toward a more just library: Participatory design with Native American students. *Weave: Journal of Library U  
  *Classifier:* The article is a participatory-design case study producing a poster series, not a games-based service, so it does not fit any GBLS paragraph; it could only inform a future paragraph on co-design methods with underrepresented populations under 'Facilitate Inclusive and Meaningful Participation', and 

#### Service Purposes and Library Functions — 7 claim(s)

- **Libraries acting as 'managers of memories and heritages' can support cultural recovery, identity consolidation, and social inclusion for indigenous peoples when the community retains ownership of the materials it codifies.**  
  `H393P9Q4` · unclassified · descriptive · Civallero, E. (2007). Libraries, indigenous peoples, identity & inclusion. Paper presented at the 73rd IFLA General Conference and Council, Durban, So  
  *Classifier:* This is a descriptive account of a non-games library project; the review's scope is games-based services, and the closest paragraph (P0155) already carries this general libraries-as-cultural-institutions point with sources that do not need a non-games Latin American indigenous case to add weight.

- **Zine collection guidance from academic libraries (Cornell, Purdue, Whitworth LibGuides) is being cross-referenced by gaming librarians, indicating that indie game zines sit at an intersection of games acquisition and existing alternative-press collection and preservation practice.**  
  `I32QDWTX` · unclassified · descriptive · Brandon, R., Costello, D., Porter, M., & Strang, R. (2024). Round Table Topic: Zine Month! [Roundtable discussion notes]. American Library Association  
  *Classifier:* The outline has no paragraph on acquiring, cataloging, or preserving small-press/indie game publications; a subsection on independent and self-published game materials within collections or heritage would be needed before this resource-list observation could be placed without forcing it.

- **Information literacy instruction should teach students to recognize the constructed, biased nature of labels and the power dynamics of cataloging rather than focusing solely on mastery of search techniques.**  
  `LZXZ98KR` · unclassified · argued · Langan, K. A. (2021). The Library Language Game: Information Literacy through the Lens of Wittgenstein's Language Games. Communications in Information  
  *Classifier:* The review's information literacy paragraphs concern game-based instruction; this is a general critical-information-literacy argument with no game component, so placing it there would be forced—it would need a section on critical librarianship or critical information literacy frameworks.

- **A library-associated gaming initiative bundled game sales with charitable donations to trans-serving organizations in Florida, linking GBLS programming to social-justice fundraising.**  
  `NCPXFTAT` · unclassified · anecdotal · “Were You Paying Attention?!” by Beth and Angel Make Games  
  *Classifier:* This is a single anecdotal, non-scholarly example and the outline has no subsection on advocacy, fundraising, or games-for-social-good partnerships; forcing it into 'Community, Belonging, Wellness, and the Public Commons' would overstate its evidentiary weight.

- **Well-designed information exchange ('store more, find less') is argued to enhance rather than constrain creative work by preventing information overload in large teams.**  
  `NKFASIAW` · unclassified · argued · Ludgate, S. (2012). The Solution to Stagnant Games? Librarians! Game Developer (formerly Gamasutra).  
  *Classifier:* This is an argued knowledge-management principle for corporate settings with no empirical support and no library-service context; it only loosely echoes P0161's framing of libraries as knowledge-production infrastructure and placing a non-scholarly games-industry blog there would be a forced fit.

- **Repurposing programmable gaming peripherals (gaming mice and keypads) for repetitive staff workflows in a document delivery unit was associated with a modest reduction in article request turnaround time (1.77 to 1.68 days) in a single-site pre/post comparison.**  
  `VQC6J2WZ` · unclassified · measured · Litsey, R., Harris, R., & London, J. (2018). CTRL “C” – CTRL “V”; using gaming peripherals to improve library workflows and enhance staff efficiency.   
  *Classifier:* The outline addresses games as content, programming, or service to patrons, not gaming hardware adopted for internal staff operations; a section on 'Gaming technology and culture in back-office library operations and staff ergonomics' would be needed, and the evidence is a weak uncontrolled pre/post

- **Self-selected library visits as a 'break space,' linked by the authors to the RULER emotional-intelligence framework, encourage students to monitor and regulate their own emotional needs.**  
  `WEHDD4ZH` · unclassified · anecdotal · Wittmann, Paula, and Nancy Fisher-Allison. 2020. "Going beyond School Libraries as Safe Havens." *Knowledge Quest* 48 (3): 40–49.  
  *Classifier:* This claim concerns the library as an emotional refuge rather than games or play per se; the review's wellness coverage is games-centred, so placing it would stretch scope, and a subsection on 'library as sanctuary/break space' in school settings would be needed if the review wanted to house it.

#### Programming Formats and Service Models — 6 claim(s)

- **A livestreamed liveplay of a tabletop RPG led by GameRT illustrates TTRPG programming delivered remotely to a dispersed professional and public audience rather than in-library.**  
  `4UDVWW6X` · unclassified · anecdotal · Queertacular Resource List 2024 (American Library Association Round Tables)  
  *Classifier:* The TTRPG programming subsection would be the natural home, but no candidate paragraph there was surfaced and a single event listing provides no description of design, participation, or results; placing it would require a new paragraph on remote/streamed TTRPG play that this source alone is too thin

- **Publisher cease-and-desist actions against fan-made TTRPG tools and content have been resolved according to the recipient's legal expertise and resources rather than legal merit, as shown by the contrasting D&D Tools and Play What You Want cases.**  
  `8B9VDF6R` · unclassified · anecdotal · Rosie Midget, "Intellectual Property or Modern Folklore? The Problem with Open Gaming Licenses in Tabletop Gaming," 48 Seattle University Law Review 1  
  *Classifier:* Two anecdotal cases from a student Note cannot support any existing claim about library programming, and the outline has no place for legal risk to community-created game content; it would belong in a yet-to-be-written section on legal and IP considerations for user-generated game material.

- **Teachers in treatment classrooms reported that the app's embedded assessments and ZPD-adaptive content made it easy to monitor progress and differentiate instruction across mixed-ability groups, and observers recorded sustained engagement and persistence with difficult content.**  
  `AB6TZT7M` · unclassified · descriptive · Bang, H. J., Li, L., & Flynn, K. (2023). Efficacy of an Adaptive Game‑Based Math Learning App to Support Personalized Learning and Improve Early Eleme  
  *Classifier:* The review has no section on adaptive or personalized digital learning tools as a service format, and this descriptive teacher-perception evidence from a school classroom does not bear on any existing library-programming paragraph closely enough to warrant placement; a subsection on adaptive learnin

- **Library 'amazing race' scavenger-hunt games (physical pit stops across library sections plus online hunts for databases, fake-news identification, and citation formatting) are a distinct, low-cost, annual programming format used in academic libraries for MIL instruction, and informal observation suggests students already familiar with library services complete the tasks faster, raising the questio**  
  `CB4XQXNR` · unclassified · anecdotal · Yap, J. M., & Peñaflor, J. (2020). The amazing library race: Developing students’ media and information literacy skills through games. Journal of Info  
  *Classifier:* The outline's programming-format subsections cover escape rooms, tournaments, TTRPGs, etc., but have no home for scavenger hunts/library races, which are one of the most common academic-library game formats; a subsection such as 'Scavenger Hunts, Library Races, and Gamified Orientation' would be nee

- **During the 2020 COVID-19 closures, U.S. public libraries pivoted programming and reference almost entirely to virtual platforms (Zoom, Discord, Facebook Live, YouTube), with systems such as San José Public Library moving from zero to over 2,000 virtual events and a ~400% rise in chat reference within months.**  
  `LXYNXFMH` · unclassified · descriptive · Goddard, J. (2020). Public Libraries Respond to the COVID-19 Pandemic, Creating a New Service Model. Information Technology and Libraries, 39(4), 1–4.  
  *Classifier:* This is an editorial compiling vendor figures and case anecdotes with no games content, so it cannot be placed in any games-specific programming paragraph; the review would need a section on pandemic-era virtual/hybrid programming (or a historical-continuities note on the 2020 virtual pivot, possibl

- **Geocaching is a distinct hybrid physical-digital game format (GPS-located, multi-stage, with trackable items and a central registry) that libraries can host, collect, and participate in alongside other programming formats.**  
  `PYRWUV4V` · unclassified · descriptive · Musser, L. (2008). Geocaching. *Gaming in Academic Libraries*, 127–134.  
  *Classifier:* The outline has no subsection for location-based, scavenger-hunt, or pervasive games, and forcing geocaching into the VR/AR or virtual-worlds paragraphs would misdescribe the medium; a new 'Location-Based, Scavenger Hunt, and Pervasive Games' subsection would be needed.

#### (no section proposed) — 5 claim(s)

- **Outdated service terminology (e.g., 'reference desk') fails to resonate with faculty and students, so how libraries name and market services, including new technology-rich ones, affects uptake.**  
  `2M3AP2GL` · unclassified · argued · De Long, Kathleen, Julie Garrison, and Marianne Ryan. "All In: A Public Services Philosophy for the Twenty-First Century Academic Library." *portal: L  
  *Classifier:* The marketing/terminology point is argued secondhand (summarizing Benedetti) and is not specific to games; no outline section addresses service naming, promotion, or marketing of GBLS, which would be needed (e.g., under Outreach, Participation, and New Audiences) before this could be placed.

- **Creative information behaviour draws on intuitive strategies—uncertainty, heuristics, serendipity, metaphor, analogy, and empathy—rather than solely analytic, logic-driven searching, suggesting information services should be designed to support implicit knowledge discovery, visualisation, and collaboration.**  
  `78GDIC6Y` · unclassified · descriptive · Steinerová, J. (2015). Looking for Creative Information Strategies and Ecological Literacy. In S. Kurbanoğlu et al. (Eds.), *Information Literacy: Mov  
  *Classifier:* The claim rests on a secondary meta-analysis of three Slovak interview/survey studies about scholars, managers, and artists with no connection to games or library gaming programmes; a section on information-behaviour theory or playful/exploratory information seeking would be needed to house it.

- **Stakeholders perceive AI-supported personalization within DGBL as enabling dynamic adaptation of learning materials to individual performance (r = .58), though this is attitudinal rather than observed system behaviour.**  
  `7GVIIXMR` · unclassified · descriptive · Baltezarević R. & Baltezarević I., (2025). Digital Game-Based Learning’s (DGBL) Effect on Students’ Academic Performance, International Journal of Cog  
  *Classifier:* The outline has no section on AI-driven or adaptive game-based learning in library contexts; a subsection on AI-supported personalization or adaptive gameful learning tools would be needed, and self-reported perception data would only warrant mention as emerging interest rather than evidence of effe

- **Educational data optimized for sorting and gatekeeping (e.g., reading-level labels on library books, standardized testing in the Identifiable Individualized quadrant) reshapes learner identities and can produce inequity without any malevolent intent, simply through parameter and feature choices.**  
  `BTXASJEW` · unclassified · argued · Berland, M., & Garcia, A. (2024). *The Left Hand of Data: Designing Education Data for Justice*. Cambridge, MA: The MIT Press.  
  *Classifier:* The review has no section on data ethics, privacy, surveillance, or algorithmic sorting in games-based library services; placing this argued critique in cataloging, evaluation, or learning-outcomes paragraphs would be forced, so a new 'Data Ethics, Privacy, and Surveillance in GBLS' section would be

- **School librarians can use non-game digital tools (e-books, text-to-speech/translation features, leveled-text platforms, social reading networks) to expand text access, scaffold struggling readers and ELLs, differentiate instruction, and build a social reading culture.**  
  `WEAAMT6U` · unclassified · argued · Knapp, Nancy Flanagan. "Using Technology to Foster 'Real Reading' in the School Library and Beyond." *Knowledge Quest* 48, no. 1 (September/October 20  
  *Classifier:* Four of Knapp's five strategies concern general educational technology for literacy, not games or gameful design, so they fall outside a games-based library services review; placing them would require a section on broader technology-mediated literacy support in school libraries, which this review do

#### Conceptual Terrain: Games, Play, and Library Service — 5 claim(s)

- **Academic library space planning has been guided overwhelmingly by knowledge of library operations rather than systematic assessment of how students learn (directors evaluated operations in 85 percent of 240 projects but student learning in only 41 percent), and library success should be judged by resulting learning rather than frequency of use.**  
  `8896BQKL` · unclassified · measured · Bennett, S. (2005). Righting the balance. In K. Smith (Ed.), *Library as Place: Rethinking Roles, Rethinking Space* (pp. 10–24). Council on Library an  
  *Classifier:* The claim concerns library building design and a service-to-learning paradigm shift with no reference to games or play; it would need a subsection on the learning-commons/learning-culture lineage of library space (e.g., under 'Libraries as Playful Spaces and Service Environments' or 'Historical Cont

- **Scenario planning can function as 'serious play' that lets library leaders rehearse alternative futures and organizational identities in a low-risk setting, and this shared narrative framework can persist across leadership transitions.**  
  `EYQUEMRN` · unclassified · anecdotal · Adams, M. J., Finch, M., & Gamble, B. (2023). More than a Game: Scenario Planning, Imagination, and the Public Library’s Future. *Public Library Quart  
  *Classifier:* This is a single reflective case study of strategic planning by the library's own directors and consultant, and it concerns playfulness in organizational practice rather than any games-based service to patrons; the review would need a section on play/playfulness as a staff or strategic-planning prac

- **Game play reveals that human agency is fluid and modular: players can rapidly take up 'layered' temporary agencies regulated by their primary agency, then discard them when the game ends, which makes games a tool for exploring and developing one's own practical capacities.**  
  `JQCMD6SS` · unclassified · argued · Nguyen, C. Thi. (2019). "Games and the Art of Agency." *Philosophical Review*, 128(4), 423–462.  
  *Classifier:* This is a philosophy-of-action argument about the structure of agency with no paragraph in the outline addressing theoretical foundations of play or self-development through games; it would require a new subsection on philosophical and theoretical accounts of play (or a theoretical grounding for the

- **Glitches, structural constraints, anti-piracy mechanisms and subversive practices like modding or cheating are not design failures but a productive 'rivalry' through which the game asserts its materiality and meaning is generated.**  
  `KUH3ZRH3` · unclassified · argued · Janik, Justyna (2021), ‘Intra-acting bio-object: A posthuman approach to the player–game relation’, Journal of Gaming & Virtual Worlds, 13:1, pp. 21–3  
  *Classifier:* No paragraph in the outline addresses the ontology of play or the agency of the game object; placing this argued, non-empirical claim in practice-oriented sections (modalities, evaluation, concerns) would be forced, and it would require a dedicated subsection on theoretical foundations of the player

- **Traditional and electronic games can both have a place in a toy library collection because the ludic and educational functions of play coexist rather than compete and ludic practices are cultural practices continually remade.**  
  `QTJW93UX` · unclassified · argued · Moukachar, Merie B., and Santos, Regina Rosa L. dos. (2020). Toy library: Possibilities of Actions in the Education of Pedagogues. *Education Quarterl  
  *Classifier:* The claim is a literature-based argument (Kishimoto, Brougère) made for a Brazilian pedagogy toy library rather than a library service context, and none of the candidate paragraphs address the ludic-versus-educational polarization; placing it in Analog/Digital/Hybrid Affordances would force an educa

#### Introduction: Why Games-Based Library Services Matter — 3 claim(s)

- **In a four-week gamified, mastery-learning unit built on RECIPE elements, 96% of preservice teachers (n=72/75) met the winning condition, most continued questing past the threshold, and self-reported identified and intrinsic motivation (M=3.76/4) exceeded external and introjected motivation, though without pretest or longitudinal data.**  
  `398DACLK` · unclassified · measured · Kingsley, T., & Grabner-Hagen, M. M. (2023). It's a Winning Condition! Examining the Impact of Meaningful Gamification with Preservice Teachers. *Coll  
  *Classifier:* This is a measured but single-site, non-library teacher-education study with no control, pretest, or follow-up; it does not bear on any library service paragraph and would need a sub-section on gamification evidence from adjacent higher-education instruction (e.g., under 'Games for Learning, Health 

- **Optional planning supports in a learning game saw highly uneven uptake (26% of students never opened the tool and only 0.66 plans per student were completed), indicating that unenforced in-game scaffolds cannot be assumed to be used as designed.**  
  `7DGIQRM9` · unclassified · descriptive · Goslen, A., Taub, M., Carpenter, D., Azevedo, R., Rowe, J., & Lester, J. (2025). Leveraging student planning in game-based learning environments for s  
  *Classifier:* Descriptive usage statistics from a school-based game-based learning study have no corresponding paragraph in a review about library services; a section on evidence from educational game-based learning research outside libraries (or a 'design of learning games' subsection) would be needed before thi

- **Children can rapidly acquire biology, arithmetic, spelling, and geography knowledge through narrative- and competition-driven games such as Cellcraft and Stack the Countries.**  
  `AE9HKHNN` · unclassified · anecdotal · Timothy, A. (2013). Addiction vs. Reflection: Unlocking the Potential of Games. GAME-BASED LEARNING.  
  *Classifier:* A parent's anecdotes about his own children cannot support or corroborate any outcome claim in the review; it would only fit as an illustrative example of the anecdotal advocacy literature, which the current outline does not have a place for.

#### Instruction, Orientation, and Information Literacy — 2 claim(s)

- **Because LLM outputs are stochastic and can be erroneous or biased, their low opportunity cost tempts learners to outsource cognitive work, risking deskilling unless users develop the domain expertise needed to critically evaluate AI-generated content.**  
  `KY2K8TWH` · unclassified · argued · Huber, S. E., Kiili, K., Nebel, S., Ryan, R. M., Sailer, M., & Ninaus, M. (2024). Leveraging the Potential of Large Language Models in Education Throu  
  *Classifier:* This is an argued claim about AI literacy and critical evaluation in general education with no library framing; the review currently has no paragraph or subsection on LLMs/generative AI in relation to games-based library services, so a new subsection on AI and information literacy in GBLS would be n

- **Scaffolding game-based instruction from simple, low-stakes physical games to a complex ERP simulation increased undergraduate students' engagement and perceived understanding of abstract business-process concepts.**  
  `MR2KV4NF` · unclassified · measured · Farkas, B., Shang, Y., & Alhourani, F. (2022). Teaching Tip: Teaching Business Process Concepts in an Introductory Information Systems Class: A Multi-  
  *Classifier:* The study is a Likert-survey evaluation (n=63) of game-based learning in a business information systems course with no library involvement, so despite measured perceptions it does not bear on library instruction claims; it would require a section on game-based learning evidence from non-library high

#### Scope, Definition, and Review Approach — 1 claim(s)

- **This source is a curated bibliographic list of GBLS resources (articles, books, libguides) rather than a study, and so contains no evaluable evidence on outcomes or practice.**  
  `FE73J8WI` · unclassified · anecdotal · gamesplay2023(FE73J8WI)  
  *Classifier:* The review's own methodology explicitly excludes resource lists, so the honest placement is exclusion from the synthesis (possibly counted among the 85 excluded items) rather than citation in any substantive section.

---

## 3. Claims needing a new paragraph in an existing section

164 claims fit a section but no paragraph in it. These are
lower priority than the two classes above: the section exists, so the
work is drafting rather than deciding. Counts by section:

| claims | section |
| --- | --- |
| 59 | Cross-Cutting Conditions for Effective Games-Based Library Services |
| 27 | Gaps in the Literature and Future Research Agenda |
| 27 | Service Purposes and Library Functions |
| 16 | Introduction: Why Games-Based Library Services Matter |
| 12 | Programming Formats and Service Models |
| 3 | Gaps in the Literature and Future Research Agenda > Evidence Quality and Outcome Gaps |
| 3 | Scope, Definition, and Review Approach |
| 3 | Service Purposes and Library Functions > Instruction, Orientation, and Information Literacy |
| 2 | Conceptual Terrain: Games, Play, and Library Service |
| 2 | Cross-Cutting Conditions for Effective Games-Based Library Services > Facilitate Inclusive and Meaningful Participation |
| 1 | Description, Discovery, and Games Advisory |
| 1 | Service Purposes and Library Functions > Collections, Circulation, and Equitable Access |
| 1 | Service Purposes and Library Functions > Challenges to Cataloging Games |
| 1 | Cross-Cutting Conditions for Effective Games-Based Library Services > Build Institutional Capacity and Sustainable Servi |
| 1 | Introduction: Why Games-Based Library Services Matter > Historical Continuities and the Evolving Library Mission |
| 1 | Service Purposes and Library Functions > Outreach, Participation, and New Audiences |
| 1 | Community, Belonging, Wellness, and the Public Commons |
| 1 | Challenges to Cataloging Games |
| 1 | Defining Key Terms |
| 1 | Build Institutional Capacity and Sustainable Service Models |

The full list, with each claim's source and evidence strength, is in
`human-in-the-loop-study/data/integration/claim_placements.csv`
(filter `role == new_subtopic`).

---

## How these were produced

Stage 7 of the integration pipeline reads each newly summarised article
and extracts the claims it contributes, then places each claim against a
specific paragraph with a role. Only `corroborates` and `extends`
integrate automatically. The roles on this page are the ones the
pipeline is not permitted to act on.

Reproduce with `./living-lit-review/pipeline/integrate.sh --classify-only`.

