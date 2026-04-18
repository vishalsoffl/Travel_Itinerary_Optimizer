from flask import Flask, request, jsonify, render_template
from recommendation import get_recommendations
from optimization import optimize_route, generate_itinerary

app = Flask(__name__, static_folder='static', template_folder='templates')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/cities', methods=['GET'])
def get_cities():
    """Return a list of distinct city names from the cleaned dataset."""
    try:
        # Use the robust load_data function which drops placeholder rows
        from recommendation import load_data
        df = load_data()
        cities = sorted(df['city'].dropna().unique().tolist())
        return jsonify({'cities': cities})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/plan', methods=['POST'])
def plan_itinerary():
    try:
        data = request.json
        
        city = data.get('city')
        budget = data.get('budget')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        interests = data.get('interests', [])
        
        if not city or not budget or not start_date or not end_date:
            return jsonify({'error': 'Missing required fields: city, budget, start_date, or end_date'}), 400
            
        try:
            budget = int(budget)
        except ValueError:
            return jsonify({'error': 'Budget must be a valid number'}), 400
            
        from crowd_logic import analyze_dates
        days, crowd_suggestion, has_weekend = analyze_dates(start_date, end_date)
        
        if days <= 0:
            return jsonify({'error': crowd_suggestion}), 400
            
        # Limit max days for sanity
        if days > 14:
            return jsonify({'error': 'Please select a date range of 14 days or less.'}), 400
            
        # Get recommended places
        recommended_places_df = get_recommendations(city, budget, days, interests, has_weekend)
        
        if recommended_places_df.empty:
            return jsonify({'error': f'No places found for city: {city}'}), 404
            
        # Optimize route
        optimized_route = optimize_route(recommended_places_df)
        
        # Get daily hours preference (default 8 if not provided)
        daily_hours = data.get('daily_hours')
        try:
            daily_hours = int(daily_hours) if daily_hours is not None else 8
        except ValueError:
            return jsonify({'error': 'daily_hours must be an integer'}), 400

        # Generate day-wise itinerary using user-specified max hours per day
        itinerary = generate_itinerary(optimized_route, num_days=days, max_hours_per_day=daily_hours)
        
        # Map real dates to itinerary
        import datetime
        real_itinerary = {}
        current_date = datetime.datetime.strptime(start_date, "%Y-%m-%d").date()
        for day_key, places in itinerary.items():
            formatted_date = current_date.strftime("%a, %b %d")
            real_itinerary[f"{day_key} ({formatted_date})"] = places
            current_date += datetime.timedelta(days=1)
        
        response = {
            'city': city,
            'budget': budget,
            'days': days,
            'crowd_suggestion': crowd_suggestion,
            'itinerary': real_itinerary
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
