# Katz, A., Gerhardt, M., & Soledad, M. (2024). Using generative text models to create qualitative codebooks for student evaluations of teaching. arXiv:2403.11984.

# Objective Metadata

Citation_Key: katz2024
Year: 2024
Zotero_Item_Key: SERKPH4I
Better_BibTeX_Citation_Key: 
Attachment_Key: 8KQAYQ9U

# Structured Extraction

## Purpose
The article aims to demonstrate a novel method for inductive qualitative thematic analysis using natural language processing (NLP) and large language models (LLMs), specifically to generate a codebook from student evaluations of teaching (SETs). The authors seek to show that their "Extract, Embed, Cluster, and Summarize" (EECS) workflow can replicate and extend traditional human-generated codebooks at scale, using open-source tools deployed locally so that data need not be sent to third-party providers.

Evidence: "In this paper, we aim to demonstrate the development and utilization of an NLP-based method for inductive qualitative data analysis. We demonstrate this method on a set of 5,000 student evaluations of teaching (SETs) containing student feedback for instructors."
Confidence: high

## Method
The authors developed and applied a multi-step workflow called EECS (Extract, Embed, Cluster, and Summarize). The method uses a lightweight generative text model (the dolphin fine-tuned version of Mistral-7b) for idea extraction, the UAE-Angle embedding model for 1,024-dimensional vector representation, HDBSCAN for clustering, cosine similarity to select a representative per cluster, and a generative text model within a retrieval-augmented generation (RAG) pipeline for cluster summarization and codebook simplification. All tools are open-source and run locally. The workflow was validated by comparing its output to a previously completed human thematic analysis of a subset of the same dataset.

Evidence: "The goal of the extract, embed, cluster, and summarize (EECS) workflow presented here is to provide an easy-to-use and effective way to extract information from a large corpus of documents and distill it into a collection of themes."
Confidence: high

## Population and Data
The corpus consisted of a random sample of 5,000 student evaluations of teaching (SETs) from introductory courses in the College of Engineering and College of Science at a large, research-focused university. After preprocessing and screening out short responses, 4,672 unique original comments remained. A subset of these SETs had previously been manually coded in prior studies (Soledad et al.), yielding 39 human-generated codes organized under the Academic Plan Model (APM) framework.

Evidence: "For demonstration purposes here we use a relatively small corpus of 5,000 SETs" and "After pre-processing and screening short responses from our random sample of 5,000 responses, we ended up with 4,672 unique original comments."
Confidence: high

## Findings
The EECS workflow extracted 12,046 ideas from the 4,672 SETs (mean 3.3, median 3 ideas per comment), clustered them into 272 clusters, and generated an initial codebook of 232 codes, which the simplification step reduced to 159 codes. In the comparison section, the authors report that the method "generated 80 distinct codes," of which five were excluded for ambiguity or vagueness, yielding 75 usable codes; the article does not explain how this 80-code figure relates to the 159-code simplified codebook. Mapped onto the APM, the 75 usable codes covered six categories (6 Adjustments, 5 Assessments, 22 Faculty characteristics, 25 Instructional processes, 15 Instructional resources, 2 Content and Sequence), whereas the 39 human codes covered only five, omitting Content and Sequence. The authors report substantial overlap between human and model-generated codes within categories and a similar distributional trend, and attribute the additional granularity to the larger volume of data analyzed.

Evidence: "Our EECS method generated 80 distinct codes. Five were excluded due to ambiguity or vagueness, yielding 75 usable codes" and "there is substantial overlap between the original codes and model-generated codes within each category, indicating that the model effectively captures analogous themes, terms, and characteristics."
Confidence: high

## Implications
The authors conclude that the EECS workflow can efficiently replicate and extend traditional inductive thematic analysis at scale, enabling researchers to analyze large corpora of qualitative data without the typical time and labor costs. They suggest the method is scalable beyond SETs to other document types such as student essays, interview transcripts, research articles, and administrative records. They emphasize that human oversight remains indispensable for validating code quality, relevance, and saturation, and for designing context-specific prompts. They also note limitations including code granularity, dependence on the models employed, context-dependent interpretation of codes, and uncertainty about superiority over alternative approaches.

Evidence: "We believe that this method has the potential to be useful for analyzing SETs and other types of student writing in teaching and research settings. We also believe that this method has the potential to be useful for analyzing other types of documents, such as student essays, research articles, and administrative records."
Confidence: high

# Summary

Katz, Gerhardt, and Soledad (2024) present a novel methodology for conducting inductive qualitative thematic analysis using natural language processing (NLP) and large language models (LLMs). Their approach, called the "Extract, Embed, Cluster, and Summarize" (EECS) workflow, is designed to generate a qualitative codebook from large corpora of text data—specifically student evaluations of teaching (SETs)—while approximating the outcomes of traditional human coding at a fraction of the time and resource cost. The method is built entirely on open-source tools deployed locally, avoiding the data-privacy concerns the authors associate with proprietary models such as OpenAI's GPT or Google's Gemini.

