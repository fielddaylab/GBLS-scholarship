# Berland, M., & Garcia, A. (2024). *The Left Hand of Data: Designing Education Data for Justice*. Cambridge, MA: The MIT Press.

# Objective Metadata

Citation_Key: berland2024
Year: 2024
Zotero_Item_Key: BTXASJEW
Better_BibTeX_Citation_Key: 
Attachment_Key: IIGM9DNE

# Structured Extraction

## Purpose
The book argues that educational data—how it is collected, interpreted, and used—shapes and often harms young people's lives, and proposes a speculative, justice-oriented framework (AnSpec, the Anonymity Spectrum) for reimagining how data is designed and used across schools, informal learning environments, museums, libraries, and educational games. It seeks to help researchers, educators, and designers make more ethical and equitable data decisions.
Evidence: "this book strives to understand data in ways that imagine more just futures while building on our existing technologies and knowledge" (ch. 1); "We can use a speculative approach that imagines better ways of living alongside data, and this book argues that we need not wait to do better today" (ch. 1).
Confidence: high

## Method
The book is a theoretical and speculative monograph. It combines critical analysis, speculative design thinking, and illustrative examples drawn from the authors' own teaching and research projects (e.g., Beats Empire), plus readings of science fiction. It includes runnable Python code in interludes to demonstrate how ordinary code decisions reinforce inequity. There is no single empirical study; the approach is essayistic, framework-building, and design-oriented.
Evidence: "we approach the intersections of data, education, play, and social justice through speculative, practical, empirical lens, and critical lenses" (ch. 1); "we offer a series of interludes. These are practical applications of our theoretical perspectives with working program code" (ch. 1).
Confidence: high

