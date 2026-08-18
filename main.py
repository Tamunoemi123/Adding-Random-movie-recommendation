import time
import pandas as pd
from textblob import TextBlob
from colorama import init, Fore

# Init colors
init(autoreset=True)

# Load CSV
try:
    df = pd.read_csv("imdb_top_1000.csv")
except FileNotFoundError:
    print(Fore.RED + "Error: The file 'imdb_top_1000.csv' was not found.")
    raise SystemExit


# Unique genres
genres = sorted({
    g.strip()
    for xs in df["Genre"].dropna().str.split(", ")
    for g in xs
})


def dots():
    """Prints ... with delay."""
    for _ in range(3):
        print(Fore.YELLOW + ".", end="", flush=True)
        time.sleep(0.5)
    print()


def senti(p):
    """Convert polarity into a sentiment label."""
    return (
        "Positive 😊" if p > 0
        else "Negative 😞" if p < 0
        else "Neutral 😐"
    )


def recommend(genre=None, mood=None, rating=None, n=5):
    """
    Filter movies by genre and rating, then analyze
    the Overview sentiment.
    """

    # Start with complete dataframe
    d = df.copy()

    # Filter by genre
    if genre:
        d = d[
            d["Genre"].str.contains(
                genre,
                case=False,
                na=False
            )
        ]

    # Filter by rating
    if rating is not None:
        d = d[d["IMDB_Rating"] >= rating]

    # Check if movies exist
    if d.empty:
        return "No suitable movie recommendations found."

    # Shuffle results
    d = d.sample(frac=1).reset_index(drop=True)

    # If mood exists, only accept non-negative sentiment
    need_nonneg = bool(mood)

    recommendations = []

    for _, row in d.iterrows():

        # Skip movies without an overview
        if pd.isna(row["Overview"]):
            continue

        # Calculate polarity
        overview = str(row["Overview"])
        pol = TextBlob(overview).sentiment.polarity

        # If mood was entered, prefer positive/non-negative movies
        if not need_nonneg or pol >= 0:
            recommendations.append(
                (row["Series_Title"], pol)
            )

        # Stop after n movies
        if len(recommendations) == n:
            break

    if not recommendations:
        return "No suitable movie recommendations found."

    return recommendations


def show(recs, name):
    """Display movie recommendations."""

    print(f"\n🍿 AI-Analyzed Movie Recommendations for {name}:")

    for i, (title, p) in enumerate(recs, 1):
        print(
            f"{i}. 🎥 {title} "
            f"(Polarity: {p:.2f}, {senti(p)})"
        )


def get_genre():
    """Display genres and ask user to select one."""

    print("\nAvailable Genres:")

    for i, genre in enumerate(genres, 1):
        print(f"{i}. {genre}")

    while True:

        choice = input(
            "\nEnter genre number or name: "
        ).strip()

        # User entered a number
        if choice.isdigit():

            number = int(choice)

            if 1 <= number <= len(genres):
                return genres[number - 1]

        # User entered genre name
        for genre in genres:
            if choice.lower() == genre.lower():
                return genre

        print("Invalid input. Try again.\n")


def get_rating():
    """Ask user for an IMDb rating."""

    while True:

        choice = input(
            "\nEnter minimum IMDb rating (7.6-9.3) or 'skip': "
        ).strip().lower()

        # Skip rating filter
        if choice == "skip":
            return None

        try:
            rating = float(choice)

            if 7.6 <= rating <= 9.3:
                return rating

            print("Rating out of range. Try again.\n")

        except ValueError:
            print("Invalid input. Try again.\n")


# ============================================================
# MAIN PROGRAM
# ============================================================

print("\n🎬 Welcome to the AI Movie Recommendation System! 🎬")

name = input("What is your name? ").strip()

print(f"\nHello, {name}! 👋")

print("\n🔍 Let's find movies that match your preferences.")

# Select genre
genre = get_genre()

# Ask about mood
mood = input(
    "\nHow are you feeling today? "
    "(e.g., happy, excited, relaxed, sad): "
).strip()

# Analyze mood
print("\nAnalyzing mood", end="")
dots()

mood_polarity = TextBlob(mood).sentiment.polarity

print(
    f"Mood polarity: {mood_polarity:.2f} "
    f"({senti(mood_polarity)})"
)

# Select rating
rating = get_rating()

# Find movies
print(f"\nFinding movies for {name}", end="")
dots()

# Get recommendations
recs = recommend(
    genre=genre,
    mood=mood,
    rating=rating,
    n=5
)

# Display recommendations
if isinstance(recs, str):
    print(Fore.RED + recs)
else:
    show(recs, name)


# More recommendations loop
while True:

    choice = input(
        "\nWould you like more recommendations? (yes/no): "
    ).strip().lower()

    if choice == "no":

        print(
            f"\n🍿 Enjoy your movies, {name}! "
            "Have a great time! 🎬"
        )
        break

    elif choice == "yes":

        print("\nFinding more movies", end="")
        dots()

        recs = recommend(
            genre=genre,
            mood=mood,
            rating=rating,
            n=5
        )

        if isinstance(recs, str):
            print(Fore.RED + recs)
        else:
            show(recs, name)

    else:
        print("Invalid choice. Please enter yes or no.")