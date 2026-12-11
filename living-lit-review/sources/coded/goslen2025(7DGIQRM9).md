# Goslen, A., Taub, M., Carpenter, D., Azevedo, R., Rowe, J., & Lester, J. (2025). Leveraging student planning in game-based learning environments for self-regulated learning analytics. *Journal of Educational Psychology*. https://doi.org/10.1037/edu0000901

# Objective Metadata

Citation_Key: goslen2025
Year: 2025
Zotero_Item_Key: 7DGIQRM9
Better_BibTeX_Citation_Key: 
Attachment_Key: JDWRFJWN

# Structured Extraction

## Purpose
The article analyzes trace data from middle school students' use of a novel planning support tool embedded in CRYSTAL ISLAND, a narrative game-based learning environment, in order to identify self-regulated learning (SRL) processes and to build a data-driven student plan recognition framework capable of supporting real-time adaptive scaffolding.

Evidence: "This paper presents an analysis of approaches for using trace data logs of student planning and problem-solving during interactions with a game-based learning environment named CRYSTAL ISLAND to identify key metacognitive processes that enable the creation of adaptive scaffolding."
Confidence: high

## Method
Analysis of automatically logged gameplay trace data. Quantitative strand: descriptive statistics of planning-tool features, a Wilcoxon rank sum test comparing gameplay duration, a Fisher exact test, and multiple logistic regression predicting whether students solved the mystery. Machine learning strand: six supervised models (SVM, RF, NB, LR, MLP, LSTM) for two multi-label prediction tasks, tuned via nested 5-fold cross-validation with stratified student-level splits and evaluated with macro-average F-measure, followed by two framework enhancements (automatic plan completion detection and a multi-task LSTM). The paper also presents three narrative, interpretive accounts of individual students' planning trajectories derived from trace data. The study was not pre-registered.

Evidence: "We extracted features from their planning tool use and connected them to several SRL processes and problem-solving outcomes… we also constructed a student plan recognition framework aimed at predicting students' goals and planned action sequences… We evaluated these tasks using six machine learning models." "These scenarios were derived from gameplay alone, using the low-level actions shown in the trace data, with our additional interpretations to connect the actions to SRL processes."
Confidence: high

## Population and Data
144 eighth-grade students (Mean Age = 13.2; 60% female, 40% male) playing CRYSTAL ISLAND, a game-based learning environment teaching middle-school microbiology, during asynchronous remote learning in the 2020 school year. Gameplay time across all students averaged 94.7 minutes (SD = 47.7). Data consist of fine-grained trace logs of interactions with every major game feature and with the planning support tool, yielding 385 event sequences (11,550 cumulative sequences after preprocessing) and 489 student-created plans. One student was excluded from the analyses as an outlier.

Evidence: "This work uses data collected from 144 eighth grade students (Mean Age = 13.2; 60% female, 40% male) during asynchronous remote learning in the 2020 school year."
Confidence: high

## Findings
(1) 37 students (26%) never opened the planning tool; students who planned averaged significantly longer gameplay than those who did not (94.52 min vs. 24.03 min, Wilcoxon p < .001). The 106 students who planned averaged 3.37 planning tool opens (SD = 2.15), 4.61 plans created (SD = 3.36), and 0.66 completed plans (SD = 0.92); 63.03% of the 357 recorded interactions were voluntary, and planning instances without modification averaged 19.09% of interactions per student. The most frequent goal category was "gather information" (40%). These results did not match the authors' hypothesis of consistent use and consistent plan completion. (2) A Fisher exact test showed a significant relationship between planning and solving the mystery (p < .0001). Gameplay duration alone was not a significant predictor (p = .08). In a multiple logistic regression (R² = 0.098, p = .006), total planning tool interactions positively predicted solving the mystery (OR = 1.528, p = .002) while duration of planning tool use was negatively associated with it (OR = 0.995, p = .024). (3) For goal recognition, five of six machine learning models improved on the macro-averaged majority baseline (0.15), with LSTM best (F = 0.42); RF did not improve on baseline and overfit the majority category. For planned action sequence recognition, all six models improved on the baseline (0.14), with naive Bayes best (F = 0.43). The enhanced multi-task LSTM with automatic plan completion detection reached F = 0.45 for goal recognition and F = 0.43 for action sequence recognition.