## Population and Data
Not applicable in the sense of a single empirical sample. The book draws on heterogeneous illustrative cases: a high school English classroom using the Renaissance Learning Star Reading test, British Museum visitor-pathing data, digital games (Good Sudoku, Beats Empire, Tetris), US census and advertising data, corporate A/B testing, and depictions of education in science fiction (Star Trek, Ender's Game, Le Guin).
Evidence: "In the high school where Antero taught..."; "the example of a room at the British Museum (in Savoy et al., 2014)"; "Beats Empire project with scholars, researchers, designers, students, teachers, and schools."
Confidence: high

## Findings
The book advances claims rather than measured results: (1) formal school assessments cluster almost entirely in the Identifiable Human (IH) quadrant of AnSpec, reinforcing ranking, gatekeeping, and surveillance; (2) data optimized for capitalist systems will sort and reshape student identities in harmful ways; (3) aggregation and identification are always political acts, and anonymous data tends over time to slide toward identifiability; (4) even simple code—such as an adaptive arithmetic assessment—embeds systematic inequity through feature-engineering decisions; (5) alternative designs in other AnSpec quadrants are feasible, as in Good Sudoku's anonymous individualized strategy feedback and Beats Empire's classroom-level (identifiable grouped) assessment, though the latter proved unfamiliar and difficult for teachers to integrate.
Evidence: "All these examples, as well as most assessments that happen throughout K-12 schooling, fall into the Identifiable Human (IH) quadrant of the AnSpec"; "data optimized for systems of capitalism will nearly always yield processes that sort and reshape student identities and bodies in similar ways"; "simple code can reinforce existing systemic inequities" (Interlude: Assessment); "it is a deeply unfamiliar modality of assessment."
Confidence: high

## Implications
The authors recommend that educational researchers and designers (1) use AnSpec as a critical lens to examine where their data fall and what is foregrounded, backgrounded, or erased; (2) deliberately explore assessment and data designs outside the IH quadrant; (3) center learner agency and privacy and collect only what is needed, reducing the "risk surface"; (4) use participatory co-design and code audits to surface designer bias; and (5) recognize that "every act is an intervention" requiring ongoing critical reflection.
Evidence: "every act is an intervention, and, therefore, it is imperative to look through a critical lens as you act"; "it is always incumbent on us to collect only that information that we need to collect"; "we seek to help guide research approaches that preserve and affirm the dignities of participants."
Confidence: high

# Summary

*The Left Hand of Data: Designing Education Data for Justice* by Matthew Berland and Antero Garcia (MIT Press, 2024) is a speculative, justice-oriented monograph that interrogates how educational data shapes the lives of young people and proposes a framework—AnSpec, the Anonymity Spectrum—for reimagining data design in education. (The source text available for this coding comprises the front matter, chapters 1–4, and the Assessment interlude; the table of contents indicates further chapters on schools, "Museums, Libraries, Informal, and Voluntary Learning Spaces," games and learning, and making, which were not available for review.) Drawing on critical theory, the authors' own teaching and design projects, and speculative readings of science fiction, the book argues that current educational data practices overwhelmingly serve systems of surveillance and sorting, and that researchers and designers must imagine and build more just alternatives.

The book opens with an account of Garcia's experience teaching high school English, where students were assessed each year with the Renaissance Learning Star Reading test. The test produced "grade equivalent" scores and "ZPD" (zone of proximal development) bands that labeled teenagers as reading at elementary levels; every book in the school was then physically labeled with the reading band permitted to access it, "making clear which books were for whom." The authors note that from the standpoint of its creators the test "was not false; it was consistent, repeatable, and clear," yet its effects were demoralizing. From this they generalize that "data optimized for systems of capitalism will nearly always yield processes that sort and reshape student identities and bodies in similar ways."

Central to the book is AnSpec, a two-dimensional space organized along axes of anonymity/identification and aggregation/individualization, yielding four quadrants: Anonymous Grouped (AG), Identifiable Grouped (IG), Identifiable Individualized (IH), and Anonymous Individualized (AH). The authors map existing practices onto it—traffic counters and British Museum visitor-pathing data (AG), the census and targeted advertising (IG), standardized tests and school records (IH), adaptive game mechanics and restaurant dietary preferences (AH)—while insisting that the quadrants "bleed into one another" and that AH data is "inherently unstable," tending to become identifiable as more of it accumulates. They also critique their own axes, asking "Why these specific axes? What do these axes erase?", and present AnSpec less as a definitive model than as a lens that "helps denaturalize naturalized bias."

Assessment is the book's central application. Chapter 4 argues that the SAT, ACT, GRE, AP exams, exit exams, and most classroom testing all fall into the IH quadrant, reinforcing ranking, gatekeeping, stereotype threat, and the test-prep industry. Against this the authors offer contrasting cases: *Good Sudoku*, which assesses players' strategies and offers targeted guidance without caring who they are and without meaningful penalty; and *Beats Empire*, a culturally relevant assessment game co-designed with New York City public school students and teachers, in which "it is literally impossible to assess a student negatively" because competencies surface only at the classroom level, giving teachers aggregate feedback through a dashboard. The authors are candid about the tradeoffs: classroom-level assessment proved "a deeply unfamiliar modality" that many teachers found difficult to act upon, which pushed the team toward a dashboard of reports and "insights" rather than a report. The Assessment interlude then walks readers through runnable Python for an adaptive arithmetic assessment, showing how a single "difficulty" parameter and the choice of which "features" to scale quietly determine which students stall out—demonstrating that "assessment inequity does not require malevolence."

Chapters 2 and 3 develop the methodological and ethical consequences. Aggregation, the authors argue, is unavoidable—"our brains do not allow otherwise"—so the question is how to aggregate without recapitulating systemic oppression; avoiding explicit political categories does not avoid racism but hides it ("race evasiveness"). They recommend design-based research that incorporates participatory co-design, O'Neil-style code audits, and explicit accounting of what data are kept and why, offering the example of logging a flag for "HOME ADDRESS FOUND" rather than the address itself in order to reduce the "risk surface." Against the graduate-school maxim to "KEEP EVERYTHING ALWAYS," they ask whether it is ever acceptable to keep data one would not feel comfortable explaining to a participant, invoking the case of Henrietta Lacks. Their summative stance, borrowed from Uri Wilensky, is a set of questions—"What did you foreground? What did you background? What is erased?"—coupled with the claim that "every act is an intervention."

Relevance to games-based library services is real but indirect. Libraries appear in the available text only in passing, as one of the settings where young people interact with data, and the book's substantive institutional cases are classrooms, a museum, and commercial platforms. Its transferable value lies in its treatment of games as assessment and data-collection environments, its warning that engagement metrics and adaptive systems encode designer assumptions, and its insistence that evaluation be accompanied by reflection on who is identified, who is aggregated, and what is erased—concerns directly applicable to libraries that track user behavior, assess learning outcomes from game programs, or deploy adaptive digital services.

# Subjective Metadata

Coded_By: qwen4-35b-a3b-w4a16 / joshua / claude-opus-5
Version: 1.2

## Source_Type
Value: book
Confidence: high
Evidence: Published by The MIT Press with ISBNs, Library of Congress cataloging data, anonymous peer review acknowledged, and a nine-chapter monograph structure plus interludes.
Reason_For: A scholarly monograph from a university press fits "book" precisely.
Reason_Against: none

## Evidence_Type
Value:
- theoretical_or_conceptual
- instrument_or_framework_development
Confidence: high
Evidence: "we approach the intersections of data, education, play, and social justice through speculative, practical, empirical lens, and critical lenses"; "this chapter proposes a lens on data and education ... which we will call AnSpec"; "this framework helps denaturalize naturalized bias."
Reason_For: The book advances critical arguments about data justice and explicitly proposes, labels, and problematizes a conceptual framework (AnSpec) intended for use by other researchers.
Reason_Against: The book narrates design work (Beats Empire, co-design sessions in NYC schools) that could support implementation_case, but these appear as illustrations of the framework rather than as reported cases with data or findings.

## Primary_Methodology
Value: theoretical_or_conceptual
Confidence: high
Evidence: The book develops, applies, and critiques the AnSpec framework across contexts; no study design, sample, or analysis procedure is reported. "Rather than focusing on prosecuting the legacies of harm reaped by poor data collection, most of the following chapters look at specific contexts and examples of current data collection."
Reason_For: The dominant mode is framework building and conceptual argument, with illustrative code and examples.
Reason_Against: The book discusses design-based research and participatory co-design at length and reports on the authors' own DBR project, but it theorizes these methods rather than reporting a study conducted with them.

## Library_Context
Value: unspecified_library_context
Confidence: medium
Evidence: "the ways that we use data to shape possible futures of young people as well as the schools, informal learning environments, colleges, libraries, and educational games where these young people interact"; table of contents lists chapter 6, "Museums, Libraries, Informal, and Voluntary Learning Spaces," and an "Interlude: Museums and Libraries," neither of which is included in the available source text.
Reason_For: Libraries are invoked generically as one of several learning settings; no library type is named or analyzed in the available text, which is exactly the condition this value describes.
Reason_Against: non_library_context was considered because every setting actually analyzed in the available excerpt is a classroom, museum, commercial platform, or game; cultural_heritage_institution was considered because of the sustained British Museum visitor-tracking example, but that discussion concerns location data rather than games as collected or exhibited objects. A fuller reading of chapter 6 could warrant multiple_library_types.

## Game_Format
Value:
- digital_game
Confidence: high
Evidence: "One particularly thoughtful example of a public-facing puzzle game is Good Sudoku"; "Beats Empire is designed to be a culturally relevant assessment game for New York City (NYC) public schools"; "it is hard to determine someone's name or address ... based on how they play a game like Tetris, but the game can adapt to their specific play style."
Reason_For: Every game discussed at any length is digital and screen-based (Good Sudoku, Beats Empire, Tetris, first-person shooters), and the authors' interest is in the behavioral data such games log.
Reason_Against: gamification was removed on audit: the book critiques scoring, ranking, and points in assessment systems but does not describe applying game elements to non-game library or classroom activities, and its game examples are full games rather than gamified services. A single clause notes that "board games often include complex mechanics to 'even the playing field,'" which is too slight to support tabletop_game.

## Service_Area
Value:
- learning_and_literacy
Confidence: medium
Evidence: "Beats Empire ... provides feedback to teachers regarding what their class understands about the grade-level computer science content"; the Star Reading example concerns literacy assessment and reading levels; "If successful, this book will enable readers to generate creative solutions on how to use data ethically in education."
Reason_For: Insofar as the book addresses any service function, it is learning and literacy: assessment of learning, data literacy, and games used to support and measure understanding.
Reason_Against: The book describes no library service, so all Service_Area coding is extrapolation. collections_and_access was removed on audit: although "Every book was affixed with a label designating the band of reading levels that could access it" is genuinely about restricting access to a collection, this is a classroom/school book-leveling practice rather than a library collection or access service, and retaining the code would overstate the book's relevance.

## Audience
Value: educators
Confidence: high
Evidence: "these chapters are written to support the needs and growing concerns of the angry parent, the angry educational researcher, the angry teacher, the angry principal ... If you are a researcher who works toward a commitment that school should build from a foundation of equitable learning futures ... this book is for you."
Reason_For: The book explicitly addresses teachers, principals, educational researchers, and designers as its readership.
Reason_Against: Parents and policymakers are also named, and students are the population whose data is at stake rather than the intended audience; but educational professionals are the dominant addressee.

## Intended_Outcome
Value: institutional_capacity
Confidence: medium
Evidence: "If successful, this book will enable readers to generate creative solutions on how to use data ethically in education"; the Beats Empire dashboard "supports live classroom management," "offers classroom 'reports' on what is clearly understood," and "provides 'insights' with some suggested options for what to do about the reports"; "it is always incumbent on us to collect only that information that we need to collect."
Reason_For: The outcome the book works toward is improved professional and institutional capability—better assessment design, better data governance, trained critical reflection among educators, researchers, and designers—which the schema's institutional_capacity value explicitly includes ("assessment," "implementation capacity," "infrastructure").
Reason_Against: equitable_access was the prior code and matches the book's justice framing, but the schema defines equitable_access narrowly as improved access to games, technologies, spaces, collections, expertise, or cultural participation, which the book does not address; not_applicable is also defensible because the book assesses no single program's outcomes.

## Evidence_Confidence
Value: theoretical_or_conceptual
Confidence: high
Evidence: The book offers a framework and critical arguments with no outcome measurement; AnSpec is presented as "one approach at seeing what is occurring from a vantage point not often perched upon within our fields" and the authors state "By no means are we arguing that AnSpec is the best representation of possible discourses for data."
Reason_For: Contributions are conceptual; no empirical test or outcome evidence is reported, and the authors explicitly decline to claim their framework is validated.
Reason_Against: The Beats Empire and Good Sudoku discussions report practical experience (including the finding that teachers struggled with classroom-level assessment), which edges toward practitioner_knowledge, but these are narrated as illustrations rather than assessed outcomes.

## Service_Conditions_Addressed
Value:
- evaluation_or_reflection
- community_assessment_needed
- inclusive_design_or_accessibility
Confidence: high
Evidence: "every act is an intervention, and, therefore, it is imperative to look through a critical lens as you act"; "O'Neil (2016) describes code audits as a very useful tool for examining bias"; "What did you foreground? What did you background? What is erased?"; "Prof. Betsy DiSalvo (Georgia Tech) led a team of researchers, students, and teachers in co-design sessions in NYC public schools"; "we did various levels of fact-finding about both student-content connections and content-theme connections"; "if we are not conscious about how we are replicating oppression, and actively keep working to counter that, we are almost certainly going to replicate the oppression."
Reason_For: Evaluation and critical reflection on whether a design does what it claims is the book's central prescription. Community assessment appears as participatory co-design and local fact-finding undertaken to establish cultural relevance. Inclusive design is addressed through sustained discussion of how aggregation and feature choices disadvantage Black, disabled, low-income, and gender-nonconforming participants, together with concrete mitigations (explicit labeling, data minimization, exposing assumptions).
Reason_Against: All three conditions are developed for educational research and design rather than for library services, so their application to GBLS is by analogy. access_infrastructure_required and sustainable_operations are not addressed.

## Conceptual_Theme
Value:
- social_equity_and_access
- educational_psychology
Confidence: high
Evidence: "There are fundamental questions that the construction of race in the US poses to every educational endeavor: Are you making things better for people who have been systematically oppressed?"; critical engagement with Vygotsky's zone of proximal development, cognitive load theory, Schank's goal-based scenarios, and "almost every model of learning—cognitivism, behaviorism, direct instruction, sociocultural constructivism, apprenticeship."
Reason_For: Equity, oppression, and justice are the book's organizing commitments, and learning-science frameworks supply the vocabulary through which assessment and feedback are analyzed.
Reason_Against: The catch-all multiple_themes was removed on audit as redundant with the two specific themes already listed; critical theory and data science/STS traditions (Benjamin, Noble, D'Ignazio & Klein, Foucault) are also integrated but have no dedicated schema value.

## Coding_Confidence
Value: medium

# Potential Contributions to Review

## Game Evaluations are Not Without Concern
Contribution_Text: Berland and Garcia supply a critical vocabulary for worrying about how game-based services are measured. Their AnSpec framework shows that nearly all formal educational assessment clusters in a single quadrant—identifiable data about individuals—which they argue reinforces ranking, gatekeeping, and stereotype threat, and they document the demoralizing effects of one such instrument (the Star Reading test) even though it was "consistent, repeatable, and clear" on its own terms. Their Assessment interlude walks through working code for an adaptive arithmetic assessment to show that "assessment inequity does not require malevolence": a single difficulty parameter and the unexamined choice of which "features" to scale determine which learners stall out. For a review weighing claims made on behalf of games in libraries, this supports two cautions: that engagement and score data embed designers' assumptions about who learners are, and that instruments which appear neutral can still sort participants in patterned ways. Their contrasting cases are equally useful—Good Sudoku assesses strategy anonymously and without penalty, while Beats Empire deliberately makes individual negative assessment impossible by reporting only at the classroom level.

## Evaluate, Adapt, and Decide What to Sustain
Contribution_Text: The book offers transferable conditions for evaluating game-based services responsibly. Berland and Garcia argue that "every act is an intervention," that evaluation must include reflection on its own framing ("What did you foreground? What did you background? What is erased?"), and that code audits and participatory co-design are practical mechanisms for surfacing designer bias before deployment. They counsel data minimization against the research habit of keeping everything—recording a flag that a home address was encountered rather than the address itself, so as to reduce the "risk surface"—and ask whether it is ever acceptable to retain data one would not feel comfortable explaining to the participant. They also report an instructive adaptation problem: when Beats Empire returned classroom-level rather than individual results, teachers found the modality "deeply unfamiliar" and hard to act on, prompting the team to redesign reporting as a live dashboard with suggested next steps. For libraries deciding what to measure and what to sustain, this illustrates that the feasibility of an evaluation design depends as much on staff interpretability as on methodological defensibility, and that assessment choices carry privacy and equity consequences for the patrons being counted.

## Productive Incongruences
The book is about educational data justice, not games-based library services, and the fit with the schema is correspondingly loose. Libraries appear in the available source text only in a passing list of settings where young people encounter data; the table of contents indicates a chapter and interlude on "Museums, Libraries, Informal, and Voluntary Learning Spaces" that were not part of the text available for coding, so Library_Context is recorded as unspecified rather than inferred from that heading. Service_Area, Intended_Outcome, and Service_Conditions_Addressed are all extrapolations: the book names no library service, and its service-like objects are an assessment test, two digital games, and a teacher dashboard. On audit, collections_and_access and gamification were removed as over-reaches, and Intended_Outcome was moved from equitable_access to institutional_capacity because the schema defines the former as access to games, technologies, spaces, or collections—something the book does not discuss—while the latter explicitly covers assessment and implementation capacity. One further incongruence worth recording: the most access-relevant episode in the book, in which every volume in a school was labeled with the reading band permitted to borrow it, concerns books rather than games and a classroom rather than a library, so it fits no Service_Area cleanly despite being directly about restricting access to a collection. Finally, the source itself contains a labeling inconsistency—the Good Sudoku discussion appears under a heading reading "Anonymous Grouped (AG)" while the text identifies the data as AH, and a second "Anonymous Grouped (AG)" heading follows later in the chapter; the coding follows the text rather than the heading.

# Audit Provenance

Audited: yes
Audited_By: claude-opus-5
Audit_Action: revised classifications; revised summary
Audit_Notes: Audited for low/medium-confidence fields against the available source text (front matter, chapters 1-4, Assessment interlude). Confirmed Source_Type, Evidence_Type, Primary_Methodology, Audience, Evidence_Confidence, and all Structured Extraction sections. Revisions: Game_Format reduced from digital_game + gamification to digital_game (confidence medium -> high; the book critiques scoring in assessment but does not treat gamification of non-game activities, and board games receive only one clause); Service_Area reduced from learning_and_literacy + collections_and_access to learning_and_literacy (confidence low -> medium; the book-leveling episode is a classroom practice, not a library collection service, and is instead documented as an incongruence); Intended_Outcome revised equitable_access -> institutional_capacity (medium; equitable_access is defined in the schema as access to games, technologies, spaces, collections, or expertise, which the book does not address, whereas institutional_capacity explicitly covers assessment and implementation capacity and coheres with Audience: educators); Service_Conditions_Addressed added inclusive_design_or_accessibility and raised confidence to high (the book discusses barriers for Black, disabled, low-income, and gender-nonconforming participants at length and proposes mitigations); Conceptual_Theme dropped the redundant multiple_themes catch-all, retaining the two specific themes. Library_Context confirmed as unspecified_library_context at medium confidence, with non_library_context and cultural_heritage_institution considered and rejected. Summary revised for accuracy and coverage: added a note on which portions of the source were available (the prior summary cited chapter 6 content known only from the table of contents), added the Beats Empire tradeoff finding that teachers found classroom-level assessment hard to act on, added the AnSpec quadrant mappings and the AH-to-IH instability claim, added data-minimization and code-audit recommendations, and made the library-relevance paragraph more precise about the indirectness of the connection. Contributions: Target_Section headings verified against the manuscript; the generic "Cross-Cutting Conditions for Effective Games-Based Library Services" target was replaced with the more specific "Evaluate, Adapt, and Decide What to Sustain" and both contribution texts rewritten with source-grounded detail. Deleted the self-contradictory Out of Scope section per template instructions (the article is retained in scope as an indirect conceptual contribution). Overall Coding_Confidence remains medium because the book's relevance to library services is inferential; not flagged for human review, though a coder with access to chapter 6 and the Games chapter should revisit Library_Context, Service_Area, and Game_Format.
Sampled_For_Quality: no
