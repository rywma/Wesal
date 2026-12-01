# Admin side of venue requests: see the pending ones, approve them into Host a Game, or reject them.
# (Venue owners submit them with Ahaad's VenueRequestCreateAPIView.)
from datetime import date

from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response

from .models import Sport, VenueRequest
from .serializers import VenueRequestSerializer


# Admin dashboard: every venue request still waiting for review, oldest first
@api_view(['GET'])
@permission_classes([IsAdminUser])
def pending_venue_requests(request):
    requests = VenueRequest.objects.filter(status=VenueRequest.Status.PENDING).order_by('created_at')
    return Response(VenueRequestSerializer(requests, many=True).data)


# Approve: the venue becomes available in Host a Game, where players pick it to create a match
@api_view(['POST'])
@permission_classes([IsAdminUser])
def approve_venue_request(request, request_id):
    with transaction.atomic():
        # lock the request so two admins can't approve it twice
        venue_request = get_object_or_404(VenueRequest.objects.select_for_update(), pk=request_id)
        if venue_request.status != VenueRequest.Status.PENDING:
            return Response({'error': 'This request was already reviewed.'}, status=status.HTTP_400_BAD_REQUEST)

        # the owner picks the sport and players on the form; the admin can still change them when approving
        sport = Sport.objects.filter(pk=request.data.get('sport_id')).first() or venue_request.sport
        if not sport:
            return Response({'error': 'A valid sport_id is required.'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            max_players = int(request.data.get('max_players') or venue_request.max_players or 0)
        except (TypeError, ValueError):
            max_players = 0
        if max_players < 2:
            return Response({'error': 'max_players must be at least 2.'}, status=status.HTTP_400_BAD_REQUEST)

        venue_request.sport = sport
        venue_request.max_players = max_players
        venue_request.status = VenueRequest.Status.APPROVED
        venue_request.save(update_fields=['sport', 'max_players', 'status'])

    return Response({'venue': venue_details(venue_request)}, status=status.HTTP_200_OK)


# what Host a Game needs to show an approved venue
def venue_details(venue):
    return {
        'id': venue.id,
        'name': venue.facility_name,
        'area': venue.location,
        'sport': venue.sport.name if venue.sport else None,
        'max_players': venue.max_players,
        'price': venue.total_cost,
        'first_day': venue.date,
        'last_day': venue.end_date or venue.date,
        'opens_at': venue.time,
        'closes_at': venue.end_time,
        'maps_link': venue.google_maps_link,
    }


# Host a Game: approved venues that are still open, for one sport if ?sport= is sent
@api_view(['GET'])
@permission_classes([AllowAny])
def approved_venues(request):
    today = date.today()
    venues = (VenueRequest.objects.filter(status=VenueRequest.Status.APPROVED)
              .filter(Q(end_date__gte=today) | Q(end_date__isnull=True, date__gte=today))
              .select_related('sport').order_by('facility_name'))
    sport = request.query_params.get('sport')
    if sport:
        venues = venues.filter(sport__name__iexact=sport)
    return Response([venue_details(venue) for venue in venues])


# Create Match with an approved venue: returns (venue, error)
def check_venue_slot(venue_id, sport, match_date, match_time, max_players):
    venue = VenueRequest.objects.filter(pk=venue_id, status=VenueRequest.Status.APPROVED).first()
    if not venue:
        return None, 'This venue is not available.'
    if venue.sport and venue.sport != sport:
        return None, f'This venue is for {venue.sport.name}.'
    if not venue.date <= match_date <= (venue.end_date or venue.date):
        return None, 'This venue is not open on that day.'
    if match_time < venue.time or (venue.end_time and venue.end_time > venue.time
                                   and match_time >= venue.end_time):
        return None, 'This venue is not open at that time.'
    if venue.max_players and max_players > venue.max_players:
        return None, f'This venue fits at most {venue.max_players} players.'
    return venue, None


# Reject: delete the request for good, nothing goes into Matches
@api_view(['POST'])
@permission_classes([IsAdminUser])
def reject_venue_request(request, request_id):
    with transaction.atomic():
        venue_request = get_object_or_404(VenueRequest.objects.select_for_update(), pk=request_id)
        if venue_request.status != VenueRequest.Status.PENDING:
            return Response({'error': 'This request was already reviewed.'}, status=status.HTTP_400_BAD_REQUEST)
        venue_request.delete()
    return Response({'message': 'The venue request was rejected and deleted.'}, status=status.HTTP_200_OK)
