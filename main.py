import os
import tkinter as tk
from tkinter import messagebox, ttk

import pandas as pd
from data_collection import (
    fetch_from_api_source_1,
    fetch_from_api_source_2,
    fetch_from_api_source_3,
    fetch_from_scraping_source_1,
    fetch_from_scraping_source_2,
    fetch_from_scraping_source_3,
)
from recommendation import get_smart_recommendations
from visualization import show_visualizations

CSV_FILENAME = "courses.csv"
df = pd.DataFrame()

auto_sync_timer = None


def trigger_visualizations():
    global df
    success = show_visualizations(df)
    if not success:
        messagebox.showwarning(
            "Προσοχή", "Δεν υπάρχουν δεδομένα για οπτικοποίηση. Κάντε πρώτα συλλογή."
        )


def run_collection(silent=False):
    if not silent:
        messagebox.showinfo(
            "Συλλογή Δεδομένων",
            "Η συλλογή ξεκινάει. Παρακαλώ περιμένετε (ελέγξτε το τερματικό).",
        )

    all_courses_data = []
    print("\n--- Ξεκινάει η συλλογή δεδομένων ---")

    all_courses_data.extend(fetch_from_api_source_1())
    all_courses_data.extend(fetch_from_api_source_2())
    all_courses_data.extend(fetch_from_api_source_3())
    all_courses_data.extend(fetch_from_scraping_source_1())
    all_courses_data.extend(fetch_from_scraping_source_2())
    all_courses_data.extend(fetch_from_scraping_source_3())

    if all_courses_data:
        new_df = pd.DataFrame(all_courses_data)
        file_exists = os.path.isfile(CSV_FILENAME)
        try:
            if file_exists:
                existing_df = pd.read_csv(CSV_FILENAME)
                combined_df = pd.concat([existing_df, new_df], ignore_index=True)

                # Αιτιολόγηση Σχεδιασμού: Η χρήση της drop_duplicates διασφαλίζει την ιδιότητα της
                # ταυτοδυναμίας (idempotency) στο σύστημα. Σε περίπτωση πολλαπλών εκτελέσεων συλλογής,
                # αποτρέπεται η μόλυνση του dataset με πανομοιότυπες εγγραφές, διατηρώντας
                # την ακεραιότητα των στατιστικών και των γραφημάτων μας.
                combined_df.drop_duplicates(
                    subset=["Title", "Provider"], keep="first", inplace=True
                )
                courses_added = len(combined_df) - len(existing_df)
                combined_df.to_csv(CSV_FILENAME, index=False, encoding="utf-8")
            else:
                new_df.drop_duplicates(
                    subset=["Title", "Provider"], keep="first", inplace=True
                )
                courses_added = len(new_df)
                new_df.to_csv(CSV_FILENAME, index=False, encoding="utf-8")

            msg = (
                f"Η συλλογή ολοκληρώθηκε! Προστέθηκαν {courses_added} νέα μαθήματα."
                if courses_added > 0
                else "Η συλλογή ολοκληρώθηκε χωρίς νέα μαθήματα."
            )
            print(f"[System] {msg}")

            if not silent:
                messagebox.showinfo("Ολοκλήρωση", msg)

            load_and_refresh_gui()

        except Exception as e:
            if not silent:
                messagebox.showerror("Σφάλμα", f"Σφάλμα κατά την αποθήκευση: {e}")
            print(f"[Error] {e}")
    else:
        if not silent:
            messagebox.showwarning("Προσοχή", "Δεν συλλέχθηκαν νέα δεδομένα.")


# =====================================================================
# 6. Λογική Αυτόματου Χρονικού Προγραμματισμού (BONUS)
# =====================================================================
def scheduled_collection():
    global auto_sync_timer

    print("\n[Auto-Sync] Ξεκινάει η προγραμματισμένη συλλογή...")
    run_collection(silent=True)

    # Αιτιολόγηση Σχεδιασμού: Επιλέχθηκε η μέθοδος .after() του Tkinter αντί της χρήσης threads
    # ή της time.sleep(). Αυτή η προσέγγιση είναι thread-safe και επιτρέπει την εκτέλεση του
    # χρονοπρογραμματισμού (scheduling) απευθείας στο event loop του γραφικού περιβάλλοντος,
    # διασφαλίζοντας ότι το UI δεν θα "παγώσει" (freeze) ενώ αναμένει την επόμενη συλλογή.
    auto_sync_timer = root.after(1800000, scheduled_collection)  # 30 λεπτά