Evidence: "Results of the multiple logistic regression… indicate that the model as a whole was statistically significant (R2 = 0.098, p = .006)… the odds ratio for total planning tool interactions was 1.528 indicating that as the number of planning tool interactions increases so does the likelihood of the mystery being solved." "Overall, five out of the six models improved on the macro-averaged majority baseline."
Confidence: high

## Implications
The authors argue that a planning support tool embedded in a game-based learning environment can help students externalize goals and plans and thereby engage in SRL, and that trace data from such tools can drive real-time adaptive scaffolding and teacher-facing dashboards. They stress that planning is interdependent with other SRL processes, that SRL theory does not distinguish between being able to plan and being able to externalize a plan, and that their gameplay-outcome measure is only a proxy for planning quality. Recommended future work includes implementing planning tools in other game-based environments, developing theory-driven approaches to evaluating student plans, exploring generative AI and intelligent agents for personalized scaffolding, and collecting multimodal data to validate the identification of SRL processes.

Evidence: "we believe including a planning tool within CRYSTAL ISLAND, or any game-based learning environment, has the potential to enhance students' self-regulatory skills by allowing them to externalize their plans during game-based learning."
Confidence: high

# Summary

Goslen et al. (2025) examine how middle school students engage with a planning support tool embedded in CRYSTAL ISLAND, a narrative game-based learning environment designed to teach microbiology, and ask whether trace data from students' planning activities can support data-driven plan recognition models for adaptive scaffolding.

The study draws on data from 144 eighth-grade students (60% female, mean age 13.2) collected during asynchronous remote learning in 2020. CRYSTAL ISLAND is a first-person game in which students act as infectious disease investigators solving an outbreak mystery on a remote island research station. The planning support tool, grounded in Winne and Hadwin's COPES model of self-regulated learning, uses a block-based drag-and-drop interface that lets students assemble two-layer plan structures from 20 possible goal blocks and 55 possible action blocks. Students are prompted to open the tool when they reach narrative milestones and every thirty minutes, but prompts are not enforced, and students may also open the tool voluntarily.

The paper addresses three research questions. First, on how students used the tool, 37 students (26%) never opened it; the remaining 106 averaged 3.37 planning tool opens, created 4.61 plans, and completed only 0.66 plans on average. Voluntary use comprised 63% of all recorded planning interactions, which the authors read as evidence that students were not solely reliant on system prompts. Planning instances without modification—which the authors interpret as a possible sign of metacognitive monitoring or reflection—accounted for roughly 19% of interactions per student. The most common goal category was "gather information" (40%), containing orientation-oriented goals likely to occur early in gameplay. These patterns did not match the authors' hypothesis that students would use the tool consistently and complete most plans, leading them to call for better strategies for prompting continued planning. The paper also presents three interpretive narrative accounts of individual students' planning trajectories, used to illustrate how differently planning "looks" across students who opened the tool the same number of times.

Second, on the relationship between planning and problem-solving outcomes, a Fisher exact test showed a significant association between using the planning tool and solving the mystery (p < .0001). A logistic regression including pre-test score, gameplay duration, planning tool duration, and total planning tool interactions was statistically significant (R² = 0.098, p = .006). Total planning tool interactions positively predicted solving the mystery (OR = 1.528, p = .002), while duration of planning tool use was negatively associated with it (p = .024), which the authors take to suggest a limit beyond which planning time becomes unproductive. Gameplay duration alone was not a significant predictor, and the authors interpret this as further indication that engagement with the planning tool, rather than time on task, is what mattered. These are correlational results from a single site; the design includes no control condition.

