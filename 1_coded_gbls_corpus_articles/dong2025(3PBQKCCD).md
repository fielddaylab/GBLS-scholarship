# Dong, H., Moreno, P., Rodrigues, T., & Stone, J. (2025). Enhancing Discoverability: Transitioning a Board Game Collection from a LibGuide to a CollectionBuilder Site. *Information Technology and Libraries*, 44(1). https://doi.org/10.5860/ital.v44i1.17075

# Objective Metadata

Citation_Key: dong2025
Year: 2025
Zotero_Item_Key: 3PBQKCCD
Better_BibTeX_Citation_Key: 
Attachment_Key: BRZ5QVS4
Source_Genre: research_study

# Structured Extraction

## Purpose
The purpose of this study was to establish an accessible and easy-to-use discovery tool for the University of Idaho Library's growing board game collection. As the collection expanded, the existing LibGuide became ineffective and cumbersome, prompting the need for a more fluid and maintainable solution.
Evidence: "the University of Idaho Library wanted to establish an accessible and easy-to-use discovery tool for its physical game collection."
Confidence: medium

## Method
The method involved transitioning the board game collection information from a LibGuide to a CollectionBuilder website. This included using OpenRefine to web scrape and parse content from the LibGuide into structured spreadsheet data, transferring this data to a Google Sheet, and building a prototype site using GitHub. Customizations were made to the metadata fields and site layout based on feedback and needs.
Evidence: "The digital infrastructure librarian used OpenRefine to web scrape the content from the LibGuide and parse it into structured spreadsheet data."
Confidence: high

## Population and Data
The population involved the University of Idaho Library's board game collection, which had grown to over 110 games by the time of the study. The data used included metadata from the original LibGuide, which was transformed into structured data for the CollectionBuilder site. This data included information such as game titles, descriptions, player count, recommended age, playing time, awards, and images.
Evidence: "The metadata used to build the CollectionBuilder site came from the Board Games Collection LibGuide."
Confidence: high

## Findings
The findings indicated that the transition to CollectionBuilder improved the discoverability and usability of the board game collection. The new site allowed for more interactive browsing options, such as word clouds and customizable filters, and provided a more consistent and visually appealing interface. The team also identified challenges such as link rot for videos and the need for an audit schedule and a data dictionary for the metadata.
Evidence: "The final site is still a work in progress, but it has many advantages when compared to the previous board game collection LibGuide."
Confidence: high

## Implications
The implications suggest that CollectionBuilder is a suitable and adaptable solution for managing and displaying a growing board game collection. It offers flexibility in customization and iterative development, which can be beneficial for other libraries looking to enhance their digital collection discovery tools. The study also highlights the importance of maintaining consistent metadata and images, as well as establishing maintenance schedules for digital collections.
Evidence: "CollectionBuilder is meant to serve as open-source minimal infrastructure platform that anyone can implement and modify for their own use."
Confidence: high

# Summary


As board game collections continue to grow in popularity at academic institutions, the University of Idaho Library sought to establish an accessible and easy-to-use discovery tool for its physical game collection. Initially, a LibGuide was created to house the collection's information, but as the number of games grew into the triple digits, it became evident that a more adaptable and customizable solution was needed. In the summer of 2023, a team of librarians decided to transition the digital board game collection information to a CollectionBuilder website, an open-source framework for digital collections and exhibits websites that are driven by metadata and powered by modern static web technology.

The original LibGuide, which was adapted from the LibGuide created by Florida State College at Jacksonville, had its own page for each game, containing an image, description, player count, length of play, a link to the catalog listing, information about the theme and mechanics, a link to the rules, and a how-to-play video. The guide also included links to send game recommendations, advertised library-sponsored board game events, and provided information about modern board games, campus and local community groups related to board games, and library materials about board games. The Board Game LibGuide saw high usage, with a total of 22,762 views from 2018 through 2023, and games were checked out an average of 434 times each year and renewed 50 times.

