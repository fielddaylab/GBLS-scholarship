# Katz, A., Gerhardt, M., & Soledad, M. (2024). Using generative text models to create qualitative codebooks for student evaluations of teaching. arXiv:2403.11984.

# Objective Metadata

Citation_Key: katz2024
Year: 2024
Zotero_Item_Key: SERKPH4I
Better_BibTeX_Citation_Key: 
Attachment_Key: 8KQAYQ9U
Source_Genre: research_study

# Structured Extraction

## Purpose
The purpose of this study is to demonstrate a novel method for analyzing student evaluations of teaching (SETs) using natural language processing (NLP) and large language models (LLMs). The method aims to extract, embed, cluster, and summarize SETs to identify prevalent themes and concepts, thereby generating a codebook for qualitative analysis. This approach is intended to be scalable, efficient, and secure, using open-source models to avoid reliance on proprietary systems.
Evidence: "In this paper, we aim to demonstrate the development and utilization of an NLP-based method for inductive qualitative data analysis."
Confidence: high

## Method
The method involves a workflow called extract, embed, cluster, and summarize (EECS). This workflow begins with extracting ideas from the original texts, embedding these ideas into a high-dimensional vector space, clustering similar ideas, and summarizing the clusters to create a codebook. The extraction step uses a lightweight generative text model with a specific prompt. The embedding step uses a pre-trained text embedding model to represent ideas as vectors. Clustering is performed using the HDBSCAN algorithm, and summarization involves a generative text model with instructions to create labels, definitions, and examples for the codebook.
Evidence: "The workflow begins with the extraction of ideas from the original documents. The extracted ideas are embedded into a vector space. The embedded ideas are then clustered into groups of similar ideas. Next, those clusters are summarized to create a codebook..."
Confidence: high

## Population and Data
The study applied the EECS workflow to a corpus of 5,000 SETs from a large public university. These SETs contained student feedback for instructors. The data were pre-processed to remove short responses, resulting in 4,672 unique original comments. The method was also compared to a previously completed traditional thematic analysis on a subset of the same dataset.
Evidence: "We demonstrate this method on a set of 5,000 student evaluations of teaching (SETs) containing student feedback for instructors."
Confidence: high

## Findings
The EECS workflow extracted 12,046 ideas from the 4,672 original SETs, which were then clustered into 272 clusters. Summarizing these clusters yielded a codebook with 232 codes. After simplification, the codebook was reduced to 159 codes. The method identified 75 usable codes, which were categorized into six main areas: Adjustments, Assessments, Faculty characteristics, Instructional processes, Instructional resources, and Content and Sequence. These findings were compared to a human-generated codebook, which had 39 codes, and showed that the EECS method identified more detailed and nuanced themes.
Evidence: "The initial coding revealed that the analyzed SETs corresponded with these APM elements [21]. However, the 39 human-generated codes fell into only four categories... Our EECS method generated 80 distinct codes."
Confidence: high

## Implications
The implications of this method for analyzing SETs and other types of student writing are significant. The method offers a scalable, efficient, and secure way to generate codebooks using open-source models, avoiding the need for proprietary systems. It also highlights the potential for NLP and LLMs to enhance qualitative data analysis by identifying more detailed and nuanced themes. However, the method requires human oversight to ensure the quality and relevance of the generated codes.
Evidence: "When combined with researcher oversight, there is significant potential for this approach to broaden the scope of qualitative data analysis."
Confidence: high

# Summary


Feedback is a critical aspect of improvement, particularly in educational settings where student evaluations of teaching (SETs) serve as important sources of insight for instructors and administrators. However, the sheer volume of SETs in large-scale contexts, such as high-enrollment courses or multi-year administrative records, makes manual analysis challenging and time-consuming. Traditional qualitative thematic analysis, while effective, often requires significant research investment and is subject to researcher subjectivity and positional bias. Recent advancements in natural language processing (NLP) and large language models (LLMs) offer promising solutions to these challenges by automating the process of extracting, embedding, clustering, and summarizing qualitative data.

