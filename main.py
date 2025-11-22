import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler
import random

class EchoBloom:
    def __init__(self):
        self.user_profile = {}
        self.song_database = self.create_synthetic_song_database()
        self.scaler = MinMaxScaler()
        self.song_database[['valence', 'energy']] = self.scaler.fit_transform(self.song_database[['valence', 'energy']])

    def create_synthetic_song_database(self):
        # Simplified song database with features like valence (positivity) and energy
        data = {
            'song_id': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
            'title': ['Song A', 'Song B', 'Song C', 'Song D', 'Song E', 'Song F', 'Song G', 'Song H', 'Song I', 'Song J'],
            'artist': ['Artist X', 'Artist Y', 'Artist X', 'Artist Z', 'Artist Y', 'Artist X', 'Artist Z', 'Artist Y', 'Artist X', 'Artist Z'],
            'genre': ['Pop', 'Rock', 'Pop', 'Electronic', 'Rock', 'Pop', 'Electronic', 'Rock', 'Pop', 'Electronic'],
            'valence': [0.7, 0.3, 0.6, 0.4, 0.2, 0.8, 0.5, 0.9, 0.1, 0.6], # 0-1, higher is more positive
            'energy': [0.6, 0.8, 0.5, 0.7, 0.9, 0.4, 0.6, 0.3, 0.7, 0.5]   # 0-1, higher is more energetic
        }
        return pd.DataFrame(data)

    def update_user_profile(self, song_id, feedback):
        # Simplified feedback: 1 for like, -1 for dislike
        if song_id not in self.song_database['song_id'].values:
            print(f"Song ID {song_id} not found in database.")
            return

        song = self.song_database[self.song_database['song_id'] == song_id].iloc[0]

        if 'valence' not in self.user_profile:
            self.user_profile['valence'] = 0.0
            self.user_profile['energy'] = 0.0

        self.user_profile['valence'] += feedback * song['valence']
        self.user_profile['energy'] += feedback * song['energy']

        # Normalize profile values (crude method)
        self.user_profile['valence'] = max(0.0, min(1.0, self.user_profile['valence']))
        self.user_profile['energy'] = max(0.0, min(1.0, self.user_profile['energy']))

    def recommend_songs(self, num_songs=3):
        if not self.user_profile:
            # If no profile, return random songs
            return self.song_database.sample(n=num_songs)

        user_vector = np.array([self.user_profile['valence'], self.user_profile['energy']]).reshape(1, -1)
        song_vectors = self.song_database[['valence', 'energy']].values

        similarities = cosine_similarity(user_vector, song_vectors)
        self.song_database['similarity'] = similarities[0]

        recommended_songs = self.song_database.sort_values(by='similarity', ascending=False).head(num_songs)
        return recommended_songs

    def generate_playlist(self, num_songs=5, seed_songs=None):
        playlist = []
        if seed_songs is None:
            seed_songs = random.sample(list(self.song_database['song_id']), min(3, len(self.song_database)))

        for song_id in seed_songs:
            self.update_user_profile(song_id, 1) # Simulate liking the seed songs

        recommended_songs = self.recommend_songs(num_songs)
        playlist = recommended_songs['title'].tolist()

        return playlist

# Example usage
echo_bloom = EchoBloom()

# Simulate initial listening
initial_songs = [1, 2, 3]
for song_id in initial_songs:
    echo_bloom.update_user_profile(song_id, 1)  # User likes these songs

# Get recommendations
recommendations = echo_bloom.recommend_songs()
print("Recommended Songs:\n", recommendations[['title', 'artist', 'genre', 'similarity']])

# Simulate disliking a song
echo_bloom.update_user_profile(1, -1)

# Get updated recommendations
updated_recommendations = echo_bloom.recommend_songs()
print("\nUpdated Recommendations (after disliking Song A):\n", updated_recommendations[['title', 'artist', 'genre', 'similarity']])

# Generate a playlist
playlist = echo_bloom.generate_playlist(num_songs=5, seed_songs=[4,5])
print("\nGenerated Playlist:\n", playlist)