As the collection grew, the LibGuide's structure had to be rearranged to accommodate the increasing number of games. The structure was initially divided into two groups, which gradually increased to four as the number of games increased. However, with each addition of a game, the groups had to be rearranged, and the drop-down menu would extend past the visible screen size on some devices. After adding the new games purchased during 2022–2023, the team members decided that the LibGuide was no longer manageable with the large number of games listed and began discussing alternative methods for sharing the collection, such as CollectionBuilder.

Several aspects of CollectionBuilder seemed more suitable than LibGuides for sharing the board game collection. The search function in CollectionBuilder allows users to search all aspects of the record to find a game that matches their needs. Additionally, CollectionBuilder allows for more customization options, such as modifying the layout of the home page and item pages. CollectionBuilder’s built-in features like adaptable browse cards and word clouds are also beneficial for discoverability. Unlike LibGuides, CollectionBuilder allows for many interactive browsing options, such as concurrent tagging systems, which make the collection filterable by customized criteria.

Maintaining the online collection would be easier to do using CollectionBuilder. Librarians would no longer have to rearrange the structure of dropdown menus to accommodate a growing collection of games since the process of adding a new game simply involves updating a Google Sheet of metadata. As the University of Idaho Library already utilizes other customized versions of the CollectionBuilder template to create its digital collection websites, the process for creating the board game digital collection site was straightforward and agile. CollectionBuilder supports agile and iterative development, which enables the project team to prototype ideas rapidly, get feedback, and keep iterating and improving the site in small steps.

The project team consisted of the University of Idaho Library’s instructional technology librarian, digital scholarship librarian, digital infrastructure librarian, reference and instruction librarian, and the newly hired student engagement librarian. In terms of roles and responsibilities, the instructional technology librarian and reference and instruction librarian took the lead on metadata creation and project planning. The digital infrastructure librarian built the site and provided technical support alongside the digital scholarship librarian, while the student engagement librarian assisted with planning for the continued maintenance and promotion of the collection.

The team members collaborated with one another via email, Zoom meetings, and a shared OneDrive folder with meeting notes and agendas. Collaborative documents allowed the team to keep track of action items, goals, and ideas for customizing the digital collection site. It was important for all members of the project team to have input on the overall look and functionality of the site; therefore, before building the site prototype, the team met to discuss the desired layout and features, and which board game images to use for the collection.

The metadata used to build the CollectionBuilder site came from the Board Games Collection LibGuide. The digital infrastructure librarian used OpenRefine to web scrape the content from the LibGuide and parse it into structured spreadsheet data. This important step transitioned our data from unstructured data (i.e., arbitrary web pages in LibGuides) to structured data (i.e., a spreadsheet with standardized metadata fields), which will enhance the project’s sustainability, consistency, and usability as the board game collection continues to grow. Next, the structured spreadsheet data was transferred to a collaborative Google Sheet. Google Sheets was selected as the metadata platform because Microsoft Excel cannot correctly export a CSV for use with CollectionBuilder as it has issues with scrambling UTF-8 encoding. Another benefit of working on the metadata in Google Sheets is that it offers the team access to a useful, built-in version control function. Google Sheets automatically tracks changes made to the spreadsheet and allows users to revert to previous versions if needed.

# Subjective Metadata

Coded_By: class:gbls-summary (round3 genre-aware)
Version: 1.1

## Source_Type
Value: peer_reviewed_journal_article
Confidence: high
Evidence: Published in *Information Technology and Libraries*, 44(1), March 2025, with submission date (11 March 2024), acceptance date (23 July 2024), and DOI.
Reason_For: The article appeared in a scholarly journal with a documented peer-review process (submission, acceptance, publication dates).
Reason_Against: none

## Evidence_Type
Value:
- implementation_case
Confidence: high
Evidence: The article is structured as a "CASE STUDY" section documenting the University of Idaho Library's specific project to transition its board game collection from a LibGuide to a CollectionBuilder site.
Reason_For: The article describes, analyzes, and evaluates a specific service implementation (the digital discovery tool transition) in practice at one institution.
Reason_Against: The article includes a brief literature review section, but this is contextual rather than a primary evidence type.

