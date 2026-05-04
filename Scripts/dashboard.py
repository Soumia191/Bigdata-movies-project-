import streamlit as st
import pandas as pd
import requests
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ==================== CONFIG ====================
load_dotenv()
API_KEY = os.getenv("TMDB_API_KEY")

engine = create_engine("postgresql+psycopg2://admin:admin@127.0.0.1:5433/movies_db")

# ==================== PAGE CONFIG ====================
st.set_page_config(
    page_title="CineMatch - Smart Movie Discovery",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={"About": "CineMatch v1.0 - AI-Powered Movie Discovery"}
)

# ==================== MODERN DARK THEME STYLING ====================
st.markdown("""
<style>
* {
    margin: 0;
    padding: 0;
}

.stApp {
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 100%);
    color: #ffffff;
}

/* Hide default Streamlit elements */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { visibility: hidden; }

/* Typography */
h1, h2, h3, h4, h5 {
    color: #ffffff;
    font-weight: 700;
    letter-spacing: 0.5px;
}

h1 { font-size: 2.5rem; margin-bottom: 1rem; }
h2 { font-size: 1.8rem; margin: 1.5rem 0 1rem 0; }
h3 { font-size: 1.3rem; }

/* Cards & Containers */
.movie-card {
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(10px);
    border-radius: 12px;
    padding: 12px;
    border: 1px solid rgba(255, 255, 255, 0.1);
    transition: all 0.3s ease;
    cursor: pointer;
}

.movie-card:hover {
    background: rgba(255, 255, 255, 0.1);
    transform: translateY(-8px);
    border-color: rgba(255, 107, 107, 0.5);
    box-shadow: 0 8px 24px rgba(255, 107, 107, 0.2);
}

/* Metric Cards */
.metric-card {
    background: linear-gradient(135deg, rgba(255, 107, 107, 0.1) 0%, rgba(100, 200, 255, 0.1) 100%);
    backdrop-filter: blur(10px);
    border-radius: 12px;
    padding: 1.5rem;
    border: 1px solid rgba(255, 107, 107, 0.2);
    text-align: center;
}

.metric-value {
    font-size: 2rem;
    font-weight: 700;
    color: #ff6b6b;
    margin: 0.5rem 0;
}

.metric-label {
    font-size: 0.9rem;
    color: rgba(255, 255, 255, 0.7);
    text-transform: uppercase;
    letter-spacing: 1px;
}

/* Sidebar */
.css-1d391kg {
    background: rgba(48, 43, 99, 0.5);
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #ff6b6b 0%, #ff8c42 100%);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 0.5rem 1.5rem;
    font-weight: 600;
    transition: all 0.3s ease;
    width: 100%;
}

.stButton > button:hover {
    transform: scale(1.02);
    box-shadow: 0 8px 16px rgba(255, 107, 107, 0.3);
}

/* Input Fields */
.stTextInput > div > div > input,
.stSelectbox > div > div > select,
.stSlider > div > div > div {
    background-color: rgba(255, 255, 255, 0.08);
    border-color: rgba(255, 255, 255, 0.2);
    color: white;
    border-radius: 8px;
}

/* Text & Content */
p, span {
    color: rgba(255, 255, 255, 0.85);
}

/* Divider */
hr {
    border-color: rgba(255, 255, 255, 0.1);
}
</style>
""", unsafe_allow_html=True)

# ==================== LOAD & CACHE DATA ====================
@st.cache_data
def load_movies():
    df = pd.read_sql("SELECT * FROM movies_clean", engine)
    df["genres"] = df["genres"].fillna("")
    df["overview"] = df["overview"].fillna("")
    return df

df = load_movies()

# ==================== UTILITY FUNCTIONS ====================
def get_poster(title):
    """Fetch movie poster from TMDB"""
    try:
        url = "https://api.themoviedb.org/3/search/movie"
        res = requests.get(url, params={"api_key": API_KEY, "query": title}, timeout=3)
        data = res.json()
        if data.get("results") and data["results"][0].get("poster_path"):
            return "https://image.tmdb.org/t/p/w500" + data["results"][0]["poster_path"]
    except:
        pass
    return "https://via.placeholder.com/300x450?text=No+Poster"

