import pandas as pd
import os


def load_data():
    """Load the dataset of places, cleaning any malformed rows like the End Marker."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(current_dir, 'dataset', 'places_india.csv')
    df = pd.read_csv(file_path)
    # Remove rows with missing or placeholder city values
    df = df.dropna(subset=['city'])
    df = df[df['city'] != 'NA']
    # Convert id column to numeric, drop rows with invalid ids
    if 'id' in df.columns:
        df['id'] = pd.to_numeric(df['id'], errors='coerce').astype('Int64')
        df = df.dropna(subset=['id'])
    return df

def score_place(row, max_budget_per_place, interests, has_weekend):
    """
    Score a place based on rating, budget, interests, and crowd optimization.
    """
    score = 0.0
    
    # Base score from rating
    score += float(row['rating'])
    
    # Interest match score
    if row['category'].lower() in [i.lower() for i in interests]:
        score += 5.0  # High weight for matching interest
    
    # Budget check
    if float(row['cost']) <= max_budget_per_place:
        score += 2.0  # Bonus for being within budget
    else:
        score -= 2.0  # Penalty for exceeding budget
        
    # Crowd Optimization: Penalize typically crowded places on weekends, boost peaceful ones
    if has_weekend:
        cat = row['category'].lower()
        if cat in ['shopping', 'history']:
            score -= 2.0
        elif cat in ['nature', 'spiritual']:
            score += 2.0
            
    return score

def get_recommendations(city, budget, days, interests, has_weekend=False):
    """Filter and score places to return top recommendations for the trip.
    Handles missing or non-numeric cost values gracefully.
    """
    df = load_data()

    # Filter by city (case-insensitive)
    df_city = df[df['city'].str.lower() == city.lower()].copy()
    if df_city.empty:
        return pd.DataFrame()

    # Ensure cost is numeric; treat non-numeric as high cost to penalize
    df_city['cost'] = pd.to_numeric(df_city['cost'], errors='coerce')
    df_city['cost'].fillna(float('inf'), inplace=True)

    # Calculate dynamic max budget per place
    max_budget_per_place = budget / max((days * 4), 1)

    # Apply scoring
    df_city['score'] = df_city.apply(lambda row: score_place(row, max_budget_per_place, interests, has_weekend), axis=1)

    # Sort by score descending
    df_city = df_city.sort_values(by='score', ascending=False)

    # Determine how many places we need (assume max 5 places per day)
    required_places_approx = days * 5

    # Get top N places
    top_places = df_city.head(required_places_approx)

    return top_places
