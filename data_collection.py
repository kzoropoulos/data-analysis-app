import cloudscraper
import requests
from bs4 import BeautifulSoup
from utils import build_course_record


# Αιτιολόγηση Σχεδιασμού (Γενική για Συλλογή): Σε συστήματα άντλησης δεδομένων (ETL),
# η αρχιτεκτονική απαιτεί την απομόνωση κάθε πηγής σε ανεξάρτητο try-except block.
# Έτσι, η ενδεχόμενη κατάρρευση ενός API ή η αλλαγή της DOM δομής μιας ιστοσελίδας
# (scraping) δεν προκαλεί διακοπή ολόκληρου του pipeline συλλογής.
def fetch_from_api_source_1():
    source_name = "API_Coursera"
    courses = []
    try:
        url = "https://api.coursera.org/api/courses.v1"
        params = {"fields": "description,primaryLanguages,domainTypes", "limit": 3}
        response = requests.get(url, params=params)
        response.raise_for_status()

        elements = response.json().get("elements", [])
        for item in elements:
            record = build_course_record(
                title=item.get("name", "Άγνωστος Τίτλος"),
                provider="Coursera",
                category="Computer Science",
                difficulty="Άγνωστο",
                cost=0.0,
                duration=0.0,
                language=item.get("primaryLanguages", ["English"])[0],
            )
            courses.append(record)

        print(f"[{source_name}] Status: Success")
        return courses
    except Exception as e:
        print(f"[{source_name}] Status: Failed - Error: {e}")
        return []


def fetch_from_api_source_2():
    source_name = "API_OpenLibrary"
    courses = []
    try:
        url = "https://openlibrary.org/search.json"
        params = {"q": "history", "limit": 3}
        response = requests.get(url, params=params)
        response.raise_for_status()

        docs = response.json().get("docs", [])
        for item in docs:
            record = build_course_record(
                title=item.get("title", "Άγνωστος Τίτλος"),
                provider="Open Library",
                category="History",
                difficulty="Άγνωστο",
                cost=0.0,
                duration=0.0,
                language="English",
            )
            courses.append(record)

        print(f"[{source_name}] Status: Success")
        return courses
    except Exception as e:
        print(f"[{source_name}] Status: Failed - Error: {e}")
        return []


def fetch_from_api_source_3():
    source_name = "API_iTunes_U"
    courses = []
    try:
        url = "https://itunes.apple.com/search"
        params = {"term": "finance course", "media": "podcast", "limit": 3}
        response = requests.get(url, params=params)
        response.raise_for_status()

        results = response.json().get("results", [])
        for item in results:
            millis = item.get("trackTimeMillis", 0)
            duration_hours = round(millis / 3600000, 1) if millis > 0 else 0.0

            record = build_course_record(
                title=item.get("collectionName", "Άγνωστος Τίτλος"),
                provider=item.get("artistName", "Apple Podcasts"),
                category="Finance",
                difficulty="Άγνωστο",
                cost=item.get("collectionPrice", 0.0),
                duration=duration_hours,
                language="English",
            )
            courses.append(record)

        print(f"[{source_name}] Status: Success")
        return courses
    except Exception as e:
        print(f"[{source_name}] Status: Failed - Error: {e}")
        return []


def fetch_from_scraping_source_1():
    source_name = "Scraping_OpenLearn"
    courses = []
    try:
        scraper = cloudscraper.create_scraper()
        url = "https://www.open.edu/openlearn/digital/free-courses"

        response = scraper.get(url)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        course_cards = soup.find_all("div", class_="ser-grid")[:3]

        for card in course_cards:
            title_elem = card.find("h3")

            record = build_course_record(
                title=title_elem.text.strip() if title_elem else "Άγνωστος Τίτλος",
                provider="The Open University",
                category="Education",
                difficulty="Άγνωστο",
                cost=0.0,
                duration=0.0,
                language="English",
            )
            courses.append(record)

        print(f"[{source_name}] Status: Success")
        return courses
    except Exception as e:
        print(f"[{source_name}] Status: Failed - Error: {e}")
        return []


def fetch_from_scraping_source_2():
    source_name = "Scraping_ClassCentral"
    courses = []
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        url = "https://www.classcentral.com/subject/cs"

        response = requests.get(url, headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        course_cards = soup.find_all("li", class_="course-list-course")[:3]
        for card in course_cards:
            title_elem = card.find("h2", itemprop="name")
            provider_elem = card.find("a", class_="color-charcoal")

            record = build_course_record(
                title=title_elem.text.strip() if title_elem else "Άγνωστος Τίτλος",
                provider=provider_elem.text.strip()
                if provider_elem
                else "Άγνωστος Πάροχος",
                category="Computer Science",
                difficulty="Άγνωστο",
                cost=0.0,
                duration=0.0,
                language="English",
            )
            courses.append(record)

        print(f"[{source_name}] Status: Success")
        return courses
    except Exception as e:
        print(f"[{source_name}] Status: Failed - Error: {e}")
        return []


def fetch_from_scraping_source_3():
    source_name = "Scraping_Saylor"
    courses = []
    try:
        scraper = cloudscraper.create_scraper()
        url = "https://learn.saylor.org/course/index.php?categoryid=9"

        response = scraper.get(url)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        course_cards = soup.find_all("div", class_="courses-card")[:3]

        for card in course_cards:
            link_elem = card.find("a")
            raw_title = link_elem.get("title") if link_elem else "Άγνωστος Τίτλος"

            record = build_course_record(
                title=raw_title.strip() if raw_title else "Άγνωστος Τίτλος",
                provider="Saylor Academy",
                category="Computer Science",
                difficulty="Άγνωστο",
                cost=0.0,
                duration=0.0,
                language="English",
            )
            courses.append(record)

        print(f"[{source_name}] Status: Success")
        return courses
    except Exception as e:
        print(f"[{source_name}] Status: Failed - Error: {e}")
        return []