@st.cache_data
def build_similarity(data):
    """Build AI recommendation model"""
    features = data["genres"] + " " + data["overview"]
    tfidf = TfidfVectorizer(stop_words="english", max_features=500)
    matrix = tfidf.fit_transform(features)
    return cosine_similarity(matrix)

def recommend(movie_title):
    """Get 5 recommended movies"""
    if movie_title not in df["title"].values:
        return pd.DataFrame()
    similarity = build_similarity(df)
    idx = df[df["title"] == movie_title].index[0]
    scores = list(enumerate(similarity[idx]))
    scores = sorted(scores, key=lambda x: x[1], reverse=True)[1:6]
    return df.iloc[[i[0] for i in scores]]

# ==================== SESSION STATE ====================
if "selected_movie" not in st.session_state:
    st.session_state.selected_movie = None
if "current_page" not in st.session_state:
    st.session_state.current_page = "home"  # "home" or "details"

# ==================== HEADER ====================
st.markdown("""
<div style="text-align: center; margin-bottom: 2rem;">
    <h1>🎬 CineMatch</h1>
    <p style="font-size: 1.1rem; color: rgba(255, 255, 255, 0.7); margin-top: -1rem;">
        Discover Movies with AI • Personalized Recommendations
    </p>
</div>
<hr style="margin: 2rem 0;">
""", unsafe_allow_html=True)

