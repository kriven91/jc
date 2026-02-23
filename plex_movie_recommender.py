#!/usr/bin/env python3
"""
Plex Movie Recommender
Pose 5 questions à l'utilisateur et recommande un film de sa bibliothèque Plex
en utilisant l'IA Claude d'Anthropic.
"""

import os
import sys
from plexapi.server import PlexServer
import anthropic

# ── Configuration ────────────────────────────────────────────────────────────

PLEX_URL   = os.environ.get("PLEX_URL", "http://localhost:32400")
PLEX_TOKEN = os.environ.get("PLEX_TOKEN", "")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

# ── Questions ────────────────────────────────────────────────────────────────

QUESTIONS = [
    {
        "id": "genre",
        "question": "1️⃣  Quel genre de film vous attire ce soir ?",
        "choices": [
            ("1", "Action / Aventure"),
            ("2", "Comédie"),
            ("3", "Drame"),
            ("4", "Science-Fiction / Fantasy"),
            ("5", "Horreur / Thriller"),
            ("6", "Animation / Famille"),
            ("7", "Documentaire"),
            ("8", "Peu importe"),
        ],
    },
    {
        "id": "mood",
        "question": "2️⃣  Quelle ambiance recherchez-vous ?",
        "choices": [
            ("1", "Légère et détendue (feel-good)"),
            ("2", "Intense et haletante"),
            ("3", "Romantique et émouvante"),
            ("4", "Épique et spectaculaire"),
            ("5", "Réfléchie et profonde"),
            ("6", "Peu importe"),
        ],
    },
    {
        "id": "duration",
        "question": "3️⃣  Combien de temps avez-vous devant vous ?",
        "choices": [
            ("1", "Moins de 90 minutes"),
            ("2", "90 à 120 minutes"),
            ("3", "Plus de 2 heures, pas de problème"),
            ("4", "Peu importe"),
        ],
    },
    {
        "id": "era",
        "question": "4️⃣  Avez-vous une préférence pour l'époque du film ?",
        "choices": [
            ("1", "Classiques (avant 1980)"),
            ("2", "Années 80-90"),
            ("3", "Années 2000"),
            ("4", "Films récents (2010 et après)"),
            ("5", "Peu importe"),
        ],
    },
    {
        "id": "rating",
        "question": "5️⃣  Quel niveau de public visez-vous ?",
        "choices": [
            ("1", "Tout public / Famille"),
            ("2", "Adolescents et adultes"),
            ("3", "Adultes seulement"),
            ("4", "Peu importe"),
        ],
    },
]

# ── Helpers ───────────────────────────────────────────────────────────────────

def ask_question(q: dict) -> str:
    """Affiche une question et retourne la réponse textuelle choisie."""
    print(f"\n{q['question']}")
    for key, label in q["choices"]:
        print(f"   [{key}] {label}")

    valid_keys = {k for k, _ in q["choices"]}
    while True:
        answer = input("Votre choix : ").strip()
        if answer in valid_keys:
            label = dict(q["choices"])[answer]
            print(f"   → {label}")
            return label
        print(f"   ⚠  Veuillez entrer un numéro parmi {sorted(valid_keys)}.")


def fetch_plex_movies(max_movies: int = 200) -> list[dict]:
    """Récupère les films de la bibliothèque Plex."""
    if not PLEX_TOKEN:
        print("⚠  PLEX_TOKEN non défini. Utilisation de données de démonstration.")
        return _demo_movies()

    try:
        plex = PlexServer(PLEX_URL, PLEX_TOKEN)
        movies = []
        for section in plex.library.sections():
            if section.type == "movie":
                for movie in section.all()[:max_movies]:
                    duration_min = (movie.duration or 0) // 60000
                    movies.append({
                        "title":    movie.title,
                        "year":     movie.year or "?",
                        "genres":   ", ".join(g.tag for g in (movie.genres or [])),
                        "duration": f"{duration_min} min" if duration_min else "?",
                        "rating":   movie.contentRating or "?",
                        "summary":  (movie.summary or "")[:200],
                        "score":    movie.audienceRating or movie.rating or "?",
                    })
        if not movies:
            print("⚠  Aucun film trouvé dans Plex. Utilisation de données de démonstration.")
            return _demo_movies()
        print(f"✅  {len(movies)} film(s) chargé(s) depuis Plex.")
        return movies
    except Exception as exc:
        print(f"⚠  Impossible de se connecter à Plex ({exc}). Utilisation de données de démonstration.")
        return _demo_movies()


