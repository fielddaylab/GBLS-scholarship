The article aims to demonstrate a novel method for inductive qualitative thematic analysis using natural language processing (NLP) and large language models (LLMs), specifically to generate a codebook from student evaluations of teaching (SETs). The authors seek to show that their "Extract, Embed, Cluster, and Summarize" (EECS) workflow can replicate and extend traditional human-generated codebooks at scale, using open-source tools that avoid sending data to third-party providers.

Evidence: "In this paper, we aim to demonstrate the development and utilization of an NLP-based method for inductive qualitative data analysis. We demonstrate this method on a set of 5,000 student evaluations of teaching (SETs) containing student feedback for instructors."
Confidence: high

The authors developed and applied a multi-step workflow called EECS (Extract, Embed, Cluster, and Summarize). The method uses a lightweight generative text model (dolphin fine-tuned Mistral-7b) for information extraction, the UAE-Angle embedding model for vector representation, HDBSCAN for clustering, and generative text models with retrieval-augmented generation (RAG) for summarization and codebook simplification. All tools are open-source and run locally. The workflow was validated by comparing its output to a previously completed human thematic analysis of a subset of the same dataset.

Evidence: "The goal of the extract, embed, cluster, and summarize (EECS) workflow presented here is to provide an easy-to-use and effective way to extract information from a large corpus of documents and distill it into a collection of themes."
Confidence: high

The corpus consisted of 5,000 student evaluations of teaching (SETs) from introductory courses in the College of Engineering and College of Science at a large, research-focused public university. After preprocessing, 4,672 unique original comments remained. A subset of these SETs had previously been manually coded in prior studies, yielding 39 human-generated codes organized under the Academic Plan Model (APM) framework.

Evidence: "For demonstration purposes here we use a relatively small corpus of 5,000 SETs" and "After pre-processing and screening short responses from our random sample of 5,000 responses, we ended up with 4,672 unique original comments."
Confidence: high

The EECS workflow extracted 12,046 ideas from the 4,672 SETs, clustered them into 272 clusters, and generated a codebook of 232 codes, which was simplified to 159 codes. After further filtering, 80 distinct codes were produced, of which 75 were usable. When compared to the 39 human-generated codes categorized under the APM, the EECS method mirrored similar distribution trends across categories and identified substantial overlap. Notably, the EECS method identified codes in a category (Content and Sequence) not found in the manual coding. Five EECS codes were discarded for ambiguity.

Evidence: "Our EECS method generated 80 distinct codes. Five were excluded due to ambiguity or vagueness, yielding 75 usable codes" and "there is substantial overlap between the original codes and model-generated codes within each category, indicating that the model effectively captures analogous themes, terms, and characteristics."
Confidence: high

The authors conclude that the EECS workflow can efficiently replicate and extend traditional inductive thematic analysis at scale, enabling researchers to analyze large corpora of qualitative data without the typical time and labor costs. They suggest the method is scalable beyond SETs to other document types such as student essays, research articles, and administrative records. They emphasize that human oversight remains essential for validating code quality, relevance, and saturation. They also note limitations including granularity challenges, model dependency, and context sensitivity.

Evidence: "We believe that this method has the potential to be useful for analyzing SETs and other types of student writing in teaching and research settings. We also believe that this method has the potential to be useful for analyzing other types of documents, such as student essays, research articles, and administrative records."
Confidence: high

# Summary

Katz, Gerhardt, and Soledad (2024) present a novel methodology for conducting inductive qualitative thematic analysis using natural language processing (NLP) and large language models (LLMs). Their approach, called the "Extract, Embed, Cluster, and Summarize" (EECS) workflow, is designed to generate a qualitative codebook from large corpora of text data—specifically student evaluations of teaching (SETs)—while replicating the outcomes of traditional human coding at a fraction of the time and resource cost. The method is built entirely on open-source tools deployed locally, avoiding the privacy concerns associated with proprietary models like GPT or Gemini.

The motivation for this work stems from the well-known challenge of analyzing large volumes of qualitative feedback. SETs are important sources of information for educators and administrators, but their open-ended responses are notoriously difficult to analyze systematically, especially in large-enrollment courses or across multi-year datasets. Traditional qualitative tools like MAXQDA and NVivo require significant researcher time and investment, and the relationship between data volume and analysis time is nonlinear. The authors argue that NLP and LLMs offer a pathway to address this bottleneck.

The EECS workflow proceeds in five stages. First, a lightweight generative text model (the dolphin fine-tuned version of Mistral-7b) extracts discrete ideas from each SET response, standardizing varied language into simpler, analyzable units. Second, these extracted ideas are embedded into a high-dimensional vector space using the UAE-Angle embedding model, which represents each idea as a 1,024-dimensional vector based on distributional semantics—meaning semantically similar phrases are positioned close together even if they share no words. Third, the embedded ideas are clustered using HDBSCAN, a hierarchical density-based clustering algorithm, with conservative parameters to produce many small clusters. Fourth, a representative idea is selected from each cluster via cosine similarity, and these representatives are sequentially processed by a generative model using a retrieval-augmented generation (RAG) pipeline to produce codebook entries with labels, definitions, and examples. Finally, the codebook is simplified through a two-step process that checks for redundancy and code clarity.

The authors applied this workflow to a corpus of 5,000 SETs from introductory engineering and science courses at a large public research university. After preprocessing, 4,672 unique comments yielded 12,046 extracted ideas, which were clustered into 272 groups and distilled into an initial codebook of 232 codes. Simplification reduced this to 159 codes, and further filtering produced 80 distinct codes (75 usable after removing ambiguous entries).

To validate the method, the authors compared the EECS-generated codebook to a previously completed human thematic analysis of a subset of the same data, which had produced 39 codes organized under the Academic Plan Model (APM) framework. The comparison revealed substantial overlap between human and model-generated codes within each APM category. The EECS method also identified codes in a category—Content and Sequence—that the manual analysis had not detected, which the authors attribute to the larger volume of data processed. The distribution of codes across categories mirrored the trends found in the manual analysis.

The authors discuss several advantages of their approach over alternative methods like topic modeling (e.g., LDA), noting that EECS relies more on semantic meaning than word frequency and generates coherent labels with definitions rather than requiring researchers to interpret word lists. They also emphasize the importance of human oversight: researchers must actively participate in assessing code quality, relevance, and saturation, and must design context-appropriate prompts.

Limitations acknowledged include challenges with code granularity (semantically similar codes that could be consolidated), dependence on model quality, context sensitivity of code interpretation, and uncertainty about whether the method outperforms all alternatives. The authors suggest future work on programmatic consolidation of similar codes, exploration of longer texts, and adaptation to domain-specific fine-tuned models.

The implications are significant for any field requiring analysis of large volumes of qualitative text. While the article focuses on SETs in engineering education, the authors argue the workflow is generalizable to student essays, interview transcripts, research articles, and administrative records. The method's use of open-source, locally deployed tools makes it accessible and privacy-preserving for researchers who cannot or prefer not to send data to third-party services.

# Subjective Metadata

Coded_By: qwen4-35b-a3b-w4a16 / joshua
Version: 1.0