# ==================== PAGE: HOME ====================
def show_home_page():
    # SIDEBAR FILTERS
    with st.sidebar:
        st.markdown("### 🎯 Smart Filters")
        st.markdown("---")
        
        # Search
        search_term = st.text_input("🔎 Search movies...", placeholder="e.g., Inception")
        
        # Rating filter
        min_rating = st.slider("⭐ Minimum Rating", 0.0, 10.0, 6.0, step=0.5)
        
        # Genre filter
        all_genres = sorted(set(
            g.strip()
            for row in df["genres"]
            for g in str(row).split()
            if g.strip()
        ))
        selected_genre = st.selectbox("🎭 Genre", ["All Genres"] + all_genres)
        
        # Sort option
        sort_by = st.radio("📊 Sort By", ["Popularity", "Rating", "Latest"])
        
        st.markdown("---")
        st.caption("Filters updated in real-time")
    
    # APPLY FILTERS
    df_filtered = df[df["vote_average"] >= min_rating].copy()
    
    if search_term:
        df_filtered = df_filtered[df_filtered["title"].str.contains(search_term, case=False, na=False)]
    
    if selected_genre != "All Genres":
        df_filtered = df_filtered[df_filtered["genres"].str.contains(selected_genre, case=False, na=False)]
    
    # Sort
    if sort_by == "Popularity":
        df_filtered = df_filtered.sort_values("popularity", ascending=False)
    elif sort_by == "Rating":
        df_filtered = df_filtered.sort_values("vote_average", ascending=False)
    else:
        df_filtered = df_filtered.sort_values("release_date", ascending=False)
    
    # STATS SECTION
    st.markdown("### 📊 Quick Stats")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 1.8rem;">🎬</div>
            <div class="metric-value">{len(df)}</div>
            <div class="metric-label">Total Movies</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 1.8rem;">⭐</div>
            <div class="metric-value">{df['vote_average'].mean():.1f}</div>
            <div class="metric-label">Avg Rating</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 1.8rem;">🔥</div>
            <div class="metric-value">{len(all_genres)}</div>
            <div class="metric-label">Genres</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 1.8rem;">🎯</div>
            <div class="metric-value">{len(df_filtered)}</div>
            <div class="metric-label">Filtered</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # TRENDING SECTION
    st.markdown("### 🔥 Trending Now")
    trending = df.nlargest(12, "popularity")
    cols = st.columns(6)
    
    for i, (_, row) in enumerate(trending.iterrows()):
        with cols[i % 6]:
            poster = get_poster(row["title"])
            st.image(poster, use_container_width=True)
            st.caption(f"{row['title'][:20]}...")
            st.markdown(f"<p style='text-align:center; color: #ff6b6b; font-weight: bold;'>⭐ {row['vote_average']:.1f}</p>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # MOVIES GRID
    st.markdown(f"### 🎬 Movies ({len(df_filtered)} found)")
    
    if len(df_filtered) == 0:
        st.warning("No movies found. Try adjusting your filters!")
    else:
        cols = st.columns(5)
        for i, (_, row) in enumerate(df_filtered.iterrows()):
            with cols[i % 5]:
                poster = get_poster(row["title"])
                st.image(poster, use_container_width=True)
                st.caption(f"{row['title'][:20]}...")
                st.markdown(
                    f"<p style='text-align:center; color: #ff6b6b; font-weight: bold;'>⭐ {row['vote_average']:.1f}</p>",
                    unsafe_allow_html=True
                )
                if st.button("👁️ View Details", key=f"view_{row['title']}", use_container_width=True):
                    st.session_state.selected_movie = row["title"]
                    st.session_state.current_page = "details"
                    st.rerun()

# ==================== PAGE: MOVIE DETAILS ====================
def show_details_page():
    movie_title = st.session_state.selected_movie
    movie_data = df[df["title"] == movie_title].iloc[0]
    
    # Back button
    col_back, col_title = st.columns([1, 5])
    with col_back:
        if st.button("← Back", use_container_width=True):
            st.session_state.current_page = "home"
            st.rerun()
    
    with col_title:
        st.markdown(f"<h2 style='margin-top: 0;'>{movie_title}</h2>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Main details layout
    col_poster, col_info = st.columns([1.2, 1.8], gap="large")
    
    # POSTER COLUMN
    with col_poster:
        st.markdown("### 📽️ Poster")
        poster = get_poster(movie_data["title"])
        st.image(poster, use_container_width=True)
    
    # INFO COLUMN
    with col_info:
        st.markdown("### 📊 Key Metrics")
        
        metric_col1, metric_col2, metric_col3 = st.columns(3)
        with metric_col1:
            st.metric("⭐ Rating", f"{movie_data['vote_average']:.1f}/10")
        with metric_col2:
            st.metric("🔥 Popularity", f"{movie_data['popularity']:.0f}")
        with metric_col3:
            st.metric("👍 Votes", f"{int(movie_data['vote_count']):,}")
        
        st.markdown("---")
        st.markdown("### 📌 Movie Information")
        
        st.markdown(f"""
        <div style="background: rgba(255, 255, 255, 0.05); border-radius: 10px; padding: 1rem; margin: 0.5rem 0;">
            <strong>🎭 Genres:</strong><br/>
            {movie_data['genres']}
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div style="background: rgba(255, 255, 255, 0.05); border-radius: 10px; padding: 1rem; margin: 0.5rem 0;">
            <strong>👤 Director:</strong><br/>
            {movie_data['director']}
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div style="background: rgba(255, 255, 255, 0.05); border-radius: 10px; padding: 1rem; margin: 0.5rem 0;">
            <strong>📅 Release Date:</strong><br/>
            {movie_data['release_date']}
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # OVERVIEW SECTION
    st.markdown("### 📖 Overview")
    st.markdown(f"""
    <div style="background: rgba(100, 200, 255, 0.08); border-radius: 12px; padding: 1.5rem; border-left: 4px solid #64c8ff;">
        <p style="line-height: 1.8; font-size: 1rem;">
            {movie_data['overview']}
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # RECOMMENDATIONS SECTION
    st.markdown("### 🤖 Similar Movies Recommended for You")
    
    recommendations = recommend(movie_title)
    
    if len(recommendations) > 0:
        rec_cols = st.columns(5)
        for i, (_, rec) in enumerate(recommendations.iterrows()):
            with rec_cols[i % 5]:
                poster = get_poster(rec["title"])
                st.image(poster, use_container_width=True)
                st.caption(f"{rec['title'][:18]}...")
                st.markdown(
                    f"<p style='text-align:center; color: #64c8ff; font-weight: bold;'>⭐ {rec['vote_average']:.1f}</p>",
                    unsafe_allow_html=True
                )
                if st.button("🔗 View", key=f"rec_{rec['title']}", use_container_width=True):
                    st.session_state.selected_movie = rec["title"]
                    st.rerun()
    else:
        st.info("No similar movies found.")

# ==================== ROUTER ====================
if st.session_state.current_page == "home":
    show_home_page()
else:
    show_details_page()

st.markdown("---")
st.markdown("<p style='text-align:center; color: rgba(255, 255, 255, 0.5); margin-top: 2rem;'>Made with ❤️ by CineMatch Team</p>", unsafe_allow_html=True)