Third, on plan recognition, the authors built a framework using students' in-game event sequences as input and their planning tool interactions as labels for two multi-label tasks: goal recognition across five goal categories, and planned action sequence recognition across four clusters derived from word embeddings and k-means. Six machine learning models were evaluated with macro-average F-measure. For goal recognition, five of six models improved on the majority baseline (0.15), with the LSTM best overall (F = 0.42); random forest failed to improve on baseline and overfit the dominant "gather information" category. For action sequence recognition, all models improved on the baseline (0.14), with naive Bayes best (F = 0.43), though the authors caution that this model often predicted all four classes at once, which may have inflated its results. Two enhancements—automatic detection of plan completion, which removed 77 stale goals and 58 stale planned action sequences from the label set, and a multi-task LSTM architecture—raised goal recognition to F = 0.45 and action sequence recognition to F = 0.43.

In discussion, the authors distinguish process data (gameplay and planning behaviors) from product data (pre- and post-test scores), and note that learning gain was excluded from analysis because too few students completed the post-test; they therefore make no claim about content learning outcomes. They argue that planning is most effective when accompanied by other SRL processes such as monitoring and reflection, and that the tool functions both as a teaching instrument and as a research instrument. Acknowledged limitations include wide variance in tool use, label imbalance across goal categories, reliance on students' own plans as ground truth, prediction at the level of goal and action categories rather than specific subgoals, and an inability to distinguish students who cannot plan from students who can plan but cannot externalize plans. Future directions include deploying planning tools in other game-based environments, developing theory-driven plan evaluation, using generative AI and intelligent agents for personalized scaffolding, and collecting multimodal data.

The study is situated in a classroom and remote-learning context, not a library; it is relevant to games-based library services only indirectly, as evidence about how embedded scaffolding and gameplay trace data can support learning processes in digital games.

# Subjective Metadata

Coded_By: qwen4-35b-a3b-w4a16 / joshua / claude-opus-5
Version: 1.2

## Source_Type
Value: peer_reviewed_journal_article
Confidence: high
Evidence: Accepted manuscript version of an article in *Journal of Educational Psychology*, DOI 10.1037/edu0000901; APA copyright notice and "final version of record" language; full scholarly apparatus (abstract, methods, results, discussion, references).
Reason_For: Published in a scholarly peer-reviewed APA journal and follows standard research-article conventions.
Reason_Against: The file is the author manuscript rather than the version of record, but this does not change the source type.

## Evidence_Type
Value:
- empirical_study
Confidence: high
Evidence: "This work uses data collected from 144 eighth grade students… during asynchronous remote learning in the 2020 school year." Original trace data are collected and analyzed statistically and with machine learning models.
Reason_For: The article reports original data collection from 144 students, inferential statistics (Fisher exact test, Wilcoxon rank sum, logistic regression), and model evaluation on primary trace data.
Reason_Against: none

## Primary_Methodology
Value: mixed_methods
Confidence: medium
Evidence: Quantitative analyses include descriptive statistics, Wilcoxon rank sum, Fisher exact test, logistic regression, and six supervised machine learning models. Alongside these, the paper presents three interpretive narrative accounts of individual students' planning: "These scenarios were derived from gameplay alone, using the low-level actions shown in the trace data, with our additional interpretations to connect the actions to SRL processes."
Reason_For: The study deliberately combines quantitative trace-data modeling with qualitative interpretive case narratives of individual students' planning trajectories within a single design.
Reason_Against: The authors never describe the work as mixed methods; the dominant strand is quantitative, and the qualitative element is illustrative rather than a systematically analyzed data corpus. A reading of this as a predominantly quantitative study with no clean schema match is also defensible, which is why confidence is medium rather than high.

## Library_Context
Value: non_library_context
Confidence: high
Evidence: The study takes place during "asynchronous remote learning in the 2020 school year" with middle school students; no library or cultural heritage setting is mentioned anywhere in the source.
Reason_For: The research is conducted in a K–12 educational/remote-learning context, not in a library.
Reason_Against: none

## Game_Format
Value:
- digital_game
Confidence: high
Evidence: "CRYSTAL ISLAND is a first-person game where students take on the role of an infectious disease investigator who must solve the mystery of a disease outbreak on a remote island research station."
Reason_For: CRYSTAL ISLAND is explicitly a screen-based first-person digital game.
Reason_Against: none

