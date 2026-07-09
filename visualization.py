import matplotlib.pyplot as plt


def show_visualizations(df):
    if df.empty:
        return False

    # Αιτιολόγηση Σχεδιασμού: Η χρήση .nlargest() της Pandas είναι ο πιο αποδοτικός
    # τρόπος να βρούμε τα 5 μαθήματα με τη μεγαλύτερη διάρκεια αποφεύγοντας πολύπλοκες
    # δομές ταξινόμησης (sorting).
    top_5_duration = df.nlargest(5, "Duration")

    fig, axes = plt.subplots(1, 3, figsize=(16, 6))
    fig.canvas.manager.set_window_title("Στατιστικά Μαθημάτων")

    short_titles = [
        title[:15] + "..." if len(title) > 15 else title
        for title in top_5_duration["Title"]
    ]
    axes[0].bar(
        short_titles,
        top_5_duration["Duration"],
        color="skyblue",
        edgecolor="black",
        label="Διάρκεια (Ωρες)",
    )
    axes[0].set_title("Top 5 Μαθήματα σε Διάρκεια")
    axes[0].set_xlabel("Τίτλος Μαθήματος")
    axes[0].set_ylabel("Διάρκεια (ώρες)")
    axes[0].tick_params(axis="x", rotation=45)
    axes[0].legend(loc="upper right")

    # Αιτιολόγηση Σχεδιασμού: Το .value_counts() ομαδοποιεί άμεσα τα δεδομένα και
    # μετράει τη συχνότητα εμφάνισης του κάθε επιπέδου δυσκολίας.
    difficulty_counts = df["Difficulty"].value_counts()

    colors = ["#ff9999", "#66b3ff", "#99ff99", "#d3d3d3", "#ffcc99"][
        : len(difficulty_counts)
    ]

    axes[1].pie(
        difficulty_counts,
        labels=difficulty_counts.index,
        autopct="%1.1f%%",
        startangle=140,
        colors=colors,
    )
    axes[1].set_title("Κατανομή Δυσκολίας")

    top_5_sorted = top_5_duration.sort_values(by="Duration")
    axes[2].plot(
        top_5_sorted["Duration"],
        top_5_sorted["Cost"],
        marker="o",
        color="red",
        linestyle="-",
        linewidth=2,
    )
    axes[2].set_title("Συσχέτιση Κόστους - Διάρκειας\n(Για τα 5 μακρύτερα μαθήματα)")
    axes[2].set_xlabel("Διάρκεια (ώρες)")
    axes[2].set_ylabel("Κόστος (€)")
    axes[2].grid(True, linestyle="--", alpha=0.7)

    # Αιτιολόγηση Σχεδιασμού: Το tight_layout() διασφαλίζει ότι τα γραφήματα,
    # οι τίτλοι και οι άξονες δεν θα επικαλύπτονται (overlapping) μεταξύ τους.
    plt.tight_layout()
    plt.show()
    return True
