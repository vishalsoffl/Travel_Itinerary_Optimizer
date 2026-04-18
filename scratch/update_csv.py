import pandas as pd
df = pd.read_csv('dataset/places_india.csv')

def make_desc(row):
    cat = row['category']
    name = row['name']
    if cat == 'history': return f'{name} is a magnificent historical landmark that offers a deep dive into the region\'s rich past.'
    if cat == 'spiritual': return f'Find peace and tranquility at {name}, a revered spiritual site known for its serene atmosphere.'
    if cat == 'nature': return f'Escape the hustle and bustle at {name}, a beautiful natural retreat perfect for relaxation.'
    if cat == 'shopping': return f'Shop till you drop at {name}, a vibrant market area offering a variety of local goods and souvenirs.'
    if cat == 'food': return f'Indulge in mouth-watering local delicacies at {name}, a must-visit for any food lover.'
    return f'A wonderful place to visit in the city.'

if 'description' not in df.columns:
    df['description'] = df.apply(make_desc, axis=1)
    df.to_csv('dataset/places_india.csv', index=False)
