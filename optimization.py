import pandas as pd
from utils import haversine_distance

def optimize_route(places_df):
    """
    Given a DataFrame of places, returns a list of places ordered by a Greedy TSP approach
    (Nearest Neighbor) starting from the highest scored place.
    """
    if places_df.empty:
        return []
        
    places = places_df.to_dict('records')
    
    # Start with the highest scored place
    optimized = [places.pop(0)]
    
    while places:
        last_place = optimized[-1]
        
        # Find the nearest neighbor
        nearest_idx = -1
        min_dist = float('inf')
        
        for i, place in enumerate(places):
            dist = haversine_distance(
                last_place['latitude'], last_place['longitude'],
                place['latitude'], place['longitude']
            )
            if dist < min_dist:
                min_dist = dist
                nearest_idx = i
                
        # Append the nearest place and remove from unvisited
        nearest_place = places.pop(nearest_idx)
        # Store distance from previous place (optional, for display)
        nearest_place['distance_to_prev_km'] = round(min_dist, 2)
        optimized.append(nearest_place)
        
    # The first place has 0 distance to previous
    optimized[0]['distance_to_prev_km'] = 0.0
    return optimized

def generate_itinerary(optimized_places, num_days, max_hours_per_day=8.0):
    """
    Splits the ordered places into a day-wise itinerary.
    max_hours_per_day ensures we don't pack too much into one day.
    """
    itinerary = {}
    current_day = 1
    current_day_hours = 0.0
    day_plan = []
    
    # Estimated average travel speed in km/h
    avg_speed_kmh = 20.0 
    
    for place in optimized_places:
        visit_time = float(place['avg_time_hours'])
        travel_dist = place.get('distance_to_prev_km', 0.0)
        travel_time = travel_dist / avg_speed_kmh
        
        total_time_for_place = visit_time + travel_time
        
        # If adding this place exceeds max hours and we already have places in this day,
        # move to the next day. (If day_plan is empty, we must add it even if it's long)
        if day_plan and (current_day_hours + total_time_for_place > max_hours_per_day):
            itinerary[f"Day {current_day}"] = day_plan
            current_day += 1
            current_day_hours = 0.0
            day_plan = []
            
            # Stop if we exceed the requested number of days
            if current_day > num_days:
                break
                
        day_plan.append(place)
        current_day_hours += total_time_for_place
        
    # Add the last day if it has places and we haven't exceeded num_days
    if day_plan and current_day <= num_days:
        itinerary[f"Day {current_day}"] = day_plan
        
    return itinerary