def _demo_movies() -> list[dict]:
    """Films de démonstration quand Plex n'est pas disponible."""
    return [
        {"title": "Inception",          "year": 2010, "genres": "Science-Fiction, Thriller", "duration": "148 min", "rating": "PG-13", "summary": "Un voleur s'infiltre dans les rêves pour implanter une idée.", "score": 8.8},
        {"title": "The Dark Knight",    "year": 2008, "genres": "Action, Crime",              "duration": "152 min", "rating": "PG-13", "summary": "Batman affronte le Joker à Gotham.",                             "score": 9.0},
        {"title": "Parasite",           "year": 2019, "genres": "Drame, Thriller",            "duration": "132 min", "rating": "R",     "summary": "Une famille pauvre s'infiltre chez des riches.",               "score": 8.6},
        {"title": "Toy Story",          "year": 1995, "genres": "Animation, Famille",         "duration": "81 min",  "rating": "G",     "summary": "Les jouets prennent vie quand les humains s'en vont.",         "score": 8.3},
        {"title": "La La Land",         "year": 2016, "genres": "Comédie musicale, Romance",  "duration": "128 min", "rating": "PG-13", "summary": "Un musicien et une actrice tombent amoureux à Los Angeles.",   "score": 8.0},
        {"title": "Get Out",            "year": 2017, "genres": "Horreur, Thriller",          "duration": "104 min", "rating": "R",     "summary": "Un Noir rencontre la famille blanche de sa petite amie.",     "score": 7.7},
        {"title": "Forrest Gump",       "year": 1994, "genres": "Drame, Romance",             "duration": "142 min", "rating": "PG-13", "summary": "La vie extraordinaire d'un homme ordinaire.",                  "score": 8.8},
        {"title": "Mad Max: Fury Road", "year": 2015, "genres": "Action, Science-Fiction",    "duration": "120 min", "rating": "R",     "summary": "Une course-poursuite épique dans un monde post-apocalyptique.","score": 8.1},
        {"title": "Amélie",             "year": 2001, "genres": "Comédie, Romance",           "duration": "122 min", "rating": "R",     "summary": "Une jeune Parisienne décide de changer la vie des autres.",    "score": 8.3},
        {"title": "2001: A Space Odyssey", "year": 1968, "genres": "Science-Fiction",         "duration": "149 min", "rating": "G",     "summary": "Un voyage spatial et philosophique au-delà de l'infini.",     "score": 8.3},
    ]


def build_movie_list_text(movies: list[dict]) -> str:
    lines = []
    for m in movies:
        lines.append(
            f"- {m['title']} ({m['year']}) | {m['genres']} | {m['duration']} "
            f"| {m['rating']} | Note: {m['score']}"
        )
        if m.get("summary"):
            lines.append(f"  Synopsis: {m['summary']}")
    return "\n".join(lines)


def recommend_with_claude(movies: list[dict], answers: dict[str, str]) -> None:
    """Envoie les réponses et la liste de films à Claude pour obtenir une recommandation."""
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    movie_text = build_movie_list_text(movies)

    user_prefs = "\n".join(f"- {k.capitalize()}: {v}" for k, v in answers.items())

    prompt = f"""Tu es un expert en cinéma et conseiller film passionné.

L'utilisateur a répondu à 5 questions sur ses préférences ce soir :
{user_prefs}

Voici les films disponibles dans sa bibliothèque Plex :
{movie_text}

Ta mission :
1. Analyse les préférences de l'utilisateur.
2. Choisis LE meilleur film parmi ceux listés ci-dessus (un seul film principal, disponible dans la liste).
3. Explique en 3-4 phrases pourquoi ce film correspond parfaitement à ses envies du moment.
4. Propose éventuellement un film alternatif (toujours dans la liste) si le premier ne lui convient pas.

Réponds en français, de manière chaleureuse et enthousiaste, comme si tu étais un ami cinéphile.
Commence directement par la recommandation principale (ex: "Ce soir, je vous conseille **Titre** !").
"""

    print("\n" + "─" * 60)
    print("🎬  Recommandation de Claude en cours...\n")

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=1024,
        thinking={"type": "adaptive"},
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)

    print("\n" + "─" * 60)


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    print("=" * 60)
    print("   🎥  PLEX MOVIE RECOMMENDER  —  Powered by Claude")
    print("=" * 60)
    print("Répondez à 5 questions et découvrez le film parfait")
    print("pour votre soirée parmi votre bibliothèque Plex !\n")

    # 1. Charger les films Plex
    movies = fetch_plex_movies()

    # 2. Poser les 5 questions
    answers: dict[str, str] = {}
    for q in QUESTIONS:
        answers[q["id"]] = ask_question(q)

    # 3. Recommander avec Claude
    recommend_with_claude(movies, answers)

    print("\nBonne séance ! 🍿")


if __name__ == "__main__":
    if not ANTHROPIC_API_KEY:
        print("❌  Variable d'environnement ANTHROPIC_API_KEY manquante.")
        sys.exit(1)
    main()
