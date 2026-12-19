from django.shortcuts import render

# Create your views here.

def index(request):
    """Render the main application page."""
    return render(request, 'core/index.html', {
        'title': 'Hippias - Communication Training'
    })
