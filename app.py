


import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="AI Movie Recommendation System",
    page_icon="🎬",
    layout="wide"
)

# -----------------------------
# Demo data
# -----------------------------
if "movies" not in st.session_state:
    st.session_state.movies = [
        {"ID": 1, "Title": "Inception", "Genre": "Science Fiction", "Year": 2010, "Rating": 4.8, "Views": 920},
        {"ID": 2, "Title": "The Dark Knight", "Genre": "Action", "Year": 2008, "Rating": 4.9, "Views": 1100},
        {"ID": 3, "Title": "Interstellar", "Genre": "Science Fiction", "Year": 2014, "Rating": 4.8, "Views": 980},
        {"ID": 4, "Title": "The Hangover", "Genre": "Comedy", "Year": 2009, "Rating": 4.1, "Views": 760},
        {"ID": 5, "Title": "The Notebook", "Genre": "Romance", "Year": 2004, "Rating": 4.5, "Views": 690},
        {"ID": 6, "Title": "Avengers: Endgame", "Genre": "Action", "Year": 2019, "Rating": 4.7, "Views": 1250},
        {"ID": 7, "Title": "Parasite", "Genre": "Thriller", "Year": 2019, "Rating": 4.6, "Views": 850},
        {"ID": 8, "Title": "Toy Story", "Genre": "Animation", "Year": 1995, "Rating": 4.5, "Views": 640},
        {"ID": 9, "Title": "La La Land", "Genre": "Romance", "Year": 2016, "Rating": 4.4, "Views": 610},
        {"ID": 10, "Title": "Get Out", "Genre": "Horror", "Year": 2017, "Rating": 4.3, "Views": 720},
    ]

if "ratings" not in st.session_state:
    st.session_state.ratings = {
        "Inception": 5,
        "The Dark Knight": 5,
        "Interstellar": 4,
        "Parasite": 4
    }

if "history" not in st.session_state:
    st.session_state.history = [
        {"Movie": "Inception", "Watched On": "15 Aug 2026", "Duration": "2h 28m"},
        {"Movie": "The Dark Knight", "Watched On": "12 Aug 2026", "Duration": "2h 32m"},
        {"Movie": "Interstellar", "Watched On": "08 Aug 2026", "Duration": "2h 49m"},
        {"Movie": "Parasite", "Watched On": "03 Aug 2026", "Duration": "2h 12m"},
    ]

ADMIN_KEY = "MRS-ADMIN-2026"

def movie_df():
    return pd.DataFrame(st.session_state.movies)

def recommendations(df):
    """Simple preference-based prototype recommender.
    Scores movies using the user's average rating by genre and overall rating.
    """
    rated_titles = set(st.session_state.ratings)
    rated = df[df["Title"].isin(rated_titles)]
    if rated.empty:
        return df.sort_values(["Rating", "Views"], ascending=False).head(5)

    genre_scores = {}
    for _, row in rated.iterrows():
        genre_scores.setdefault(row["Genre"], []).append(st.session_state.ratings[row["Title"]])
    genre_scores = {g: sum(v)/len(v) for g, v in genre_scores.items()}

    candidates = df[~df["Title"].isin(rated_titles)].copy()
    candidates["Preference Score"] = candidates.apply(
        lambda r: 0.7 * genre_scores.get(r["Genre"], 3.5) + 0.3 * r["Rating"],
        axis=1
    )
    return candidates.sort_values(["Preference Score", "Views"], ascending=False).head(5)

st.title("🎬 AI-Powered Movie Recommendation System")
st.caption("Streamlit prototype for Tasks 2.1–2.4")

with st.sidebar:
    st.header("Navigation")
    page = st.radio(
        "Select module",
        ["Movie Search & Rating", "User Dashboard", "Administrator Console"]
    )

df = movie_df()

