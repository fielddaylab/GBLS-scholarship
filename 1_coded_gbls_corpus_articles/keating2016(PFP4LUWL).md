# Keating, S. A. (2016). Organizing Videogame Metadata In CollectiveAccess. iConference 2016.

# Objective Metadata

Citation_Key: keating2016
Year: 2016
Zotero_Item_Key: PFP4LUWL
Better_BibTeX_Citation_Key: 
Attachment_Key: 

# Structured Extraction

## Purpose
The article aims to evaluate whether CollectiveAccess (CA), an open-source collection management software, can adequately serve as a long-term solution for organizing complex metadata schemas specific to video games. Specifically, it investigates if off-the-shelf applications can represent specialized digital cultural heritage collections with complex attributes and how such software can be improved for these purposes.
Evidence: "Our major research questions included: a) Can off-the-shelf applications like CA be successfully used for representing specialized digital cultural heritage collections with complex attributes and relationships? b) How can such software be made to be more applicable to specialized digital cultural heritage collections?"
Confidence: high

## Method
The study employs a case study design. The author implemented the Video Game Metadata Schema (VGMS), created by the GAme MEtadata Research Group (GAMER) at the University of Washington, into CollectiveAccess. The evaluation criteria were derived from Lee et al. (2015) for metadata handling and from Norman (2013) and Bates (2011) for design and ease-of-use principles. The assessment focused on three specific dimensions: whether CA adequately analyzed and managed the special collection schema, whether the system was consistently modular, and whether it was highly reactive to user inputs.
Evidence: "As a case study, an assessment of how CA handles information was made... Norman (2013) and Bates (2011) criteria for design were used for evaluating CA’s ease of use... During CA’s evaluation we needed to know: a) Whether CA adequately analyzed and managed the special collection schema b) Whether CA was consistently modular c) Whether CA was highly reactive to user inputs"
Confidence: high

## Population and Data
The primary data artifact is the Video Game Metadata Schema (VGMS) developed by the GAMER group. The software environment under test is CollectiveAccess, specifically its backend engine (Providence) and front-end publishing tool (Pawtucket). There are no human participants or empirical user studies reported; the "population" consists of the metadata elements and their relational structures within the software system.
Evidence: "...a metadata schema created by the GAme MEtadata Research Group (GAMER)... was implemented in CollectiveAccess (CA)... as a case study."
Confidence: high

## Findings
The study found that while CA allows for trivial changes to element codes and labels, it presents significant limitations for long-term specialized use. Key findings include:
1. **Relationship Management:** CA struggles with non-hierarchical relationships. Top-level relationships are fixed at the outset and require code-level modifications to change, making it difficult to implement the GAMER group’s CORE standards which require flexible, semantic linking.
2. **Modularity:** While CA offers a modular interface for high-level functionalities, it lacks this modularity at lower levels where semantic linking is required. This inconsistency hinders administrative functionality.
3. **Reactivity:** The system was found to be insufficiently reactive to user inputs. Search mechanisms are obfuscated, leading to frustration even during known-item searches, particularly when using the Pawtucket front-end.
4. **Overall Suitability:** CA was deemed insufficient for the VGMS primarily due to its inability to connect relationships to one another at a granular level.
Evidence: "The lack of a system to handle relationships on a relationship to relationship level is ultimately what made CA insufficient... The system was ultimately deemed insufficient due to its inability to connect relationships to one another."
Confidence: high

## Implications
The author argues that for CA or similar systems to be viable for specialized digital cultural heritage collections, they require significant retooling. Specifically, a consistent, modular web-based UI is needed to manage interface changes and metadata elements more freely. The study implies that without improvements in modularity and relationship-level linking, open-source cataloging tools may not meet the complex needs of video game metadata management.
Evidence: "To resolve modularity issues, a consistent, modular web-based UI whose primary purpose is making changes to the interface overall would likely be helpful... Moving forward, were modularity to become a bigger part of CA in the future and relationship-level linking possible, CA could become a viable candidate..."
Confidence: high

