from django.shortcuts import render
import joblib
from django.http import JsonResponse, HttpResponse
from django.conf import settings

def prediction(request):
    # Paths to pickled files
    pickle_path = settings.DATA_DIR / 'dataframe.pkl'
    simi_score = settings.DATA_DIR / 'sim_score'

    try:
        # Load pickled files
        simi = joblib.load(simi_score, mmap_mode='r')
        df = joblib.load(pickle_path)
    except Exception as e:
        return HttpResponse(f"Error loading data: {str(e)}", status=500)

    if request.method == 'GET' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        query = request.GET.get('query', '').strip()
        if query:
            # Filter songs based on query
            sugg = df[df['track_name'].str.contains(query, case=False, na=False) |
                      df['track_artist'].str.contains(query, case=False, na=False)][['track_name', 'track_artist']]
            sugg = sugg.head(5)  # Get top 5 suggestions
            return JsonResponse(sugg.to_dict('records'), safe=False)

        return JsonResponse([], safe=False)

    elif request.method == "POST":
        # Make sure 'track_name' exists in POST data before accessing it
        song = request.POST.get('track_name')  # Fetch track_name from POST data
        if song:
            if song in df['track_name'].values:
                index = df[df['track_name'] == song].index[0]
                similar_indices = simi[index].argsort()[-6:-1][::-1]  # Fix: index-based similarity calculation
                recommendations = df.iloc[similar_indices]
                recommendations_list = recommendations.to_dict(orient='records')
    
                return render(request, 'recommendations.html', {'recommendations': recommendations_list})
            else:
                return HttpResponse(f"Song '{song}' not found in the dataset.", status=404)
        else:
            return HttpResponse("Song name is missing.", status=400)  # Add this to handle missing song name

    return render(request, 'search_and_submit_song.html')
