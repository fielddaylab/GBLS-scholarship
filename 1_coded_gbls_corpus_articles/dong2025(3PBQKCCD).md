# Dong, H., Moreno, P., Rodrigues, T., & Stone, J. (2025). Enhancing Discoverability: Transitioning a Board Game Collection from a LibGuide to a CollectionBuilder Site. *Information Technology and Libraries*, 44(1). https://doi.org/10.5860/ital.v44i1.17075

# Objective Metadata

Citation_Key: dong2025
Year: 2025
Zotero_Item_Key: 3PBQKCCD
Better_BibTeX_Citation_Key: 
Attachment_Key: BRZ5QVS4

# Structured Extraction

## Purpose
The article documents the University of Idaho Library's transition of its board game collection's digital discovery tool from a LibGuide to a CollectionBuilder website, aiming to create a more accessible, customizable, and sustainable discovery platform for a growing physical game collection.
Evidence: "the University of Idaho Library wanted to establish an accessible and easy-to-use discovery tool for its physical game collection" and "a team of librarians came together to build a custom site to house the game collection's information using CollectionBuilder."
Confidence: high

## Method
Case study describing the planning, building, and iterative customization of a digital collection site. The approach involved web scraping existing LibGuide data, structuring metadata in Google Sheets, building a prototype site using CollectionBuilder's CSV template within GitHub, and iteratively refining the site based on team feedback and an internal quality control review.
Evidence: "an interdepartmental team was assembled to begin this transition"; "CollectionBuilder supports agile and iterative development, which enables the project team to prototype ideas rapidly, get feedback, and keep iterating and improving the site in small steps."
Confidence: high

## Population and Data
The University of Idaho Library's board game collection, comprising approximately 110 games as of the time of writing. The data consisted of metadata originally housed in a LibGuide (including game images, descriptions, player counts, play times, themes, mechanics, rules links, and how-to-play videos) which was scraped and restructured into a spreadsheet for use with CollectionBuilder. Supporting data included LibGuide pageview statistics and game circulation counts.
Evidence: "Having about 110 board games in the current collection to date"; "The metadata used to build the CollectionBuilder site came from the Board Games Collection LibGuide."
Confidence: high

## Findings
CollectionBuilder proved to be a suitable solution for the growing board game collection, offering advantages over LibGuides including more powerful search functionality across multiple metadata fields, customizable browse cards and word clouds for filtering by theme, mechanics, and awards, easier maintenance through simple spreadsheet updates, and greater flexibility for future customization. The team encountered challenges with copyright-compliant image creation, file naming conventions, and filling in missing metadata for new fields. Usage data for the prior LibGuide showed 22,762 total views from December 2018 through December 2023 — the second most viewed guide at the University of Idaho — and games were checked out an average of 434 times per year between 2019 and 2023. These figures describe demand for the collection rather than measured effects of the new site.
Evidence: "CollectionBuilder's ability to support iterative and agile development, ample instructional documentation, and seemingly endless customizations makes it a suitable solution for a growing and changing collection discovery tool"; "the search box on the CollectionBuilder site is more powerful and flexible than the search function in LibGuides."
Confidence: high

## Implications
The authors recommend CollectionBuilder as an open-source, minimal infrastructure platform that other librarians can implement and modify for their own digital collections. They suggest the tool's adaptability is especially valuable for collections that grow continuously and require evolving discovery features. Future considerations include advanced multifaceted search, additional metadata fields (e.g., artist information), a data dictionary, and establishing a maintenance schedule to address link rot and data accuracy.
Evidence: "CollectionBuilder is meant to serve as open-source minimal infrastructure platform that anyone can implement and modify for their own use"; "the board game digital collection team hopes to have highlighted the adaptability of CollectionBuilder through this case study and motivate other librarians to be empowered to use this tool."
Confidence: high

# Summary

This article by Hanwen Dong, Perri Moreno, Tyler Rodrigues, and Julia Stone documents the University of Idaho Library's project to transition its board game collection's digital discovery interface from a LibGuide to a CollectionBuilder website. Published in *Information Technology and Libraries* in March 2025, the case study addresses the practical challenge of maintaining an accessible and discoverable online presence for a physical collection that had grown to approximately 110 board games.

The University of Idaho Library began its board game collection in January 2019, and the collection grew by more than 15 new games each year. Initially, a LibGuide—adapted from one created by Florida State College at Jacksonville—served as the digital discovery tool. Each game had its own page containing an image, description, player count, play length, catalog link, theme and mechanics information, rules link, and a how-to-play video. The LibGuide saw significant use, accumulating 22,762 views between December 2018 and December 2023, making it the second most viewed LibGuide at the University of Idaho. Circulation data showed games were checked out an average of 434 times per year between 2019 and 2023. These figures document demand for the collection prior to the migration rather than outcomes of the new site.