# Summary


This poster presents a case study evaluating the suitability of CollectiveAccess (CA), an open-source collection management software, for organizing complex video game metadata. The research questions were whether off-the-shelf applications like CA can be successfully used for representing specialized digital cultural heritage collections with complex attributes and relationships, and how such software could be made more applicable to such collections. The study was conducted by implementing the Video Game Metadata Schema (VGMS), developed by the GAme MEtadata Research Group (GAMER) at the University of Washington, in CA.

The assessment followed Lee et al. (2015) for evaluating CA's handling of metadata and relationships, while design criteria from Norman (2013) and Bates (2011) were used to evaluate ease of use. The evaluation focused on three criteria: whether CA adequately managed the special collection schema, whether it was consistently modular, and whether it was highly reactive to user inputs.

The author reports limitations in CA regarding specialized metadata needs. While the software makes changing an element code or label trivial, creating linked relationships through the default UI is non-trivial. Top-level relationships in CA are established at the outset and cannot be modified without code-level modifications, and relationships are hierarchically organized and do not function with non-hierarchically modeled information, making it difficult to structure relationships in the manner set out by the GAMER group's CORE standards. The system was ultimately deemed insufficient for the needs of the VGMS due to its inability to connect relationships to one another at a relationship-to-relationship level.

The poster also addresses modularity and reactivity. Although CA provides a modular interface for higher-level functionalities, the GAMER schema needed lower-level functionality to link certain relationships semantically, where these features were unavailable. The author describes CA's reactivity to user inputs as lacking: CA obfuscates how it performs searches for end-users, creating frustrating situations where even known-item searches are difficult, particularly when using the Pawtucket web-publishing tool.

The author concludes that, while CA is used by many organizations worldwide, resolving these issues would require some amount of retooling of CA's design and programming. A consistent, modular web-based UI whose primary purpose is making changes to the interface overall is suggested as likely helpful for CA or other organizational database systems, with Providence's metadata modification UI cited as an example of good design that could be extended more widely. Were modularity to become a bigger part of CA and relationship-level linking possible, CA could become a viable candidate for specialized digital cultural collections. The author presents the questions as relevant for designing future digital library/cataloging software.

# Subjective Metadata

Coded_By: Qwen3-14B-AWQ
Version: 1.0

## Source_Type
Value: conference_paper
Confidence: high
Evidence: "iConference 2016"
Reason_For: The article was presented at iConference 2016, a scholarly conference, and is cited as a conference paper.
Reason_Against: none

## Evidence_Type
Value:
- content_or_artifact_analysis
Confidence: high
Evidence: "An assessment of how CA handles information was made... using Lee et al. (2015) for metadata handling and Norman (2013) and Bates (2011) for design and ease-of-use principles."
Reason_For: The study analyzes the software's ability to handle metadata and relationships, which is a form of content analysis.
Reason_Against: none

## Primary_Methodology
Value: case_or_design_study
Confidence: high
Evidence: "As a case study, an assessment of how CA handles information was made."
Reason_For: The study is a case study evaluating the implementation of a metadata schema in a specific software.
Reason_Against: none

## Library_Context
Value: cultural_heritage_institution
Confidence: high
Evidence: "CollectiveAccess (CA) is an open-source collection management software intended for use by institutions managing special collections digitally."
Reason_For: The study focuses on digital cultural heritage collections, which are managed by cultural heritage institutions.
Reason_Against: none

## Game_Format
Value:
- digital_game
Confidence: high
Evidence: "A metadata schema created by the GAme MEtadata Research Group (GAMER) at the University of Washington was implemented in CollectiveAccess (CA), an open source cataloging software used by many organizations to manage digital collections."
Reason_For: The study focuses on video games, which are digital games.
Reason_Against: none

## Service_Area
Value:
- cultural_heritage_and_research
Confidence: high
Evidence: "The software is used by many organizations worldwide to handle their special collections and has seen a great deal of success in organizations large and small."
Reason_For: The study addresses the management of digital cultural heritage collections, which falls under cultural heritage and research.
Reason_Against: none