The motivation for this work stems from the challenge of analyzing large volumes of qualitative feedback. SETs are important sources of information for educators and administrators, but their open-ended responses are difficult to analyze systematically, especially in high-enrollment courses or across multi-year administrative records. Traditional qualitative tools such as MAXQDA and NVivo carry costs and demand extensive researcher hours, and the authors note that the relationship between data size and researcher time is nonlinear. As a result, the qualitative portion of SET data is often underutilized, creating a disconnect between how SETs are used institutionally and why students participate. The authors argue that NLP and LLMs offer a pathway past this bottleneck, noting that prior work has applied LLMs mainly to *deductive* coding, leaving inductive codebook generation largely unexplored.

The EECS workflow proceeds in several stages. First, a lightweight generative text model (the dolphin fine-tuned version of Mistral-7b) extracts discrete ideas from each SET response, standardizing varied language into simpler, analyzable units. Second, these extracted ideas are embedded into a high-dimensional vector space using the UAE-Angle embedding model, representing each idea as a 1,024-dimensional vector grounded in distributional semantics, so that semantically similar phrases sit close together even when they share no words. Third, the embedded ideas are clustered using HDBSCAN with conservative parameters chosen to produce many small clusters. Fourth, a single representative idea is selected from each cluster via cosine similarity against a concatenated cluster embedding, and these representatives are passed sequentially to a generative model within a retrieval-augmented generation (RAG) pipeline that supplies the top *k* existing codes and asks whether a new code is warranted; the model returns a label, definition, and example. Finally, the codebook is simplified in two steps that check for redundancy against existing codes and for whether each code is sufficiently specific and clear.

The authors applied this workflow to a random sample of 5,000 SETs from introductory engineering and science courses at a large public research university. After preprocessing, 4,672 unique comments yielded 12,046 extracted ideas (mean 3.3 per comment), which were clustered into 272 groups and distilled into an initial codebook of 232 codes; simplification reduced this to 159 codes. In the comparison section, the paper reports 80 distinct EECS codes, five of which were discarded for ambiguity or vagueness, leaving 75 usable codes—though the article does not explain how that figure relates to the 159-code simplified codebook.

To validate the method, the authors compared the EECS codebook to a previously completed human thematic analysis of a subset of the same data, which had produced 39 codes aligned with the Academic Plan Model (APM). Mapped onto the APM's elements, the model's codes showed substantial overlap with the human codes within each category and a broadly similar distribution, with the model's codes categorized independently and cross-checked by the researcher who had conducted the original coding. The EECS method also produced codes in a category the manual analysis had not surfaced—Content and Sequence—which the authors attribute to the much larger volume of SETs analyzed (over 4,500 versus a few hundred).

The discussion compares EECS to topic modeling approaches such as LDA and BERTopic, arguing that EECS relies more on semantics than syntax and generates coherent labels with definitions rather than leaving researchers to interpret lists of frequent words, while conceding that topic models train faster and offer established metrics for choosing the number of topics. The authors also stress a "humans-in-the-loop" stance: researchers must assess code quality and utility, judge saturation, and design context-specific prompts, since the workflow is agnostic about how codes will be used and can generate invalid or vague codes. Acknowledged limitations include code granularity and consolidation, dependence on the specific models used, context-dependent interpretation of codes, and uncertainty about whether the method outperforms alternative pipelines.

The implications are addressed to researchers working with large volumes of qualitative text in education and beyond; the authors argue the workflow generalizes to student essays, interview transcripts, research articles, and administrative records. For the purposes of this review it should be noted that the article contains no discussion of games, play, gamification, libraries, or library services; its relevance to games-based library services is therefore limited to the possibility that its qualitative-coding methodology could be borrowed by researchers in other fields.

# Subjective Metadata

Coded_By: qwen4-35b-a3b-w4a16 / joshua / claude-opus-5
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
Audited_By: claude-opus-5
Audit_Action: revised classifications, revised summary
Audit_Notes: Audited for low/medium-confidence fields against the full source text. Confirmed: Source_Type (unpublished_document — arXiv preprint), Evidence_Type, Library_Context, Audience, Intended_Outcome, Service_Conditions_Addressed, Conceptual_Theme, and the out-of-scope determination. Revised Primary_Methodology case_or_design_study -> content_analysis, since the article's actual empirical procedure is systematic theme-oriented analysis of a 4,672-document text corpus (confidence medium; schema has no instrument-development methodology value). Confirmed Evidence_Confidence as promising_evidence and clarified that the residual ambiguity is about the field's scope (methodological vs. service claims) rather than the strength of the evidence. Retained Game_Format (unspecified_game_format) and Service_Area (professional_capacity) as forced placeholders at low confidence and documented both under a new Productive Incongruences section, since neither field offers a not_applicable value. Raised Coding_Confidence low -> medium to reflect that the out-of-scope judgment itself is well supported even though two fields are inapplicable. Summary revised for factual precision: the 232 -> 159 simplification and the separately reported 80/75-code comparison figure are now distinguished, with a note that the source does not reconcile them; added the APM category breakdown, the literature-review framing (prior LLM work was deductive), the EECS/topic-model comparison, the humans-in-the-loop argument, and an explicit closing note that the article contains no games or library content. Structured Extraction Findings updated to match. Not flagged for human review; the source is unambiguously outside the GBLS domain.
Sampled_For_Quality: no