## Service_Area
Value:
- learning_and_literacy
Confidence: medium
Evidence: The planning tool is described as a scaffold for self-regulated learning within a game designed "to teach microbiology concepts to middle school students," with the stated aim of "fostering SRL… and science learning."
Reason_For: The article's focus is on using a digital game and an embedded tool to support learning—science content and self-regulated learning skills—which is the closest available match.
Reason_Against: The article describes no library service at all; Service_Area has no "not_applicable" value, so this label records topical proximity rather than an actual service. See Productive Incongruences.

## Audience
Value: students
Confidence: high
Evidence: "144 eighth grade students (Mean Age = 13.2; 60% female, 40% male) during asynchronous remote learning in the 2020 school year."
Reason_For: Participants are learners in a formal educational setting, matching the schema definition of "students."
Reason_Against: Participants are uniformly 13–15 years old, so "teens" would also be partly defensible; the formal-schooling framing favors "students."

## Intended_Outcome
Value: learning_and_literacy
Confidence: high
Evidence: "we believe including a planning tool within CRYSTAL ISLAND, or any game-based learning environment, has the potential to enhance students' self-regulatory skills by allowing them to externalize their plans during game-based learning."
Reason_For: The intervention's stated purpose is to support learning processes—self-regulated learning, planning, and problem solving—during science learning.
Reason_Against: none

## Evidence_Confidence
Value: promising_evidence
Confidence: high
Evidence: N = 144 with inferential statistics (Fisher exact test, Wilcoxon rank sum, multiple logistic regression controlling for pre-test) and cross-validated model evaluation; but no control or comparison condition, correlational outcome analysis, learning gain excluded for lack of post-test data, acknowledged label imbalance, and the authors' own caution that gameplay outcome is "a proxy for planning."
Reason_For: Reasonable sample and defensible statistics support a plausible relationship between planning tool use and problem-solving success, but the single-site, non-experimental design means the outcome requires confirmation with stronger methods.
Reason_Against: The sample size and analytic rigor are above typical "promising" work; however, the absence of any comparison condition and the authors' explicit interpretive caveats rule out demonstrated_outcome.

## Service_Conditions_Addressed
Value:
- evaluation_or_reflection
Confidence: medium
Evidence: The paper assesses whether intended planning behaviors actually occurred and whether they related to outcomes ("We performed several statistical analyses to examine the relationship between students' planning activities and their problem-solving outcomes"), and recommends further assessment: "Additional work could be done to identify how productive these planning behaviors were."
Reason_For: The article both performs and recommends assessment of whether the intended learning processes occurred rather than assuming engagement implies benefit.
Reason_Against: The schema's service conditions are framed around library service delivery; here the "evaluation" is academic research assessment of an instructional tool. The article's discussion of support mechanisms concerns automated prompts, pedagogical agents, and teacher dashboards rather than skilled human facilitation, so skilled_facilitation_required was not retained (see Productive Incongruences).

## Conceptual_Theme
Value:
- educational_psychology
Confidence: high
Evidence: The work is grounded in self-regulated learning theory, specifically "Winne and Hadwin's COPES model of SRL (1998, 2008)," and draws on learning-science constructs including metacognitive monitoring, motivation (Pintrich; Schunk & Zimmerman), and cognitive load (Wang & Lajoie, 2023).
Reason_For: The entire conceptual frame is learning science and educational psychology applied to game-based learning.
Reason_Against: none. The source does not foreground information behavior, participatory culture, or game literacy traditions, so a second theme is not warranted.

## Coding_Confidence
Value: medium

# Potential Contributions to Review

