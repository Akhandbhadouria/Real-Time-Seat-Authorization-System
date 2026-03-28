"""
bookings/dashboard_views.py
"""

import requests
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.core.cache import cache
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import Booking

# ─── Robust TMDB Session ───
tmdb_session = requests.Session()
retry = Retry(connect=5, read=5, backoff_factor=0.3, status_forcelist=[ 500, 502, 503, 504 ])
adapter = HTTPAdapter(max_retries=retry)
tmdb_session.mount('https://', adapter)

TMDB_BASE = "https://api.themoviedb.org/3"
TMDB_IMAGE_BASE = "https://image.tmdb.org/t/p/w500"


def _tmdb_headers():
    return {
        "Authorization": f"Bearer {settings.TMDB_ACCESS_TOKEN}",
        "accept": "application/json",
    }


# ─── Auth ─────────────────────────────────────────────────────────────────────

def home_view(request):
    return render(request, 'frontend/home.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'frontend/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'frontend/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('home')


# ─── Movies ───────────────────────────────────────────────────────────────────

@login_required(login_url='login')
def movies_view(request):
    query = request.GET.get('q', '').strip()
    page = request.GET.get('page', 1)

    cache_key = f'tmdb_movies_{query}_{page}'
    data = cache.get(cache_key)

    if not data:
        try:
            if query:
                url = f"{TMDB_BASE}/search/movie"
                params = {"query": query, "page": page, "include_adult": False}
            else:
                url = f"{TMDB_BASE}/movie/now_playing"
                params = {"page": page}

            resp = tmdb_session.get(url, headers=_tmdb_headers(), params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            cache.set(cache_key, data, 900) # Cache for 15 minutes
        except Exception:
            data = {"results": [], "total_pages": 1}

    movies = data.get("results", [])
    total_pages = min(data.get("total_pages", 1), 20)

    for m in movies:
        m["poster_url"] = (
            f"{TMDB_IMAGE_BASE}{m['poster_path']}" if m.get("poster_path") else None
        )

    context = {
        "movies": movies,
        "query": query,
        "current_page": int(page),
        "total_pages": total_pages,
    }
    return render(request, 'frontend/movies.html', context)


# ─── Seat Selection ───────────────────────────────────────────────────────────

@login_required(login_url='login')
def seat_selection_view(request, movie_id):
    cache_key = f'tmdb_movie_detail_{movie_id}'
    movie = cache.get(cache_key)

    if not movie:
        try:
            resp = tmdb_session.get(
                f"{TMDB_BASE}/movie/{movie_id}",
                headers=_tmdb_headers(),
                timeout=10,
            )
            resp.raise_for_status()
            movie = resp.json()
            movie["poster_url"] = (
                f"{TMDB_IMAGE_BASE}{movie['poster_path']}" if movie.get("poster_path") else None
            )
            cache.set(cache_key, movie, 900) # cache for 15 mins
        except Exception:
            movie = {"id": movie_id, "title": "Connection Error — Could not load movie info", "poster_url": None}

    booked = Booking.objects.filter(
        tmdb_movie_id=movie_id, status__in=['confirmed', 'used']
    ).values_list('seat_row', 'seat_number')
    booked_set = {f"{r}{n}" for r, n in booked}

    rows = list("ABCDEFGH")
    context = {
        "movie": movie,
        "rows": rows,
        "seats_per_row": range(1, 11),
        "booked_set": booked_set,
    }
    return render(request, 'frontend/seats.html', context)


# ─── Booking ──────────────────────────────────────────────────────────────────

@login_required(login_url='login')
@require_POST
def confirm_booking_view(request):
    movie_id = request.POST.get('movie_id')
    movie_title = request.POST.get('movie_title', '')
    movie_poster = request.POST.get('movie_poster', '')
    movie_release = request.POST.get('movie_release', '')
    seat = request.POST.get('seat', '')

    if not seat or len(seat) < 2:
        return redirect('movies')

    seat_row = seat[0].upper()
    try:
        seat_number = int(seat[1:])
    except ValueError:
        return redirect('movies')

    booking, created = Booking.objects.get_or_create(
        tmdb_movie_id=movie_id,
        seat_row=seat_row,
        seat_number=seat_number,
        defaults={
            'user': request.user,
            'movie_title': movie_title,
            'movie_poster_path': movie_poster,
            'movie_release_date': movie_release,
        }
    )

    if not created:
        return redirect('seat-selection', movie_id=movie_id)

    return redirect('booking-confirmed', booking_id=booking.id)


@login_required(login_url='login')
def booking_confirmed_view(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    # Reload from DB to get updated qr_image path (set after save)
    booking.refresh_from_db()
    return render(request, 'frontend/booking_confirmed.html', {'booking': booking})


# ─── QR Verify ────────────────────────────────────────────────────────────────

@csrf_exempt
def verify_qr_api(request):
    """
    JSON endpoint called by the camera scanner.
    Accepts ?token=<qr_token> and returns booking info or error.
    """
    token = request.GET.get('token', '').strip()
    if not token:
        return JsonResponse({'valid': False, 'error': 'No token provided.'})

    # Validate UUID format before querying
    import uuid as _uuid
    try:
        _uuid.UUID(token)
    except ValueError:
        return JsonResponse({'valid': False, 'error': 'QR code is not a valid ticket token.'})

    try:
        booking = Booking.objects.select_related('user').get(qr_token=token)
    except Booking.DoesNotExist:
        return JsonResponse({'valid': False, 'error': 'Invalid or unknown QR code.'})
    except Exception as e:
        return JsonResponse({'valid': False, 'error': 'Server error: ' + str(e)})

    if booking.status == 'cancelled':
        return JsonResponse({'valid': False, 'error': 'This ticket has been cancelled.'})

    if booking.status == 'used':
        return JsonResponse({
            'valid': False,
            'already_used': True,
            'error': 'This ticket has already been used.',
            'movie': booking.movie_title,
            'seat': booking.seat_label,
            'user': booking.user.username,
        })

    # Mark as used on first valid scan
    if request.GET.get('mark_used') == '1':
        booking.status = 'used'
        booking.save(update_fields=['status'])

    return JsonResponse({
        'valid': True,
        'movie': booking.movie_title,
        'seat': booking.seat_label,
        'user': booking.user.username,
        'release': booking.movie_release_date,
        'booked_at': booking.booked_at.strftime('%d %b %Y, %H:%M'),
        'status': booking.get_status_display(),
    })


@login_required(login_url='login')
def verify_ticket_view(request):
    """My Tickets page — shows all bookings and QR scanner."""
    return render(request, 'frontend/verify.html')


# Legacy alias
@login_required(login_url='login')
def book_ticket_view(request):
    return redirect('movies')