In this study, we present a novel method for inductive qualitative data analysis using NLP and LLMs. The method, referred to as the extract, embed, cluster, and summarize (EECS) workflow, was demonstrated on a corpus of 5,000 SETs from a large public university. The workflow begins with extracting ideas from the original texts, which involves using a lightweight generative text model to disentangle complex ideas into simpler, discrete components. This step is intended to standardize the language and isolate individual ideas for further analysis.

Next, the extracted ideas are embedded into a high-dimensional vector space using a pre-trained text embedding model. This allows for mathematical comparisons of ideas using metrics such as cosine similarity, which helps identify semantically similar concepts. Clustering is then performed using the HDBSCAN algorithm, grouping similar ideas into clusters. The goal of this step is to reduce the information required to represent the SETs into a more manageable number of observations, on the order of 50-100 pieces of information.

Following clustering, the representative ideas from each cluster are summarized to create a codebook. This involves using a generative text model with specific prompts to generate labels, definitions, and examples for the codebook entries. The process includes a retrieval-augmented generation (RAG) pipeline, which aims to keep the codebook concise and avoid redundancy by referencing existing codes and determining whether new entries are necessary.

The final step in the EECS workflow involves simplifying the codebook to enhance its utility. This is done by evaluating the clarity and relevance of each code and potentially discarding or splitting codes that are redundant or insufficiently clear. The resulting codebook was then compared to a human-generated codebook from a previous study; the authors found that the EECS method identified more granular codes than the original codebook, including a category (Content and Sequence) not identified in manual coding.

The authors describe the implications of this method as promising. By leveraging NLP and LLMs, researchers may be able to analyze large volumes of qualitative data in a relatively short timeframe, generating codebooks that are actionable. The use of open-source models run locally is intended to keep the method accessible and data-secure, avoiding the data privacy concerns associated with proprietary systems that may use user data for training. However, the method still requires human oversight to ensure the quality and relevance of the generated codes, including identifying and rejecting codes that are vague, irrelevant, or misaligned with research objectives.

Overall, the authors suggest that NLP and LLMs have the potential to make qualitative data analysis more scalable and efficient. The EECS workflow is presented as a framework for generating codebooks that the authors believe could be applied to other types of qualitative data, including student essays, research articles, and administrative records, though they note it is an open question whether the workflow would be as effective in those settings. The authors identify future work on the method's applicability to longer texts and different contexts, as well as optimizing each step of the workflow.

# Subjective Metadata

Coded_By: class:gbls-summary (round3 genre-aware)
Version: 1.1

## Source_Type
Value: unpublished_document
Confidence: high
Evidence: "arXiv:2403.11984v1 [cs.CL] 18 Mar 2024" — preprint posted on arXiv with no journal or proceedings imprint.
Reason_For: An arXiv preprint is a working paper not yet formally published, which matches "working paper... or other unpublished material."
Reason_Against: The acknowledgements thank "the reviewers for their helpful comments," hinting the manuscript was also submitted somewhere for review, but no published venue is identified in the source text.

## Evidence_Type
Value:
- instrument_or_framework_development
Confidence: high
Evidence: "In this paper, we aim to demonstrate the development and utilization of an NLP-based method for inductive qualitative data analysis"; "we present a novel method for inductive thematic coding using a robust, iterative process that extracts, embeds, clusters, and summarizes qualitative data into a codebook."
Reason_For: The article's central contribution is a new methodological approach (the EECS workflow) for generating qualitative codebooks, which matches "creating, validating, or proposing... coding schemes... or methodological approaches."
Reason_Against: The demonstration involves analysis of a real 5,000-item corpus and a comparison against human coding, giving the work a secondary content_or_artifact_analysis character; however, the corpus analysis serves to validate the instrument rather than to answer a substantive research question.

## Primary_Methodology
Value: content_analysis
Confidence: medium
Evidence: "we first extracted 12,046 ideas from these 4,672 original SETs... We then clustered these 12,046 extracted pieces of information into 272 clusters. Summarizing the 272 clusters yielded a codebook with 232 codes"; "The process mimics the practice of codebook generation in traditional qualitative data analysis."
Reason_For: The empirical work the article actually performs is the systematic, theme-oriented analysis of a corpus of 4,672 text documents to produce categories and codes — a verbatim fit for content_analysis ("systematic analysis of texts, media, documents... to identify themes, patterns, categories, or meanings"), carried out computationally rather than by hand.
Reason_Against: The article could also be read as a design study of the EECS workflow itself (the prior coding of case_or_design_study) or as theoretical_or_conceptual methodological development; it was recoded to content_analysis because the schema's methodology list has no instrument-development option and the paper's actual procedure is corpus analysis in its real-world setting. Either way the field is marginal, since the article sits outside the GBLS domain.