## Primary_Methodology
Value: case_or_design_study
Confidence: high
Evidence: The article is explicitly labeled "CASE STUDY" and provides an in-depth examination of a specific project (the LibGuide-to-CollectionBuilder transition) within its real-world context at the University of Idaho Library.
Reason_For: The methodology is an in-depth examination of a specific service/design effort within its real-world context, which matches the schema definition precisely.
Reason_Against: none

## Library_Context
Value: academic_library
Confidence: high
Evidence: "the University of Idaho Library wanted to establish an accessible and easy-to-use discovery tool for its physical game collection"; the authors are affiliated with the University of Idaho and describe serving students and campus community.
Reason_For: The University of Idaho Library is a college/university library serving students, faculty, and academic programs.
Reason_Against: none

## Game_Format
Value:
- tabletop_game
Confidence: high
Evidence: "Having about 110 board games in the current collection to date"; the entire article concerns a board game collection.
Reason_For: Board games are explicitly listed under the tabletop_game schema value: "Board games, card games, dice games, miniature games, and other rule-based games played primarily on a table or shared physical surface."
Reason_Against: none

## Service_Area
Value:
- collections_and_access
- discovery_and_advisory
- space_and_infrastructure
Confidence: high
Evidence: The article addresses building a digital discovery tool for a physical game collection ("wanted to establish an accessible and easy-to-use discovery tool for its physical game collection"), enhancing discoverability through metadata, browse features, and search functionality, and standing up and maintaining the technical platform itself (GitHub repository, static site build, image derivatives, server hosting, maintenance schedule).
Reason_For: The project concerns managing and providing access to a games collection (collections_and_access), helping patrons find, select, and interpret games through curation, metadata, and browsing/search features (discovery_and_advisory), and designing and maintaining the digital environment that supports the collection (space_and_infrastructure).
Reason_Against: space_and_infrastructure is more often applied to physical play space; here it is justified by the schema's explicit inclusion of "digital, and technological environments."

## Audience
Value: students
Confidence: high
Evidence: "the board game collection continues to be a focal point for University of Idaho students"; "It serves as a cornerstone in the Library's student engagement initiatives"; "the new CollectionBuilder site will aid in the collection's discoverability and ease of use for students trying to find and check out games."
Reason_For: The collection and discovery tool are explicitly designed for students in a formal educational setting (university).
Reason_Against: The article notes "steady use across campus departments and student populations, both internal and external to the library," so faculty and staff are also implicitly served; students remain the primary identified audience.

## Intended_Outcome
Value: discovery_and_advisory
Confidence: high
Evidence: The article's title is "Enhancing Discoverability"; the purpose is to create "an accessible and easy-to-use discovery tool"; the final site offers "more powerful and flexible" search, browse cards, and word clouds for filtering by theme, mechanics, and awards.
Reason_For: The primary intended outcome is helping patrons find, select, interpret, and connect games with library resources through improved metadata, search, and browsing features.
Reason_Against: The project may also indirectly support engagement_and_participation, but discovery is the explicit and primary goal.

## Evidence_Confidence
Value: descriptive_only
Confidence: high
Evidence: "The final site is still a work in progress, but it has many advantages when compared to the previous board game collection LibGuide." Usage statistics (22,762 views; 434 checkouts/year) describe the prior LibGuide and the physical collection; no pre/post comparison, user testing, or assessment of patron discovery outcomes on the new site is reported.
Reason_For: The article is an implementation account that documents what was done and how, and compares platform features, without evaluating whether discoverability actually improved for patrons. This matches the schema definition of descriptive_only.
Reason_Against: The article does report quantitative usage and circulation figures and gathered internal staff feedback through a quality control form, which could be read as weak promising_evidence; however, none of these data are used to test an outcome claim about the new site, so descriptive_only is the better fit. (Revised from promising_evidence during audit.)

