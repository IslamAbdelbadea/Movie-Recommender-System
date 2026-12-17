> A newer, measured version of this work lives at https://github.com/IslamAbdelbadea/movie-recsys-hybrid: implicit ALS over MovieLens 32M with an offline evaluation, and a live demo at https://movie-recsys-hybrid.streamlit.app

# Movies recommender system

Content-based movie recommender built on the TMDB 5000 dataset: tags are built
from overview, genres, keywords, cast and crew, stemmed, vectorised with
scikit-learn's CountVectorizer and compared with cosine similarity.
`Movie_Recommender_System.ipynb` trains it and saves the artifacts; `app.py` is
a small Streamlit UI on top.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## TMDB API key

The app fetches posters from TMDB, so it needs an API key. It reads the key from
the `TMDB_API_KEY` environment variable and never stores it in the code.

```bash
cp .env.example .env        # then put your key in .env
set -a && source .env && set +a
```

Or export it directly: `export TMDB_API_KEY=your_key`.

## Run

1. Start the app: `streamlit run app.py`. The first run builds
   `artifacts/movie_list.pkl` and `artifacts/similarity.pkl` from `data/`
   (both gitignored, since they are generated) and later runs reuse them.
   Running `Movie_Recommender_System.ipynb` does the same thing and writes the
   same two files.
