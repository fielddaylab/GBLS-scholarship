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
Case study describing the planning, building, and iterative customization of a digital collection site. The approach involved web scraping existing LibGuide data, structuring metadata in Google Sheets, building a prototype site using CollectionBuilder's CSV template within GitHub, and iteratively refining the site based on team feedback and quality control reviews.
Evidence: "an interdepartmental team was assembled to begin this transition"; "CollectionBuilder supports agile and iterative development, which enables the project team to prototype ideas rapidly, get feedback, and keep iterating and improving the site in small steps."
Confidence: high

## Population and Data
The University of Idaho Library's board game collection, comprising approximately 110 games as of the time of writing. The data consisted of metadata originally housed in a LibGuide (including game images, descriptions, player counts, play times, themes, mechanics, rules links, and how-to-play videos) which was scraped and restructured into a spreadsheet for use with CollectionBuilder.
Evidence: "Having about 110 board games in the current collection to date"; "The metadata used to build the CollectionBuilder site came from the Board Games Collection LibGuide."
Confidence: high

## Findings
CollectionBuilder proved to be a suitable solution for the growing board game collection, offering advantages over LibGuides including more powerful search functionality across multiple metadata fields, customizable browse cards and word clouds for filtering by theme, mechanics, and awards, easier maintenance through simple spreadsheet updates, and greater flexibility for future customization. The team encountered challenges with copyright-compliant image creation, file naming conventions, and filling in missing metadata for new fields. The LibGuide had been the second most viewed guide at the University of Idaho with 22,762 total views from 2018–2023, and games were checked out an average of 434 times per year.
Evidence: "CollectionBuilder's ability to support iterative and agile development, ample instructional documentation, and seemingly endless customizations makes it a suitable solution for a growing and changing collection discovery tool"; "the search box on the CollectionBuilder site is more powerful and flexible than the search function in LibGuides."
Confidence: high

## Implications
The authors recommend CollectionBuilder as an open-source, minimal infrastructure platform that other librarians can implement and modify for their own digital collections. They suggest the tool's adaptability is especially valuable for collections that grow continuously and require evolving discovery features. Future considerations include advanced multifaceted search, additional metadata fields (e.g., artist information), and establishing a maintenance schedule to address link rot and data accuracy.
Evidence: "CollectionBuilder is meant to serve as open-source minimal infrastructure platform that anyone can implement and modify for their own use"; "the board game digital collection team hopes to have highlighted the adaptability of CollectionBuilder through this case study and motivate other librarians to be empowered to use this tool."
Confidence: high

# Summary

This article by Hanwen Dong, Perri Moreno, Tyler Rodrigues, and Julia Stone documents the University of Idaho Library's project to transition its board game collection's digital discovery interface from a LibGuide to a CollectionBuilder website. Published in *Information Technology and Libraries* in March 2025, the case study addresses the practical challenge of maintaining an accessible and discoverable online presence for a physical collection that had grown to approximately 110 board games.

The University of Idaho Library began its board game collection in January 2019, and the collection grew by more than 15 new games each year. Initially, a LibGuide—adapted from one created by Florida State College at Jacksonville—served as the digital discovery tool. Each game had its own page containing an image, description, player count, play length, catalog link, theme and mechanics information, rules link, and a how-to-play video. The LibGuide saw significant use, accumulating 22,762 views between December 2018 and December 2023, making it the second most viewed LibGuide at the University of Idaho. Circulation data showed games were checked out an average of 434 times per year between 2019 and 2023.

However, as the collection grew into triple digits, the LibGuide's structure became unwieldy. Games were organized alphabetically in groups that had to be rearranged with each addition, and the dropdown menus eventually extended beyond visible screen areas on some devices. The team determined that a more fluid and maintainable solution was needed.

The project team—composed of five librarians with different roles including instructional technology, digital scholarship, digital infrastructure, reference and instruction, and student engagement—began work in spring 2023. They chose CollectionBuilder, an open-source framework for digital collections driven by metadata and powered by static web technology, partly because the library already used CollectionBuilder for other digital collection sites.

The technical process involved several key steps. First, the digital infrastructure librarian used OpenRefine to web scrape content from the LibGuide and parse it into structured spreadsheet data. This metadata was then transferred to a collaborative Google Sheet, chosen over Microsoft Excel due to encoding issues. The team customized metadata fields to better suit board games, changing "author" to "designer" and adding fields for awards, recommended player count, recommended player age, and play time. They created additional breakdown fields—for example, four true/false columns for play time ranges—to enable future sorting features.