However, as the collection grew into triple digits, the LibGuide's structure became unwieldy. Games were organized alphabetically in groups that had to be rearranged with each addition, and the dropdown menus eventually extended beyond visible screen areas on some devices. The team determined that a more fluid and maintainable solution was needed.

The article's brief literature review situates this problem in the broader difficulty of describing games in standard library systems. The authors note that physical shelf browsing and the library catalog are the two most common discovery routes for game collections, but that standard bibliographic records often fail to capture game-specific metadata such as player count, recommended age, and playing time. Citing a 2017 survey of 94 libraries with tabletop collections, they report that 51% created no bibliographic records at all, attributing this to technical services staff's unfamiliarity with games, understaffing, the complexity of original cataloging, and limited access to shared records or Library of Congress guidance. Building a separate digital collection is presented as an alternative, with examples from Arcadia University, Princeton, and NYU's Game Center.

The project team—composed of five librarians with different roles including instructional technology, digital scholarship, digital infrastructure, reference and instruction, and student engagement—began work in spring 2023. They chose CollectionBuilder, an open-source framework for digital collections driven by metadata and powered by static web technology, partly because the library already used CollectionBuilder for other digital collection sites.

The technical process involved several key steps. First, the digital infrastructure librarian used OpenRefine to web scrape content from the LibGuide and parse it into structured spreadsheet data. This metadata was then transferred to a collaborative Google Sheet, chosen over Microsoft Excel due to UTF-8 encoding issues and for its built-in version history. The team customized metadata fields to better suit board games, changing "author" to "designer" and adding fields for awards, recommended player count, recommended player age, and play time. They created additional breakdown fields—for example, four true/false columns for play time ranges—to enable future sorting features.

A site prototype was built using CollectionBuilder's CSV template within the library's GitHub organization. The prototype featured word cloud pages for theme, mechanics, and awards, an About page, and item pages with descriptions, metadata, awards lists, embedded how-to-play videos, and links to catalog records and rules. The team then iteratively refined the site based on internal feedback and a quality control form circulated to the library's digital collections team, addressing issues such as inconsistent image quality, overly prominent awards lists, and navigation improvements.

Key challenges included copyright compliance for game images (resolved by having student workers photograph each game, guided by a best-practices document), file naming conventions for web compatibility, and the time-consuming task of filling in missing metadata for new fields, which was gathered from game boxes, rulebooks, and BoardGameGeek.

The final CollectionBuilder site offers significant advantages over the previous LibGuide: an interactive browse page displaying all games, browse card buttons for sorting by theme and mechanics, word cloud pages for filtering, and a search function spanning multiple metadata fields including title, description, mechanics, theme, awards, year, designer, and publisher. The authors also note that the site helps staff identify gaps in the collection by mechanic, play length, or player count, supporting collection development decisions.

The article concludes by noting ongoing challenges such as link rot and the need for a maintenance schedule and data dictionary, particularly in light of personnel changes. Future plans include advanced multifaceted search, additional metadata fields, and migrating remaining content from the old LibGuide. The authors position CollectionBuilder as an accessible, open-source platform that other librarians can adopt for their own digital collections, hoping to motivate others to use the tool. The article offers no evaluation of patron outcomes following the migration; its contribution is a documented, replicable workflow for making a growing game collection discoverable.

# Subjective Metadata

Coded_By: qwen4-35b-a3b-w4a16 / joshua / claude-opus-5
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
Audited_By: claude-opus-5
Audit_Action: revised classifications; revised summary
Audit_Notes: Audited because Conceptual_Theme was coded medium confidence. Re-read source text in full. Revised Conceptual_Theme from service_ecology (medium) to not_identified (high): the article cites only practitioner/technical literature and advances no theoretical framing, so the ecology reading was an inference rather than the article's own stance; documented the schema gap under Productive Incongruences. Revised Evidence_Confidence from promising_evidence to descriptive_only, since the reported usage and circulation figures describe the prior LibGuide and the physical collection and are not used to test any outcome claim about the new site; no user testing or post-migration assessment is reported. Added space_and_infrastructure to Service_Area per the schema's inclusion of digital and technological environments. Confirmed Source_Type, Evidence_Type, Primary_Methodology, Library_Context, Game_Format, Audience, Intended_Outcome, and Service_Conditions_Addressed against the source. Revised the summary to add the literature-review content on cataloging barriers (51% of surveyed libraries creating no records; peer-institution examples) which was omitted, and to clarify that the usage statistics pertain to the prior LibGuide rather than to the new site; also strengthened the Findings and Population extraction fields on the same point. Added an accuracy caveat to the "Description, Discovery, and Games Advisory" contribution noting the absence of outcome evidence. All four contribution targets verified as exact manuscript headings. Overall Coding_Confidence remains high; not flagged for human review.
Sampled_For_Quality: no
