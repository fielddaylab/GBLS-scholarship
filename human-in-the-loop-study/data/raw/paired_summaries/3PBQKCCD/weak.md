The article documents the University of Idaho Library's transition of its board game collection's digital discovery tool from a LibGuide to a CollectionBuilder website, aiming to create a more accessible, customizable, and sustainable discovery platform for a growing physical game collection.
Evidence: "the University of Idaho Library wanted to establish an accessible and easy-to-use discovery tool for its physical game collection" and "a team of librarians came together to build a custom site to house the game collection's information using CollectionBuilder."
Confidence: high

Case study describing the planning, building, and iterative customization of a digital collection site. The approach involved web scraping existing LibGuide data, structuring metadata in Google Sheets, building a prototype site using CollectionBuilder's CSV template within GitHub, and iteratively refining the site based on team feedback and quality control reviews.
Evidence: "an interdepartmental team was assembled to begin this transition"; "CollectionBuilder supports agile and iterative development, which enables the project team to prototype ideas rapidly, get feedback, and keep iterating and improving the site in small steps."
Confidence: high

The University of Idaho Library's board game collection, comprising approximately 110 games as of the time of writing. The data consisted of metadata originally housed in a LibGuide (including game images, descriptions, player counts, play times, themes, mechanics, rules links, and how-to-play videos) which was scraped and restructured into a spreadsheet for use with CollectionBuilder.
Evidence: "Having about 110 board games in the current collection to date"; "The metadata used to build the CollectionBuilder site came from the Board Games Collection LibGuide."
Confidence: high

CollectionBuilder proved to be a suitable solution for the growing board game collection, offering advantages over LibGuides including more powerful search functionality across multiple metadata fields, customizable browse cards and word clouds for filtering by theme, mechanics, and awards, easier maintenance through simple spreadsheet updates, and greater flexibility for future customization. The team encountered challenges with copyright-compliant image creation, file naming conventions, and filling in missing metadata for new fields. The LibGuide had been the second most viewed guide at the University of Idaho with 22,762 total views from 2018–2023, and games were checked out an average of 434 times per year.
Evidence: "CollectionBuilder's ability to support iterative and agile development, ample instructional documentation, and seemingly endless customizations makes it a suitable solution for a growing and changing collection discovery tool"; "the search box on the CollectionBuilder site is more powerful and flexible than the search function in LibGuides."
Confidence: high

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