A site prototype was built using CollectionBuilder's CSV template within the library's GitHub organization. The prototype featured word cloud pages for theme, mechanics, and awards, an About page, and item pages with descriptions, metadata, awards lists, embedded how-to-play videos, and links to catalog records and rules. The team then iteratively refined the site based on internal feedback, addressing issues such as inconsistent image quality, overly prominent awards lists, and navigation improvements.

Key challenges included copyright compliance for game images (resolved by having student workers photograph each game), file naming conventions for web compatibility, and the time-consuming task of filling in missing metadata for new fields. The team created best practices documentation for photography and used scripts to clean filenames.

The final CollectionBuilder site offers significant advantages over the previous LibGuide: an interactive browse page displaying all games, browse card buttons for sorting by theme and mechanics, word cloud pages for filtering, and a powerful search function spanning multiple metadata fields including title, description, mechanics, theme, awards, year, designer, and publisher. The authors emphasize that CollectionBuilder's flexibility and modularity allow the site to evolve as the collection grows.

The article concludes by noting ongoing challenges such as link rot and the need for a maintenance schedule and data dictionary. Future plans include advanced multifaceted search, additional metadata fields, and migrating remaining content from the old LibGuide. The authors position CollectionBuilder as an accessible, open-source platform that other librarians can adopt for their own digital collections, hoping to motivate others to use the tool.

# Subjective Metadata

Coded_By: qwen4-35b-a3b-w4a16 / joshua
Version: 1.0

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
Confidence: high
Evidence: The article addresses building a digital discovery tool for a physical game collection ("wanted to establish an accessible and easy-to-use discovery tool for its physical game collection") and enhancing discoverability through metadata, browse features, and search functionality.
Reason_For: The project directly concerns managing and providing access to a games collection (collections_and_access) and helping patrons find, select, and interpret games through curation, metadata, and advisory features (discovery_and_advisory).
Reason_Against: none

## Audience
Value: students
Confidence: high
Evidence: "the board game collection continues to be a focal point for University of Idaho students"; "It serves as a cornerstone in the Library's student engagement initiatives"; "the new CollectionBuilder site will aid in the collection's discoverability and ease of use for students trying to find and check out games."
Reason_For: The collection and discovery tool are explicitly designed for students in a formal educational setting (university).
Reason_Against: The collection may also serve faculty and general campus community, but students are the primary identified audience.

## Intended_Outcome
Value: discovery_and_advisory
Confidence: high
Evidence: The article's title is "Enhancing Discoverability"; the purpose is to create "an accessible and easy-to-use discovery tool"; the final site offers "more powerful and flexible" search, browse cards, and word clouds for filtering by theme, mechanics, and awards.
Reason_For: The primary intended outcome is helping patrons find, select, interpret, and connect games with library resources through improved metadata, search, and browsing features.
Reason_Against: The project may also indirectly support engagement_and_participation, but discovery is the explicit and primary goal.

## Evidence_Confidence
Value: promising_evidence
Confidence: high
Evidence: The article is a single-site case study with descriptive findings about the transition process and qualitative comparisons between LibGuide and CollectionBuilder features. It reports usage statistics (22,762 views, 434 checkouts/year) but does not systematically evaluate whether the new site improved outcomes compared to the old one.
Reason_For: The evidence is plausible and based on a real implementation at one site, but the study is single-site, descriptive, and does not include rigorous outcome measurement or comparison groups.
Reason_Against: The article does report some quantitative usage data, which is slightly stronger than purely descriptive accounts, but still falls short of demonstrated outcomes.

## Service_Conditions_Addressed
Value:
- sustainable_operations
- evaluation_or_reflection
Confidence: high
Evidence: The article discusses the need for "establishing an audit or maintenance schedule for the site—a way to ensure information remains accurate" and "creating a data dictionary for the site's metadata" to ensure "data is harvested uniformly, and clear communication of style and content are maintained." The team also conducted iterative quality control reviews and gathered feedback from the digital collections team.
Reason_For: The article explicitly addresses continuity and long-term sustainability (maintenance schedule, data dictionary, personnel changes) and includes reflective assessment of the project's challenges and outcomes.
Reason_Against: The evaluation_or_reflection condition is addressed through internal team feedback rather than formal assessment of patron outcomes, which is a weaker form.

