import numpy as np
import pandas as pd


def get_smart_recommendations(
    df,
    category="Όλα",
    difficulty="Όλα",
    language="Όλα",
    max_cost=None,
    w_duration=0.6,
    w_cost=0.4,
):
    if df.empty:
        return (
            pd.DataFrame(),
            "Το αρχείο δεδομένων είναι κενό. Παρακαλώ πραγματοποιήστε πρώτα συλλογή δεδομένων.",
        )

    filtered_df = df.copy()

    if category != "Όλα":
        filtered_df = filtered_df[filtered_df["Category"] == category]
    if difficulty != "Όλα":
        filtered_df = filtered_df[filtered_df["Difficulty"] == difficulty]
    if language != "Όλα":
        filtered_df = filtered_df[filtered_df["Language"] == language]
    if max_cost is not None and max_cost != "":
        try:
            filtered_df = filtered_df[filtered_df["Cost"] <= float(max_cost)]
        except ValueError:
            return pd.DataFrame(), "Μη έγκυρη τιμή μέγιστου κόστους."

    if filtered_df.empty:
        return (
            pd.DataFrame(),
            "Δεν βρέθηκαν μαθήματα που να ικανοποιούν τα επιλεγμένα κριτήρια.",
        )

    filtered_df["Duration"] = filtered_df["Duration"].replace(0.0, np.nan)

    # Αιτιολόγηση Σχεδιασμού: Αν σε κάποιο μάθημα λείπει η Διάρκεια (NaN), ο αλγόριθμος
    # τη συμπληρώνει δυναμικά με τη διάμεσο (median) των υπόλοιπων φιλτραρισμένων μαθημάτων.
    # Αυτό εξασφαλίζει στατιστική ουδετερότητα, ώστε το μάθημα να μην ευνοηθεί τεχνητά
    # αλλά ούτε και να αποκλειστεί άδικα από την κατάταξη (Fault Tolerance).
    if filtered_df["Duration"].isnull().any():
        median_duration = filtered_df["Duration"].median()
        if pd.isna(median_duration) or median_duration <= 0:
            median_duration = 10.0
        filtered_df["Duration"] = filtered_df["Duration"].fillna(median_duration)

    if filtered_df["Cost"].isnull().any():
        filtered_df["Cost"] = filtered_df["Cost"].fillna(0.0)

    max_dur = filtered_df["Duration"].max()
    min_dur = filtered_df["Duration"].min()
    denom_dur = max_dur - min_dur
    filtered_df["Norm_Duration"] = filtered_df["Duration"].apply(
        lambda x: (x - min_dur) / denom_dur if denom_dur > 0 else 1.0
    )

    max_c = filtered_df["Cost"].max()
    min_c = filtered_df["Cost"].min()
    denom_cost = max_c - min_c
    filtered_df["Norm_Cost"] = filtered_df["Cost"].apply(
        lambda x: 1.0 - ((x - min_c) / denom_cost) if denom_cost > 0 else 1.0
    )

    # Αιτιολόγηση Σχεδιασμού Βαρών: Επιλέχθηκε η απόδοση μεγαλύτερης βαρύτητας στη Διάρκεια (60%)
    # έναντι του Κόστους (40%). Η χρονική διάρκεια υποδηλώνει μεγαλύτερο βάθος ύλης και πληρότητα
    # εκπαιδευτικού περιεχομένου (υψηλότερο Return on Investment για τον φοιτητή), ενώ η παράμετρος
    # του κόστους ελέγχεται ήδη αποτελεσματικά από το ανώτατο χρηματικό όριο (max_cost) που θέτει ο χρήστης.
    filtered_df["Composite_Score"] = (w_duration * filtered_df["Norm_Duration"]) + (
        w_cost * filtered_df["Norm_Cost"]
    )

    filtered_df["Composite_Score"] = filtered_df["Composite_Score"].round(3)

    top_3 = filtered_df.sort_values(by="Composite_Score", ascending=False).head(3)

    return top_3, "Success"