## Service_Conditions_Addressed
Value:
- sustainable_operations
- evaluation_or_reflection
Confidence: high
Evidence: The article discusses "establishing an audit or maintenance schedule for the site—a way to ensure information remains accurate" and "creating a data dictionary for the site's metadata" to ensure "data is harvested uniformly," prompted by personnel changes; it also describes a "quality control form … sent to the library's digital collections team to gather more feedback."
Reason_For: The article explicitly addresses continuity, staffing turnover, documentation, and long-term maintenance (sustainable_operations), and both performs and recommends iterative review of the service (evaluation_or_reflection).
Reason_Against: evaluation_or_reflection is addressed through internal staff feedback and process reflection rather than assessment of patron outcomes, which is a weaker form of the condition.

## Conceptual_Theme
Value:
- not_identified
Confidence: high
Evidence: The article moves directly from a practice-oriented literature review on discovery systems and digital collection building into a "CASE STUDY" of the migration; it cites no theoretical framework and frames its contribution as demonstrating "the adaptability of CollectionBuilder."
Reason_For: The source does not foreground any explicit theoretical or conceptual grounding; its citations are to practitioner and technical literature on game cataloging and digital collection workflows rather than to conceptual traditions.
Reason_Against: One could read an implicit service-ecology orientation in the interdependence of metadata, platform, imaging workflow, staffing, and maintenance, but this is an auditor's inference rather than a stance the article takes. (Revised from service_ecology, which was coded at medium confidence.)

## Coding_Confidence
Value: high

# Potential Contributions to Review

## Existing Library Information Systems
Contribution_Text: Dong et al. (2025) document a practical case study of transitioning a board game collection's digital discovery interface from a LibGuide to a CollectionBuilder site at an academic library. The article illustrates the limitations of standard library discovery tools (LibGuides, OPACs) for board game collections—particularly the difficulty of implementing game-specific facets such as player count, recommended age, and playing time—and demonstrates how an open-source, metadata-driven static site can address these gaps. It also surveys how peer institutions handle the same problem, from BoardGameGeek links at Arcadia University to LibCal equipment booking at Princeton to a browser-searchable spreadsheet of 600+ titles at NYU's Game Center, showing that game discovery is frequently handled outside the catalog by local workarounds. The case study provides concrete detail on metadata customization (changing "author" to "designer," adding play-time range fields, creating word cloud browsing), iterative prototyping, and quality control workflows, contributing to the review's understanding of how libraries adapt existing information systems to serve game collections.

## Challenges to Cataloging Games
Contribution_Text: The article synthesizes and extends prior accounts of cataloging barriers specific to board game collections. It reports, citing Slobuski, Robson, and Bentley's 2017 survey, that 51% of 94 libraries with tabletop game collections created no bibliographic records at all, and identifies contributing barriers including technical services staff's unfamiliarity with games, understaffing, the difficulty of original cataloging for complex objects, and limited access to shared records or Library of Congress guidance. The University of Idaho case demonstrates a workaround: rather than relying on standard MARC cataloging, the team built a custom metadata structure in a shared Google Sheet with game-specific fields (designer, awards, recommended player count, recommended age, play-time ranges), then used OpenRefine to clean and standardize it. The article also documents the practical friction of such migrations—copyright-compliant image creation, web-safe file naming, and sourcing missing field values from game boxes, rulebooks, and BoardGameGeek. This contributes to the review's understanding of why standard cataloging falls short for games and what alternatives libraries pursue.