def toggle_auto_sync():
    global auto_sync_timer

    if auto_sync_timer is None:
        btn_sync.config(text="Διακοπή Auto-Sync", bg="#f8d7da")
        print("[System] Ενεργοποιήθηκε η αυτόματη συλλογή.")
        scheduled_collection()
    else:
        root.after_cancel(auto_sync_timer)
        auto_sync_timer = None
        btn_sync.config(text="Ενεργοποίηση Auto-Sync", bg="#cce5ff")
        print("[System] Απενεργοποιήθηκε η αυτόματη συλλογή.")


# =====================================================================
# Συναρτήσεις Γραφικού Περιβάλλοντος (GUI) & Φίλτρων
# =====================================================================
def load_and_refresh_gui():
    global df
    if os.path.exists(CSV_FILENAME):
        df = pd.read_csv(CSV_FILENAME)
    else:
        df = pd.DataFrame(
            columns=[
                "Title",
                "Provider",
                "Category",
                "Difficulty",
                "Cost",
                "Duration",
                "Language",
            ]
        )

    cat_values = (
        ["Όλα"] + list(df["Category"].dropna().unique()) if not df.empty else ["Όλα"]
    )
    diff_values = (
        ["Όλα"] + list(df["Difficulty"].dropna().unique()) if not df.empty else ["Όλα"]
    )
    cost_values = (
        ["Όλα"] + list(df["Cost"].dropna().unique().astype(str))
        if not df.empty
        else ["Όλα"]
    )
    lang_values = (
        ["Όλα"] + list(df["Language"].dropna().unique()) if not df.empty else ["Όλα"]
    )

    combo_cat["values"] = cat_values
    combo_diff["values"] = diff_values
    combo_cost["values"] = cost_values

    rec_combo_cat["values"] = cat_values
    rec_combo_diff["values"] = diff_values
    rec_combo_lang["values"] = lang_values

    reset_filters()


def populate_tree(data_to_show):
    for item in tree.get_children():
        tree.delete(item)
    for _, row in data_to_show.iterrows():
        tree.insert("", tk.END, values=list(row))


def apply_filters():
    global df
    filtered_df = df.copy()
    if combo_cat.get() != "Όλα":
        filtered_df = filtered_df[filtered_df["Category"] == combo_cat.get()]
    if combo_diff.get() != "Όλα":
        filtered_df = filtered_df[filtered_df["Difficulty"] == combo_diff.get()]
    if combo_cost.get() != "Όλα":
        filtered_df = filtered_df[filtered_df["Cost"].astype(str) == combo_cost.get()]

    populate_tree(filtered_df)


def reset_filters():
    global df
    combo_cat.set("Όλα")
    combo_diff.set("Όλα")
    combo_cost.set("Όλα")
    populate_tree(df)


def export_data():
    items = tree.get_children()
    if not items:
        messagebox.showwarning("Προσοχή", "Δεν υπάρχουν δεδομένα για εξαγωγή.")
        return
    data = []
    for item in items:
        data.append(tree.item(item)["values"])
    export_df = pd.DataFrame(
        data,
        columns=[
            "Title",
            "Provider",
            "Category",
            "Difficulty",
            "Cost",
            "Duration",
            "Language",
        ],
    )
    export_df.to_csv("exported_courses.csv", index=False, encoding="utf-8")
    messagebox.showinfo(
        "Επιτυχία", "Τα δεδομένα αποθηκεύτηκαν στο 'exported_courses.csv'"
    )


def generate_recommendations_ui():
    global df
    cat = rec_combo_cat.get()
    diff = rec_combo_diff.get()
    lang = rec_combo_lang.get()
    max_c = entry_max_cost.get().strip()

    top_3, status = get_smart_recommendations(
        df,
        category=cat,
        difficulty=diff,
        language=lang,
        max_cost=max_c if max_c else None,
    )

    for item in rec_tree.get_children():
        rec_tree.delete(item)

    if status != "Success":
        messagebox.showwarning("Πληροφορία", status)
        return

    for _, row in top_3.iterrows():
        rec_tree.insert(
            "",
            tk.END,
            values=[
                row["Title"],
                row["Provider"],
                row["Category"],
                row["Cost"],
                row["Duration"],
                row["Composite_Score"],
            ],
        )