# -----------------------------
# Task 2.1
# -----------------------------
if page == "Movie Search & Rating":
    st.header("🔎 Movie Search and Rating")

    search = st.text_input("Search by movie title or keyword")
    genre = st.selectbox("Filter by genre", ["All"] + sorted(df["Genre"].unique().tolist()))

    results = df.copy()
    if search:
        results = results[results["Title"].str.contains(search, case=False, na=False)]
    if genre != "All":
        results = results[results["Genre"] == genre]

    st.dataframe(
        results[["Title", "Genre", "Year", "Rating", "Views"]],
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Rate a movie")
    movie_title = st.selectbox("Movie", df["Title"].tolist())
    score = st.slider("Your rating", 1, 5, 5)
    if st.button("Save Rating"):
        st.session_state.ratings[movie_title] = score
        st.success(f"Your rating of {score}/5 for {movie_title} has been saved.")
        st.info("Recommendations will use this preference when the dashboard is opened.")

    st.subheader("Personalised Recommendations")
    recs = recommendations(df)
    st.dataframe(
        recs[["Title", "Genre", "Rating", "Views"]],
        use_container_width=True,
        hide_index=True
    )

# -----------------------------
# Task 2.2
# -----------------------------
elif page == "User Dashboard":
    st.header("👤 Registered User Dashboard")
    st.success("Authenticated prototype user: Alex Johnson")

    recs = recommendations(df)
    c1, c2, c3 = st.columns(3)
    c1.metric("Movies in catalogue", len(df))
    c2.metric("Movies rated", len(st.session_state.ratings))
    c3.metric("Watch-history entries", len(st.session_state.history))

    st.subheader("Top Recommended Movies")
    st.dataframe(
        recs[["Title", "Genre", "Rating", "Views"]],
        use_container_width=True,
        hide_index=True
    )

    left, right = st.columns(2)

    with left:
        st.subheader("🔥 Trending Movies")
        trending = df.sort_values("Views", ascending=False).head(5)
        st.dataframe(
            trending[["Title", "Views"]],
            use_container_width=True,
            hide_index=True
        )

    with right:
        st.subheader("📚 Popular Genres")
        genre_views = (
            df.groupby("Genre", as_index=False)["Views"]
            .sum()
            .sort_values("Views", ascending=False)
        )
        st.dataframe(genre_views, use_container_width=True, hide_index=True)

    st.subheader("🕒 Watch History")
    st.dataframe(pd.DataFrame(st.session_state.history), use_container_width=True, hide_index=True)

    st.subheader("⭐ Rating Logs")
    rating_df = pd.DataFrame(
        [{"Movie": k, "My Rating": v} for k, v in st.session_state.ratings.items()]
    )
    st.dataframe(rating_df, use_container_width=True, hide_index=True)

    st.subheader("📊 Rating Insights")
    if not rating_df.empty:
        fig, ax = plt.subplots(figsize=(9, 4.5))
        ax.bar(rating_df["Movie"], rating_df["My Rating"])
        ax.set_ylim(0, 5)
        ax.set_ylabel("Rating / 5")
        ax.set_xlabel("Movies")
        ax.set_title("Top Rated Movies in User Rating History")
        plt.xticks(rotation=25, ha="right")
        plt.tight_layout()
        st.pyplot(fig)

# -----------------------------
# Task 2.3
# -----------------------------
else:
    st.header("🔐 Administrator Console")
    key = st.text_input("Enter unique administrator login key", type="password")

    if key != ADMIN_KEY:
        st.warning("Enter the valid administrator key to access this console.")
        st.stop()

    st.success("Administrator authentication successful.")

    admin_tab, analytics_tab = st.tabs(["Movie Management", "Engagement Analytics"])

    with admin_tab:
        st.subheader("Add, Edit and Remove Movies")

        operation = st.radio("Operation", ["Add", "Edit", "Remove"], horizontal=True)

        if operation == "Add":
            with st.form("add_movie"):
                title = st.text_input("Movie title")
                genre = st.text_input("Genre")
                year = st.number_input("Release year", min_value=1888, max_value=2100, value=2026)
                rating = st.number_input("Average rating", min_value=0.0, max_value=5.0, value=4.0, step=0.1)
                views = st.number_input("Views", min_value=0, value=0)
                submitted = st.form_submit_button("Add Movie")
                if submitted:
                    if not title.strip() or not genre.strip():
                        st.error("Title and genre are required.")
                    else:
                        new_id = max([m["ID"] for m in st.session_state.movies], default=0) + 1
                        st.session_state.movies.append({
                            "ID": new_id, "Title": title.strip(), "Genre": genre.strip(),
                            "Year": int(year), "Rating": float(rating), "Views": int(views)
                        })
                        st.success(f"{title} added successfully.")
                        st.rerun()

        elif operation == "Edit":
            title = st.selectbox("Select movie", df["Title"].tolist())
            selected = next(m for m in st.session_state.movies if m["Title"] == title)
            with st.form("edit_movie"):
                new_title = st.text_input("Movie title", value=selected["Title"])
                new_genre = st.text_input("Genre", value=selected["Genre"])
                new_year = st.number_input("Release year", 1888, 2100, selected["Year"])
                new_rating = st.number_input("Average rating", 0.0, 5.0, float(selected["Rating"]), step=0.1)
                new_views = st.number_input("Views", 0, value=int(selected["Views"]))
                submitted = st.form_submit_button("Update Movie")
                if submitted:
                    selected.update({
                        "Title": new_title.strip(), "Genre": new_genre.strip(),
                        "Year": int(new_year), "Rating": float(new_rating), "Views": int(new_views)
                    })
                    st.success(f"{new_title} updated successfully.")
                    st.rerun()

        else:
            title = st.selectbox("Select movie to remove", df["Title"].tolist())
            if st.button("Remove Movie"):
                st.session_state.movies = [
                    m for m in st.session_state.movies if m["Title"] != title
                ]
                st.success(f"{title} removed successfully.")
                st.rerun()

        st.subheader("Current Movie Database")
        st.dataframe(movie_df(), use_container_width=True, hide_index=True)

    with analytics_tab:
        st.subheader("📈 User Engagement Trends")
        current_df = movie_df()
        most_watched = current_df.sort_values("Views", ascending=False).head(7)

        fig, ax = plt.subplots(figsize=(10, 5))
        ax.bar(most_watched["Title"], most_watched["Views"])
        ax.set_ylabel("Number of Views")
        ax.set_xlabel("Movies")
        ax.set_title("Most-Watched Movies")
        plt.xticks(rotation=30, ha="right")
        plt.tight_layout()
        st.pyplot(fig)

        st.subheader("Most-Watched Movie Ranking")
        st.dataframe(
            most_watched[["Title", "Genre", "Views", "Rating"]],
            use_container_width=True,
            hide_index=True
        )

        genre_engagement = (
            current_df.groupby("Genre", as_index=False)["Views"]
            .sum()
            .sort_values("Views", ascending=False)
        )
        st.subheader("Genre Engagement")
        st.bar_chart(genre_engagement.set_index("Genre"))