## Audience
Value: not_applicable
Confidence: low
Evidence: The source does not describe a specific service or program intended for a particular audience.
Reason_For: The study focuses on the technical capabilities of software rather than a specific service or program for a defined audience.
Reason_Against: The source does not describe a specific service or program intended for a particular audience.

## Intended_Outcome
Value: not_applicable
Confidence: low
Evidence: The source does not describe or assess a specific program, service, collection, or intervention outcome.
Reason_For: The study is focused on evaluating the software's ability to handle metadata rather than assessing the outcomes of a specific service or program.
Reason_Against: The source does not describe or assess a specific program, service, collection, or intervention outcome.

## Evidence_Confidence
Value: theoretical_or_conceptual
Confidence: medium
Evidence: "The study implies that without improvements in modularity and relationship-level linking, open-source cataloging tools may not meet the complex needs of video game metadata management."
Reason_For: The study presents implications and conceptual arguments about the limitations of the software rather than presenting empirical evidence of outcomes.
Reason_Against: The source does not present empirical evidence of outcomes but rather conceptual implications.

## Service_Conditions_Addressed
Value:
- access_infrastructure_required
- skilled_facilitation_required
- inclusive_design_or_accessibility
Confidence: medium
Evidence: "CA was selected based on the praise the software had received from various museums and professionals for its ability to handle digital collections... CA is intended to handle metadata schema presentation and search and to do so in an easy-to-understand manner."
Reason_For: The study discusses the need for software that is easy to use and accessible, which relates to access infrastructure, skilled facilitation, and inclusive design.
Reason_Against: The source does not explicitly address these conditions in detail.

## Conceptual_Theme
Value:
- games_as_cultural_media
- service_ecology
Confidence: medium
Evidence: "Local institutions need to organize information sets with complex information and attributes... CA is intended to handle metadata schema presentation and search and to do so in an easy-to-understand manner."
Reason_For: The study treats games as cultural media and discusses the broader service ecology of managing digital collections.
Reason_Against: The source does not explicitly foreground these themes in detail.

## Coding_Confidence
Value: medium

# Potential Contributions to Review

## Game Modalities in Library Contexts
Contribution_Text: This article contributes to the understanding of how digital games are managed within library and cultural heritage contexts, specifically through the evaluation of software like CollectiveAccess for organizing complex video game metadata.

## Analog, Digital, and Hybrid Affordances
Contribution_Text: The article provides insights into the affordances and limitations of digital tools for managing metadata in digital cultural heritage collections, which is relevant to the discussion of digital and hybrid affordances in library services.

## Collections, Circulation, and Equitable Access
Contribution_Text: The study highlights the importance of metadata management in ensuring equitable access to digital cultural heritage collections, which is a key concern for library collections and circulation services.

## Games as Cultural Media and Heritage
Contribution_Text: The article contributes to the discussion on the role of libraries and cultural heritage institutions in managing and preserving digital cultural heritage, including video games, through the use of appropriate metadata systems.

## Existing Library Information Systems
Contribution_Text: This article provides a critical evaluation of existing library information systems, such as CollectiveAccess, and their suitability for managing specialized digital collections like video games.

## Cross-Cutting Conditions for Effective Games-Based Library Services
Contribution_Text: The study identifies key conditions for effective games-based library services, including the need for modular and reactive systems that can handle complex metadata relationships.

## Productive Incongruences
No substantial incongruence identified.

# Audit Provenance


Audited: yes
Audited_By: class:code.paid.advanced
Audited_Round: full-corpus
Audited_On: 2026-12-09
Audit_Mode: repair
Audit_Verdict: repaired
Audit_Severity: minor
Audit_Removed_Claims: 6
Audit_Note: The summary is largely faithful but inflates 'some amount of retooling' to 'substantial retooling', labels the assessment 'qualitative', and appends an unsourced claim about contributing to broader digital library discourse.