## Library_Context
Value: non_library_context
Confidence: high
Evidence: Author affiliations are the "Department of Engineering Education, Virginia Tech"; the data are SETs from "introductory courses in the College of Engineering and College of Science at a large, research university." No library, archive, or museum setting appears anywhere in the text.
Reason_For: The research is situated entirely in an engineering education research context, i.e., a setting outside libraries and related cultural heritage institutions.
Reason_Against: None — the absence of any library context is unambiguous.

## Game_Format
Value:
- unspecified_game_format
Confidence: low
Evidence: Full-text review of the source finds no mention of games, play, players, gamification, or any game artifact; the subject matter is NLP, LLMs, and qualitative coding of student evaluations of teaching.
Reason_For: The schema offers no "not_applicable" option for Game_Format, so the least-specific available value is retained as a required placeholder.
Reason_Against: The value is a forced fit: unspecified_game_format is defined for sources that "discuss games or play without identifying a specific game format," and this source discusses neither. Recorded under Productive Incongruences.

## Service_Area
Value:
- professional_capacity
Confidence: low
Evidence: The nearest substantive connection is that EECS is positioned as an analysis and assessment tool for institutions holding large bodies of feedback — "A collection of SETs can also be useful to administrators as signals for courses or entire programs" — but the article never addresses library services or library staff.
Reason_For: Of the available values, professional_capacity ("assessment, planning, and needs assessment") is the only one with any conceivable application, since the workflow is an assessment-support method that an institution could in principle adopt.
Reason_Against: The schema has no "not_applicable" option for Service_Area, and no service area genuinely applies: the article describes no library service, program, collection, or staff development activity. This is a forced fit and is recorded under Productive Incongruences; it should not be counted as evidence about library professional capacity.

## Audience
Value: not_applicable
Confidence: high
Evidence: The article's addressees are researchers and methodologists ("we anticipate researchers can employ our approach to conduct meaningful qualitative analysis securely, efficiently, and expediently"); no program, service, or intervention audience is described.
Reason_For: The source is a methodological paper, not a description of a service or program with a target participant group.
Reason_Against: None — no service audience is identified.

## Intended_Outcome
Value: not_applicable
Confidence: high
Evidence: The stated goal is methodological — "to provide an easy-to-use and effective way to extract information from a large corpus of documents and distill it into a collection of themes" — not the delivery or assessment of a service.
Reason_For: No program, service, collection, or intervention outcome is described or assessed.
Reason_Against: None — the source does not describe service outcomes.

## Evidence_Confidence
Value: promising_evidence
Confidence: medium
Evidence: "the significant concordance between the method's codes and those manually derived indicates the model's proficiency in encapsulating the essence of the analyzed SETs"; the validation is a single-site qualitative comparison with one prior human codebook on a subset of the same data, with no statistical agreement measure, no alternative-method benchmark, and acknowledged limitations ("the efficacy of codebook generation heavily relies on the models employed").
Reason_For: The article does advance a testable outcome claim — that the workflow reproduces and extends human inductive coding — and supports it with a concrete but limited single-corpus comparison, matching "single-site study... plausible but requires confirmation with stronger methods."
Reason_Against: Because the article reports no *service* outcome at all, not_applicable is also defensible; promising_evidence is retained on the reading that the field describes the strength of whatever evidence claims the source makes, here methodological rather than service claims. Residual uncertainty concerns the scope of the field, not the strength of the evidence.

## Service_Conditions_Addressed
Value:
- not_applicable
Confidence: high
Evidence: The conditions the article discusses — human oversight, prompt design, model selection, computing resources — are prerequisites for its own research workflow ("while our methodology is largely automated and programmatic, human involvement is indispensable"), not for delivering a library service.
Reason_For: No library service implementation conditions are discussed, consistent with the absence of any library context.
Reason_Against: One could stretch "skilled_facilitation_required" to the paper's insistence on researcher expertise in the loop, but that concerns research practice rather than service facilitation, so not_applicable is the accurate code.

