"""Build the recommender artifacts when they are not there.

``Movie_Recommender_System.ipynb`` writes ``artifacts/movie_list.pkl`` and
``artifacts/similarity.pkl``. Both are gitignored (``*.pkl``), so a fresh clone
or a hosted deployment starts without them. This module runs the same steps as
the notebook, once, and caches the result.
"""

import ast
import pickle
from pathlib import Path

import pandas as pd
from nltk.stem.porter import PorterStemmer
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
ARTIFACT_DIR = ROOT / "artifacts"
MOVIE_LIST = ARTIFACT_DIR / "movie_list.pkl"
SIMILARITY = ARTIFACT_DIR / "similarity.pkl"


def _names(text):
    return [item["name"] for item in ast.literal_eval(text)]


def _cast(text):
    names = []
    for item in ast.literal_eval(text):
        if len(names) == 3:
            break
        names.append(item["name"])
    return names


def _director(text):
    for item in ast.literal_eval(text):
        if item["job"] == "Director":
            return [item["name"]]
    return []


def _no_spaces(words):
    return [word.replace(" ", "") for word in words]


def build():
    """Rebuild the movie list and the similarity matrix from data/."""
    movies = pd.read_csv(DATA_DIR / "tmdb_5000_movies.csv")
    credits = pd.read_csv(DATA_DIR / "tmdb_5000_credits.csv")
    movies = movies.merge(credits, on="title")
    movies = movies[["movie_id", "title", "overview", "genres", "keywords", "cast", "crew"]]
    movies.dropna(inplace=True)

    movies["genres"] = movies["genres"].apply(_names)
    movies["keywords"] = movies["keywords"].apply(_names)
    movies["cast"] = movies["cast"].apply(_cast)
    movies["crew"] = movies["crew"].apply(_director)
    movies["overview"] = movies["overview"].apply(lambda text: text.split())

    for column in ("cast", "crew", "genres", "keywords"):
        movies[column] = movies[column].apply(_no_spaces)

    movies["tags"] = (
        movies["overview"]
        + movies["genres"]
        + movies["keywords"]
        + movies["cast"]
        + movies["crew"]
    )

    movie_list = movies[["movie_id", "title", "tags"]].copy()
    movie_list["tags"] = (
        movie_list["tags"].apply(lambda tags: " ".join(tags)).apply(str.lower)
    )

    stemmer = PorterStemmer()
    movie_list["tags"] = movie_list["tags"].apply(
        lambda text: " ".join(stemmer.stem(word) for word in text.split())
    )

    vectorizer = CountVectorizer(max_features=5000, stop_words="english")
    vectors = vectorizer.fit_transform(movie_list["tags"]).toarray()
    similarity = cosine_similarity(vectors)

    try:
        ARTIFACT_DIR.mkdir(exist_ok=True)
        with open(MOVIE_LIST, "wb") as handle:
            pickle.dump(movie_list, handle)
        with open(SIMILARITY, "wb") as handle:
            pickle.dump(similarity, handle)
    except OSError:
        # A read-only filesystem still serves the app; it just rebuilds next time.
        pass

    return movie_list, similarity


def load_or_build():
    """Return (movie_list, similarity), building them the first time."""
    if MOVIE_LIST.exists() and SIMILARITY.exists():
        with open(MOVIE_LIST, "rb") as handle:
            movie_list = pickle.load(handle)
        with open(SIMILARITY, "rb") as handle:
            similarity = pickle.load(handle)
        return movie_list, similarity
    return build()