## Games for Learning, Health and Well Being
Contribution_Text: Goslen et al. (2025) offer quantitative evidence from a classroom-deployed game-based learning environment (CRYSTAL ISLAND) that an embedded planning support tool is associated with better in-game problem solving. Among 144 eighth graders, students who used the tool played substantially longer and were significantly more likely to solve the game's mystery (Fisher exact p < .0001; total planning tool interactions OR = 1.528, p = .002), while gameplay duration alone did not predict success. Longer time spent inside the planning tool was negatively associated with success, which the authors read as suggesting a ceiling on productive planning time. The study also shows that gameplay trace logs alone can support real-time recognition of students' goals and plans: five of six models beat the majority baseline for goal recognition and all six did for planned action recognition, with a multi-task LSTM reaching F = 0.45. Two cautions matter for this review: the design is correlational and single-site with no control condition, and content learning gain was excluded for lack of post-test data, so no claim about learning outcomes is made. The setting is a school and remote-learning context rather than a library, so the contribution is to the review's understanding of how scaffolding design and process-level data can shape outcomes in digital game-based learning—an argument libraries might draw on when designing facilitated or instrumented game programming, not direct evidence about library services.

## Productive Incongruences
The article is situated entirely outside library and cultural heritage settings, so several service-oriented schema fields fit only by analogy. Service_Area has no "not_applicable" value, so learning_and_literacy was retained to record topical proximity rather than an actual library service. Service_Conditions_Addressed was reduced on audit from two values to one: skilled_facilitation_required was removed because the support mechanisms the article discusses are automated (milestone-triggered prompts, pedagogical agents, plan recognition models, teacher dashboards) rather than the trained human facilitation the schema describes; this automated-scaffolding condition is a genuine prerequisite the schema does not capture, though no "other" value was assigned. Conceptual_Theme was also reduced on audit: "multiple_themes" was removed as redundant and unsupported, since the source's grounding is wholly in self-regulated learning theory and educational psychology, with no substantive engagement with information behavior, participatory culture, or game literacy traditions. Finally, the Primary_Methodology value of mixed_methods is a close but imperfect fit: the study is predominantly quantitative, and its qualitative component consists of three illustrative interpretive narratives rather than a systematically analyzed qualitative dataset.

# Audit Provenance

Audited: yes
Audited_By: claude-opus-5
Audit_Action: revised classifications; revised summary and extraction
Audit_Notes: Source text verified as readable prose (full accepted manuscript). Corrected a factual error in Structured Extraction / Findings: the article reports that five of six models (not all six) beat the majority baseline for goal recognition, with RF failing and overfitting the majority class; also added the negative direction of the planning-duration coefficient and the non-significance of gameplay duration alone (p = .08). Verified all reported figures against source (N = 144; 26% non-planners; 94.52 vs. 24.03 min; 3.37 opens; 4.61 plans; 0.66 completed; 63.03% voluntary; 19.09% unmodified; 40% gather information; OR 1.528, p = .002; p = .024; R² = 0.098, p = .006; F = 0.42/0.43/0.45; baselines 0.15/0.14; 77 goals and 58 action sequences removed). Removed an unsupported summary claim that planning tool use "did not predict content learning gains" — learning gain was excluded from analysis for insufficient post-test data, so no such finding exists. Softened "drove success" to the authors' own correlational interpretation. Added the single-site, no-control caveat and the three qualitative planning scenarios, which the original extraction omitted. Recoded Conceptual_Theme from [educational_psychology, multiple_themes] -> [educational_psychology], dropping an internally redundant value whose supporting evidence (information behavior, participatory culture) is not present in the source. Recoded Service_Conditions_Addressed from [skilled_facilitation_required, evaluation_or_reflection] -> [evaluation_or_reflection], since the article's scaffolding is automated rather than human-facilitated. Reformatted Primary_Methodology to a single value per template and lowered its confidence high -> medium, replacing the Reason_For, which had misapplied the schema by treating two quantitative strands as "mixed methods"; the defensible basis is the qualitative interpretive case narratives. Service_Area confidence held at medium with the non-library mismatch documented. Confirmed Source_Type, Evidence_Type, Library_Context, Game_Format, Audience, Intended_Outcome, and Evidence_Confidence. Contribution target verified as an exact manuscript heading; contribution text corrected for the model-count error and qualified for correlational design and non-library setting. Objective Metadata left unchanged (note: the manuscript carries a 2024 APA copyright line while the record is cited as 2025; insufficient information in source to resolve, so Year retained).
Sampled_For_Quality: no