## Conceptual_Theme
Value:
- service_ecology
Confidence: medium
Evidence: The article discusses interconnections among the physical collection, library catalog, LibGuide, CollectionBuilder site, metadata structure, GitHub infrastructure, student worker photography, and quality control workflows. It emphasizes that the discovery tool's effectiveness depends on fit among multiple elements (metadata fields, image quality, search configuration, browse features, maintenance processes).
Reason_For: The article demonstrates how outcomes depend on the fit among multiple elements—metadata, technology platform, staffing, workflows, and institutional infrastructure—rather than a single isolated initiative.
Reason_Against: The article is primarily a practical case study rather than a theoretically framed argument about service ecology; the conceptual grounding is implicit rather than explicit.

## Coding_Confidence
Value: high

# Potential Contributions to Review

## Existing Library Information Systems
Contribution_Text: Dong et al. (2025) document a practical case study of transitioning a board game collection's digital discovery interface from a LibGuide to a CollectionBuilder site at an academic library. The article illustrates the limitations of standard library discovery tools (LibGuides, OPACs) for board game collections—particularly the difficulty of implementing game-specific facets such as player count, recommended age, and playing time—and demonstrates how an open-source, metadata-driven platform can address these gaps. The case study provides concrete evidence of how academic libraries can build customized discovery layers for game collections using CollectionBuilder, including details on metadata customization (changing "author" to "designer," adding play-time range fields, creating word cloud browsing), iterative prototyping, and quality control workflows. This contributes to the review's understanding of how libraries are adapting existing information systems to better serve game collections.

## Challenges to Cataloging Games
Contribution_Text: The article provides empirical evidence of cataloging and metadata challenges specific to board game collections. It documents that 51% of libraries with tabletop game collections did not create bibliographic records (citing a 2017 survey), and identifies barriers including staff unfamiliarity with games, understaffing, difficulty creating original records due to games' complexity, and lack of access to shared records or Library of Congress instructions. The University of Idaho case study demonstrates a workaround: rather than relying on standard MARC cataloging, the team built a custom metadata structure in Google Sheets with game-specific fields (designer, awards, recommended player count, play time ranges), then used OpenRefine for standardization. The article also documents practical challenges encountered during metadata migration, including copyright-compliant image creation, file naming conventions, and filling in missing metadata for new fields. This contributes to the review's understanding of why standard cataloging approaches fall short for games and what alternative approaches libraries are pursuing.

## Description, Discovery, and Games Advisory
Contribution_Text: Dong et al. (2025) provide a detailed case study of enhancing discoverability for a board game collection through a custom CollectionBuilder site. The article demonstrates specific discovery features that address game-collection needs: interactive browse pages displaying all games, browse card buttons for sorting by theme and mechanics, word cloud pages for filtering by theme, mechanics, and awards, and a powerful search function spanning multiple metadata fields (title, description, mechanics, theme, awards, year, designer, publisher). The authors contrast these features with the limitations of the previous LibGuide (alphabetical dropdown menus that extended beyond screen boundaries, no faceted search) and the library catalog (difficulty implementing game-specific facets). The case study also shows how the discovery tool supports collection development by "find[ing] holes in the collection by play mechanic, length of play, or number of players." This contributes directly to the review's section on discovery and advisory services for games.

## Build Institutional Capacity and Sustainable Service Models
Contribution_Text: The article documents how an interdepartmental team of five librarians with different roles (instructional technology, digital scholarship, digital infrastructure, reference and instruction, student engagement) collaborated to build and maintain a digital collection site. It addresses sustainability challenges including the need for a maintenance schedule to address link rot, a data dictionary to ensure uniform data harvesting after personnel changes, and best practices documentation for photography to enable consistent contributions from student workers. The authors emphasize CollectionBuilder's role as an "open-source minimal infrastructure platform that anyone can implement and modify," positioning it as a sustainable, low-barrier solution for libraries with limited technical resources. This contributes to the review's understanding of how libraries build institutional capacity for game-based services through collaborative workflows, documentation, and open-source tools.

## Productive Incongruences
No substantial incongruence identified.

# Audit Provenance

Audited: no
Audited_By: not audited
Audit_Action: not audited
Audit_Notes: n/a
Sampled_For_Quality: no
