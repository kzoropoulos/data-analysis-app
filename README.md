# Online Course Aggregator and Recommendation System

## Overview
This repository contains a Python-based hybrid data collection system that aggregates educational course data from multiple internet sources. It features an automated normalization pipeline, a Graphical User Interface (GUI), and a recommendation engine utilizing a composite scoring algorithm to evaluate and suggest courses based on user-defined parameters.

## Features
*   **Hybrid Data Integration:** Retrieves data from 6 independent sources.
    *   **APIs:** Coursera (API v1), OpenLibrary Search API, iTunes U / Apple Podcasts API.
    *   **Web Scraping:** The Open University (OpenLearn), ClassCentral, Saylor Academy.
*   **Data Normalization:** Employs mapping dictionaries to standardize heterogeneous category and difficulty fields into a uniform schema.
*   **Recommendation Engine:** Computes a composite score prioritizing duration (60% weight) and cost (40% weight). Dynamically handles missing values via median imputation. Returns the top 3 optimal course suggestions.
*   **Graphical User Interface:** Built with Tkinter, providing data filtering, visualization triggers, and an automated synchronization mechanism (`Auto-Sync`) that updates records every 30 minutes.
*   **Data Visualization:** Implements Matplotlib for statistical analysis, including bar charts (top duration), pie charts (difficulty distribution), and line plots (cost-to-duration correlation).
*   **Anti-Bot & Error Handling:** Utilizes `cloudscraper` to bypass 403 Forbidden responses. Incorporates isolated `try-except` blocks per source to ensure system stability during individual scraper failures. Regex-based parsing (`safe_float`) ensures robust cost data extraction.

## Architecture
*   `main.py`: Initializes the application, GUI event loop, and data visualization bindings.
*   `data_collection.py`: Executes HTTP requests and DOM parsing (BeautifulSoup) for data extraction.
*   `utils.py`: Contains normalization logic, mapping dictionaries, and data cleaning functions.
*   `recommendation.py`: Executes the Min-Max normalization and composite scoring algorithms.

## Dependencies
*   `requests`
*   `beautifulsoup4`
*   `cloudscraper`
*   `pandas`
*   `numpy`
*   `matplotlib`
*   `tkinter` (Python Standard Library)

## Data Storage
Extracted records are appended persistently to `courses.csv`. Idempotency is maintained via duplicate removal (`drop_duplicates()`) based on course title and educational provider.

