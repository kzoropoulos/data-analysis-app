import random
import re

# Αιτιολόγηση Σχεδιασμού: Η χρήση δομών δεδομένων τύπου λεξικού (dictionary) για την
# κανονικοποίηση επιλέχθηκε έναντι των πολλαπλών δομών if/elif, διότι προσφέρει
# πολυπλοκότητα O(1) στην αναζήτηση και καθιστά τον κώδικα δυναμικά επεκτάσιμο
# σε περίπτωση προσθήκης νέων πηγών δεδομένων με διαφορετική ορολογία.
DIFFICULTY_MAP = {
    "Beginner": "Εύκολο",
    "Level 1": "Εύκολο",
    "Introductory": "Εύκολο",
    "Intermediate": "Μεσαίο",
    "Advanced": "Δύσκολο",
    "Hard": "Δύσκολο",
}

CATEGORY_MAP = {
    "Data Science": "Πληροφορική",
    "Computer Science": "Πληροφορική",
    "Web Development": "Πληροφορική",
    "Business": "Διοίκηση",
    "Finance": "Οικονομικά",
    "History": "Ιστορία",
    "Art": "Τέχνες",
    "Science": "Θετικές Επιστήμες",
}

LANGUAGE_MAP = {
    "en": "English",
    "english": "English",
    "en-us": "English",
}


# Αιτιολόγηση Σχεδιασμού: Η χρήση της μεθόδου .get() διασφαλίζει την εύρυθμη λειτουργία
# του προγράμματος παρέχοντας default τιμές ("Άγνωστο", "Άλλη") σε περίπτωση που
# προκύψει κάποια μη καταχωρημένη κατηγορία κατά τη συλλογή (Fault Tolerance).
def normalize_data(difficulty, category, language):

    norm_diff = DIFFICULTY_MAP.get(difficulty, "Άγνωστο")
    norm_cat = CATEGORY_MAP.get(category, "Άλλη")
    norm_lang = LANGUAGE_MAP.get(str(language).lower(), language)
    return norm_diff, norm_cat, norm_lang


# Αιτιολόγηση Σχεδιασμού: Βοηθητική συνάρτηση (Helper function) για ασφαλή
# μετατροπή ακάθαρτων δεδομένων σε float. Χρησιμοποιεί regular expressions
# για να κρατήσει μόνο ψηφία και υποδιαστολές, αποτρέποντας ValueErrors
# αν το κόστος π.χ. έρθει ως "$150" ή "Free".
def safe_float(value, default=0.0):

    try:
        clean_value = re.sub(r"[^\d.]", "", str(value))
        return float(clean_value) if clean_value else default
    except ValueError:
        return default


# Αιτιολόγηση Σχεδιασμού: Η δημιουργία εγγραφών (records) συγκεντρώθηκε σε αυτή
# τη συνάρτηση (Αρχή DRY - Don't Repeat Yourself) για να διασφαλιστεί η απόλυτη
# δομική ομοιογένεια του τελικού dataset πριν τη μετατροπή του σε DataFrame.
def build_course_record(
    title, provider, category, difficulty, cost, duration, language
):

    norm_diff, norm_cat, norm_lang = normalize_data(difficulty, category, language)

    final_cost = safe_float(cost)
    final_duration = safe_float(duration)

    return {
        "Title": title,
        "Provider": provider,
        "Category": norm_cat,
        "Difficulty": norm_diff,
        "Cost": final_cost,
        "Duration": final_duration,
        "Language": norm_lang,
    }
