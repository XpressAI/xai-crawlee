<p align="center">
  <a href="https://github.com/XpressAI/xircuits/tree/master/xai_components#xircuits-component-library-list">Component Libraries</a> •
  <a href="https://github.com/XpressAI/xircuits/tree/master/project-templates#xircuits-project-templates-list">Project Templates</a>
  <br>
  <a href="https://xircuits.io/">Docs</a> •
  <a href="https://xircuits.io/docs/Installation">Install</a> •
  <a href="https://xircuits.io/docs/category/tutorials">Tutorials</a> •
  <a href="https://xircuits.io/docs/category/developer-guide">Developer Guides</a> •
  <a href="https://github.com/XpressAI/xircuits/blob/master/CONTRIBUTING.md">Contribute</a> •
  <a href="https://www.xpress.ai/blog/">Blog</a> •
  <a href="https://discord.com/invite/vgEg2ZtxCw">Discord</a>
</p>

<p align="center"><i>Xircuits Component Library to automate web crawling with Crawlee and Playwright.</i></p>

---

## Xircuits Component Library for Crawlee

This library integrates the Crawlee (Python) framework into Xircuits.
It allows building web crawling and scraping workflows visually, using Playwright for browser automation.

With these components, you can crawl, extract, and load data without writing boilerplate code.

---

## Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Main Xircuits Components](#main-xircuits-components)
- [Example Workflow](#example-workflow)
- [Installation](#installation)
- [Requirements](#requirements)

---

## Overview

Crawlee provides an easy way to crawl and extract structured data from websites.
This Xircuits integration simplifies using Crawlee’s Playwright crawler for tasks like:

- Fetching and rendering dynamic pages (SPAs)
- Extracting titles, HTML content, and links
- Storing data as JSON (or CSV directly from Crawlee)
- Running fully headless or interactive crawls

---

## Prerequisites

Before starting, make sure you have:

1. Python 3.9+
2. Xircuits installed and configured
3. Playwright browsers (if not using system browsers), install via:
```
   playwright install
```
---

## Main Xircuits Components

### CrawleePlaywrightFetch

Fetches and crawls web pages using Crawlee’s PlaywrightCrawler.
Supports configurable crawl limits, concurrency, and storage directories.


Inputs (inPorts):

- start_urls: One or more URLs to start crawling from.
- project_path: Directory for saving crawl data (default: ./crawlee_project).
- max_requests_per_crawl: Limit on pages per crawl (default: 10).
- headless: Run in headless mode (default: True).
- export_filename: Export file name (e.g. results.json or results.csv).
- same_domain_only: Restrict crawl to same domain (default: True).
- max_depth: Optional crawl depth limit.
- max_concurrency: Optional concurrency limit.

Outputs (outPorts):

- storage_dir: Path to the run storage directory.
- results_path: Path to the exported results file.

### CrawleeLoadResultsFile

Loads a Crawlee export file (JSON) and returns parsed items.

Inputs (inPorts):

- results_path: Path to the JSON results file.

Outputs (outPorts):

- items: Parsed list of dictionaries containing the crawled data.

---

## Try the Examples

### Crawlee Example

This example demonstrates fetching a dynamic web page using PlaywrightCrawler and saving the extracted data to disk.

---

## Installation

To use this component library, ensure that you have an existing [Xircuits setup](https://xircuits.io/docs/main/Installation). You can then install the Crawlee library using the [component library interface](https://xircuits.io/docs/component-library/installation#installation-using-the-xircuits-library-interface), or through the CLI using:

```
xircuits install crawlee
```

You can also do it manually by cloning and installing it:

```
# base Xircuits directory  
git clone https://github.com/XpressAI/xai-crawlee xai_components/xai-crawlee  
pip install -r xai_components/xai_crawlee/requirements.txt  
```
