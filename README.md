12/6/2026 - Watcher discontinued because Scite is doing what Watcher was designed to do. Although this project is discountined, I feel I've learned a lot of valuable lessons building watcher such as handling status codes across http requests, normalizing urls, full stack networking concepts like json payload structuring setup before sending a fetch request to a back-end endpoint. One thing I hope to continue doing in the future is keep building towards the problems that I find interesting, at 19 years old. Although it sucks to see this project end, my ardent desire to continue finding problems and building systems to those problems that benefit the people around the world continues to still burn bright in me although this project has come to a abrupt end. I've learned so many amazing lessons during these months of buildign this systems and uncovering what could potentially be a solution to a problem, but at 19 I'm glad I could find out early there is a product out there that can help people solve the painful problem I noticed, which makes me more happier to continue learning on my journey knowing that the problem has a solution. 4:04 PM



# Watcher

**An evolving information-retrieval system for exploring claims, discovering sources, and examining the context behind online information.**

## Overview

Watcher is a full-stack information-retrieval project built with Python, JavaScript, and Flask. I designed this system to explore how someone who dislikes misinformation can move beyond a single article claim or search result being the source of truth, leading them to discover additional sources and examine the context surrounding a particular claim they enter within the extracted text of url articles.

The system takes an article URL and a user-provided claim, extracts the article's text, searches for related sources, and extracts relevant textual context for further examination.&#x20;

Rather than automatically declaring information true or false, Watcher aims to make the retrieval process more transparent by giving users access to the sources and passages behind the information they encounter.

## The Problem

Finding information online is relatively easy. Understanding where a claim originates, how different sources discuss it, and what context surrounds it can be considerably more difficult.

I designed Watcher as an exploration of this question that I had after reading a research paper titled&#x20;

"The persuasive potential of AI-paraphrased information at scale" written by UW Seattle researcher Saloni Dash et al:

**How might we make it easier for people to discover and examine the information surrounding claims they encounter online so that they are less likely to be persuaded by misinformation?**

## How It Works

As of 11/29/2026, this prototype has a linear workflow:

1. **User Input:** The user provides an article URL and a claim they want to investigate.
2. **Content Extraction:** The system retrieves and extracts the original article's text.
3. **Source Discovery:** SerpAPI is used to search for additional webpages related to the submitted claim.
4. **Content Retrieval:** The system retrieves discovered webpages and attempts to extract their textual content.
5. **Context Extraction:** The system searches extracted content for the submitted claim and retrieves surrounding text when an exact match is found.

## Technology Stack

| Technology                                                         | Purpose                               |
| ------------------------------------------------------------------ | ------------------------------------- |
| Python                                                             | Core application logic                |
| Flask                                                              | Backend application and API endpoints |
| SerpAPI                                                            | Search engine result retrieval        |
| Trafilatura                                                        | Webpage content extraction            |
| Requests                                                           | HTTP requests and response handling   |
| BeautifulSoup4 - recently replaced by Trafilatura for URL parsing  | HTML parsing                          |
| HTML / CSS / JavaScript                                            | Frontend interface                    |

## Engineering Challenges & Exploration

I would say Watcher is an ever-evolving project. Some of its most important development work involves understanding the limitations of retrieving information from the web.

Areas explored include:

- **URL normalization:** Identifying duplicate sources despite differences in URL formatting that are stored inside a set in Python.
- **HTTP redirects:** Handling webpages that redirect before their content can be retrieved by watching for specific status codes.
- **Content extraction failures:** Investigating inaccessible webpages, CAPTCHA responses, and non-HTML content.
- **Claim matching:** Understanding the limitations of exact string matching when locating claims in extracted text.
- **Caching:** Exploring ways to avoid repeatedly downloading and extracting the same articles (the set established is an early form of this).
- **Source provenance:** Considering how retrieved passages and their original URLs can remain connected throughout the retrieval process.

## Current Limitations

I think the current limitations are as listed below.

- Related search results are not necessarily evidence supporting or contradicting a claim.
- Watcher leans more toward direct word matching to search for a claim inside an article instead of semantic searching for claim similarities.
- Some webpages restrict SerpAPI from accessing their HTML content.
- Retrieved context requires human examination to see what information the article returned.
- Watcher cannot yet establish a claim's truth or accuracy.

## Future Directions

Potential areas of development include:

- Semantic similarity for identifying relevant passages beyond exact matches.
- Improved source retrieval and content extraction.
- Look into a caching framework like Redis for article storage and caching.
- Potential source provenance and retrieval tracking.
- Separating retrieval, reasoning, and evaluation into distinct stages.

## Project Philosophy

Watcher explores how information systems can help people navigate the increasingly complex web of online information and avoid misinformation stored on webpages.

---

*Watcher is an independently developed, evolving project. Its architecture and capabilities are subject to change as new engineering challenges and research questions emerge.*