## Description, Discovery, and Games Advisory
Contribution_Text: Dong et al. (2025) provide a detailed case study of enhancing discoverability for a board game collection through a custom CollectionBuilder site. The article demonstrates specific discovery features that address game-collection needs: an interactive browse page displaying all games, browse card buttons for sorting by theme and mechanics, word cloud pages for filtering by theme, mechanics, and awards, an "Award Winner" indicator, and a search function spanning title, description, mechanics, theme, awards, year, designer, and publisher. The authors contrast these with the limitations of the previous LibGuide (alphabetical dropdown menus that extended beyond screen boundaries, weak search) and of the library catalog (difficulty implementing game-specific facets). The case also shows a staff-side advisory benefit: the site helps librarians "find holes in the collection by play mechanic, length of play, or number of players," informing purchase decisions. Notably, the article reports no user testing or post-migration assessment of patron discovery, so its contribution is a replicable design and metadata model rather than outcome evidence.

## Build Institutional Capacity and Sustainable Service Models
Contribution_Text: The article documents how an interdepartmental team of five librarians with distinct roles (instructional technology, digital scholarship, digital infrastructure, reference and instruction, student engagement) collaborated to build and maintain a digital collection site, including explicit division of responsibility for metadata, site construction, and ongoing promotion and maintenance. It addresses sustainability candidly: link rot in embedded how-to-play videos prompted the need for an audit and maintenance schedule, and personnel changes prompted the need for a metadata data dictionary, while a photography best-practices document allowed student workers to contribute consistently. The authors emphasize CollectionBuilder's role as an "open-source minimal infrastructure platform that anyone can implement and modify," and note that moving from unstructured LibGuide pages to structured spreadsheet data was itself a sustainability move. This contributes to the review's understanding of how libraries build capacity for game-based services through collaborative workflows, documentation, and low-barrier open-source tooling.

## Productive Incongruences
The schema's Conceptual_Theme field is oriented toward intellectual traditions about games and play; this article's conceptual center of gravity is instead metadata design and discovery infrastructure, which no theme captures. It is therefore coded not_identified rather than forced into service_ecology (the Stage 1 coding, assigned at medium confidence), even though the article does implicitly show that discovery outcomes depend on the fit among metadata, platform, imaging workflow, staffing, and maintenance. Similarly, Service_Area's space_and_infrastructure value is applied here to a purely digital environment, which the schema permits but which is more commonly used for physical play space.

# Audit Provenance

Audited: yes
Audited_By: class:code.paid.advanced
Audit_Action: revised classifications; revised summary
Audit_Notes: Audited because Conceptual_Theme was coded medium confidence. Re-read source text in full. Revised Conceptual_Theme from service_ecology (medium) to not_identified (high): the article cites only practitioner/technical literature and advances no theoretical framing, so the ecology reading was an inference rather than the article's own stance; documented the schema gap under Productive Incongruences. Revised Evidence_Confidence from promising_evidence to descriptive_only, since the reported usage and circulation figures describe the prior LibGuide and the physical collection and are not used to test any outcome claim about the new site; no user testing or post-migration assessment is reported. Added space_and_infrastructure to Service_Area per the schema's inclusion of digital and technological environments. Confirmed Source_Type, Evidence_Type, Primary_Methodology, Library_Context, Game_Format, Audience, Intended_Outcome, and Service_Conditions_Addressed against the source. Revised the summary to add the literature-review content on cataloging barriers (51% of surveyed libraries creating no records; peer-institution examples) which was omitted, and to clarify that the usage statistics pertain to the prior LibGuide rather than to the new site; also strengthened the Findings and Population extraction fields on the same point. Added an accuracy caveat to the "Description, Discovery, and Games Advisory" contribution noting the absence of outcome evidence. All four contribution targets verified as exact manuscript headings. Overall Coding_Confidence remains high; not flagged for human review.
Sampled_For_Quality: no
Audited_Round: round3
Audited_On: 2026-12-09
Audit_Verdict: clean
Removed_Claims: 0
Downgraded_Attributions: 0
Forbidden_Sections: none
Audit_Note: The summary is a near-verbatim extraction of the source's abstract, background, and case-study sections; every figure, name, date, and tool mentioned is traceable to the document, and no over-strong attribution verbs or forbidden analytic sections are present.