## Conceptual_Theme
Value:
- not_identified
Confidence: high
Evidence: The theoretical grounding cited is distributional semantics, transformer-based NLP, thematic analysis methodology, and the Academic Plan Model; none of the schema's conceptual traditions appear.
Reason_For: The article foregrounds computational-linguistic and educational-research frameworks that do not map onto any GBLS conceptual theme.
Reason_Against: None — no schema theme is engaged.

## Coding_Confidence
Value: medium — confidence that the source is out of scope for the GBLS review is high, but several GBLS-specific fields (Game_Format, Service_Area) have no applicable schema value and were filled with forced placeholders, so the label set as a whole should not be treated as substantive.

# Potential Contributions to Review

## Productive Incongruences
Two schema fields could not be coded honestly because they lack a "not_applicable" option. (1) **Game_Format**: the source contains no reference to games or play, yet a value is required; unspecified_game_format was retained as a placeholder even though its definition presupposes that games are discussed. (2) **Service_Area**: the source describes no library service of any kind; professional_capacity was retained as the least-wrong option on the grounds that the workflow is an assessment method, but this should not be read as evidence about library professional capacity. Both placeholders are artifacts of coding an out-of-scope source against a GBLS-specific lexicon. Adding a `not_applicable` value to Game_Format and Service_Area would prevent this class of false positive. No `other` values were assigned.

## Out of Scope
This article is out of scope for the Games-Based Library Services (GBLS) literature review. It presents an NLP/LLM methodology (the EECS workflow) for inductively generating qualitative codebooks from student evaluations of teaching, situated entirely within engineering education research and computational linguistics. Full-text verification against the source confirms no mention of games, play, gamification, libraries, archives, museums, library workers, or any of the conceptual frameworks that inform the GBLS review. Its only conceivable relevance is methodological — the EECS workflow is the kind of large-corpus qualitative-coding pipeline a reviewer might borrow as a research tool — and that is a matter of review method rather than review content. No manuscript section is an appropriate target, so no contribution blocks are recorded.

# Audit Provenance

Audited: yes
Audited_By: class:code.paid.advanced
Audit_Action: revised classifications, revised summary
Audit_Notes: Audited for low/medium-confidence fields against the full source text. Confirmed: Source_Type (unpublished_document — arXiv preprint), Evidence_Type, Library_Context, Audience, Intended_Outcome, Service_Conditions_Addressed, Conceptual_Theme, and the out-of-scope determination. Revised Primary_Methodology case_or_design_study -> content_analysis, since the article's actual empirical procedure is systematic theme-oriented analysis of a 4,672-document text corpus (confidence medium; schema has no instrument-development methodology value). Confirmed Evidence_Confidence as promising_evidence and clarified that the residual ambiguity is about the field's scope (methodological vs. service claims) rather than the strength of the evidence. Retained Game_Format (unspecified_game_format) and Service_Area (professional_capacity) as forced placeholders at low confidence and documented both under a new Productive Incongruences section, since neither field offers a not_applicable value. Raised Coding_Confidence low -> medium to reflect that the out-of-scope judgment itself is well supported even though two fields are inapplicable. Summary revised for factual precision: the 232 -> 159 simplification and the separately reported 80/75-code comparison figure are now distinguished, with a note that the source does not reconcile them; added the APM category breakdown, the literature-review framing (prior LLM work was deductive), the EECS/topic-model comparison, the humans-in-the-loop argument, and an explicit closing note that the article contains no games or library content. Structured Extraction Findings updated to match. Not flagged for human review; the source is unambiguously outside the GBLS domain.
Sampled_For_Quality: no
Audited_Round: round3
Audited_On: 2026-12-09
Audit_Verdict: repaired
Removed_Claims: 4
Downgraded_Attributions: 7
Forbidden_Sections: none
Audit_Note: The most significant problem was the closing paragraph's claim that the study 'demonstrates' the potential to 'transform' qualitative analysis and that the workflow 'can be applied' to essays and records, when the source only speculates about this and explicitly calls it an open question.
