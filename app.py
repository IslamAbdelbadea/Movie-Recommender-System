import os

import requests
import streamlit as st

from src.artifacts import load_or_build

TMDB_MOVIE_URL = "https://api.themoviedb.org/3/movie/{}"


def get_api_key():
  """Read the TMDB API key from the environment.

  The key is never stored in this file. Set TMDB_API_KEY in your shell or in a
  .env file (see .env.example) before running the app, or, on Streamlit
  Community Cloud, add it to the app's secrets.
  """
  api_key = os.environ.get("TMDB_API_KEY", "").strip()
  if not api_key:
    try:
      api_key = str(st.secrets.get("TMDB_API_KEY", "")).strip()
    except Exception:
      api_key = ""
  if not api_key:
    st.error(
        "TMDB_API_KEY is not set. Export it in your environment "
        "(export TMDB_API_KEY=your_key) or put it in a .env file, then reload."
    )
    st.stop()
  return api_key


def fetch_poster(movie_id, api_key):
  data = requests.get(
      TMDB_MOVIE_URL.format(movie_id),
      params={"api_key": api_key, "language": "en-US"},
      timeout=10,
  ).json()
  poster_path = data.get("poster_path")
  if not poster_path:
    return None
  return "https://image.tmdb.org/t/p/w500/" + poster_path


def recommend(movie, movies, similarity, api_key):
  index = movies[movies['title'] == movie].index[0]
  distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
  recommended_movies_name = []
  recommended_movies_poster = []
  for i in distances[1:6]:
    movie_id = movies.iloc[i[0]].movie_id
    recommended_movies_name.append(movies.iloc[i[0]].title)
    recommended_movies_poster.append(fetch_poster(movie_id, api_key))
  return recommended_movies_name, recommended_movies_poster


st.header("Movies Recommendation System Using Machine Learning")

api_key = get_api_key()

@st.cache_resource(show_spinner="Building the recommender for the first time...")
def load_data():
  return load_or_build()


movies, similarity = load_data()

movie_list = movies['title'].values
selected_movie = st.selectbox(
    "Type or select a movie to get recommendations",
    movie_list
)

if st.button('Show Recommendation'):
    recommended_movies_name, recommended_movies_poster = recommend(
        selected_movie, movies, similarity, api_key
    )
    col1, col2, col3, col4, col5 = st.columns(5)
    columns = [col1, col2, col3, col4, col5]
    for column, name, poster in zip(columns, recommended_movies_name, recommended_movies_poster):
        with column:
            st.text(name)
            if poster:
                st.image(poster)

st.divider()
st.subheader("About")
st.markdown(
    "This product uses the TMDB API but is not endorsed or certified by TMDB."
)
st.image("assets/tmdb-logo.png", width=140)
st.caption(
    "Movie data and posters come from [TMDB](https://www.themoviedb.org). "
    "Recommender built by Islam Abdelbadie."
)