# =====================================================================
# Στήσιμο Κεντρικού Παραθύρου Tkinter
# =====================================================================
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Κωνσταντίνος Ζωρόπουλος - Εργασία Python")
    root.geometry("1000x750")

    frame_top = tk.Frame(root)
    frame_top.pack(pady=10)

    tk.Button(
        frame_top,
        text="Συλλογή Δεδομένων",
        command=lambda: run_collection(silent=False),
        bg="#e0e0e0",
    ).pack(side=tk.LEFT, padx=5)
    tk.Button(
        frame_top,
        text="Εμφάνιση Γραφημάτων",
        command=trigger_visualizations,
        bg="#e0e0e0",
    ).pack(side=tk.LEFT, padx=5)
    tk.Button(frame_top, text="Εξαγωγή σε CSV", command=export_data, bg="#e0e0e0").pack(
        side=tk.LEFT, padx=5
    )

    btn_sync = tk.Button(
        frame_top,
        text="Ενεργοποίηση Auto-Sync",
        command=toggle_auto_sync,
        bg="#cce5ff",
        font=("Arial", 9, "bold"),
    )
    btn_sync.pack(side=tk.LEFT, padx=25)

    frame_filters = tk.Frame(root)
    frame_filters.pack(pady=5)

    tk.Label(frame_filters, text="Κατηγορία:").pack(side=tk.LEFT)
    combo_cat = ttk.Combobox(frame_filters, state="readonly", width=12)
    combo_cat.pack(side=tk.LEFT, padx=5)

    tk.Label(frame_filters, text="Δυσκολία:").pack(side=tk.LEFT)
    combo_diff = ttk.Combobox(frame_filters, state="readonly", width=10)
    combo_diff.pack(side=tk.LEFT, padx=5)

    tk.Label(frame_filters, text="Κόστος:").pack(side=tk.LEFT)
    combo_cost = ttk.Combobox(frame_filters, state="readonly", width=8)
    combo_cost.pack(side=tk.LEFT, padx=5)

    tk.Button(frame_filters, text="Εφαρμογή", command=apply_filters, bg="#d4edda").pack(
        side=tk.LEFT, padx=10
    )
    tk.Button(
        frame_filters, text="Επαναφορά", command=reset_filters, bg="#f8d7da"
    ).pack(side=tk.LEFT)

    columns = (
        "Title",
        "Provider",
        "Category",
        "Difficulty",
        "Cost",
        "Duration",
        "Language",
    )
    tree = ttk.Treeview(root, columns=columns, show="headings", height=8)
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=120)
    tree.pack(fill=tk.BOTH, expand=False, padx=10, pady=5)

    frame_rec = tk.LabelFrame(
        root,
        text=" 5. Μηχανή Έξυπνων Συστάσεων (Recommendation Engine) ",
        font=("Arial", 10, "bold"),
        fg="blue",
        padx=10,
        pady=10,
    )
    frame_rec.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    frame_rec_inputs = tk.Frame(frame_rec)
    frame_rec_inputs.pack(fill=tk.X, pady=5)

    tk.Label(frame_rec_inputs, text="Κατηγορία:").pack(side=tk.LEFT, padx=2)
    rec_combo_cat = ttk.Combobox(frame_rec_inputs, state="readonly", width=12)
    rec_combo_cat.pack(side=tk.LEFT, padx=5)

    tk.Label(frame_rec_inputs, text="Δυσκολία:").pack(side=tk.LEFT, padx=2)
    rec_combo_diff = ttk.Combobox(frame_rec_inputs, state="readonly", width=10)
    rec_combo_diff.pack(side=tk.LEFT, padx=5)

    tk.Label(frame_rec_inputs, text="Γλώσσα:").pack(side=tk.LEFT, padx=2)
    rec_combo_lang = ttk.Combobox(frame_rec_inputs, state="readonly", width=10)
    rec_combo_lang.pack(side=tk.LEFT, padx=5)

    tk.Label(frame_rec_inputs, text="Μέγιστο Κόστος (€):").pack(side=tk.LEFT, padx=2)
    entry_max_cost = tk.Entry(frame_rec_inputs, width=8)
    entry_max_cost.pack(side=tk.LEFT, padx=5)

    tk.Button(
        frame_rec_inputs,
        text="Υπολογισμός 3 Βέλτιστων",
        command=generate_recommendations_ui,
        bg="#cfe2ff",
        font=("Arial", 9, "bold"),
    ).pack(side=tk.LEFT, padx=15)

    rec_columns = (
        "Title",
        "Provider",
        "Category",
        "Cost",
        "Duration",
        "Composite Score",
    )
    rec_tree = ttk.Treeview(frame_rec, columns=rec_columns, show="headings", height=3)
    for col in rec_columns:
        rec_tree.heading(col, text=col)
        rec_tree.column(col, width=130)
    rec_tree.pack(fill=tk.BOTH, expand=True, pady=5)

    load_and_refresh_gui()
    root.mainloop()
