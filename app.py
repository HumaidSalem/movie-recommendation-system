import streamlit as st
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Page settings
st.set_page_config(
    page_title="Movie Recommendation System",
    page_icon="🎬",
    layout="centered"
)

# Title
st.title("🎬 Movie Recommendation System")
st.write("Select a movie and get similar movie recommendations.")

# Load movie data
@st.cache_data
def load_data():
    return pd.read_csv("movies.csv")

movies = load_data()

# Create combined text for recommendation
movies["combined"] = (
    movies["genre"].fillna("") + " " +
    movies["description"].fillna("")
)

# Convert text into numerical vectors
vectorizer = TfidfVectorizer(stop_words="english")
tfidf_matrix = vectorizer.fit_transform(movies["combined"])

# Calculate similarity
similarity = cosine_similarity(tfidf_matrix, tfidf_matrix)

# Movie selection
selected_movie = st.selectbox(
    "🎥 Choose a movie:",
    movies["title"].tolist()
)

# Recommendation button
if st.button("✨ Recommend Movies"):

    movie_index = movies[movies["title"] == selected_movie].index[0]

    similarity_scores = list(enumerate(similarity[movie_index]))

    similarity_scores = sorted(
        similarity_scores,
        key=lambda x: x[1],
        reverse=True
    )

    # Get top 5 similar movies
    recommendations = similarity_scores[1:6]

    st.subheader("🍿 Recommended Movies")

    for index, score in recommendations:
        st.write(
            f"### 🎬 {movies.iloc[index]['title']}"
        )
        st.write(
            f"**Genre:** {movies.iloc[index]['genre']}"
        )
        st.write(
            movies.iloc[index]["description"]
        )
        st.divider()
