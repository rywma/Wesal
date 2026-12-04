import re
from datetime import date
from urllib.parse import urlparse

from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Invitation, Match, Participation, Sport


class MatchSerializer(serializers.ModelSerializer):
    # the frontend sends sport_id, and gets the sport name back
    sport_id = serializers.PrimaryKeyRelatedField(source='sport', queryset=Sport.objects.all(), write_only=True)
    sport = serializers.StringRelatedField(read_only=True)
    creator = serializers.CharField(source='creator.first_name', read_only=True)
    creator_id = serializers.IntegerField(read_only=True)
    players_count = serializers.IntegerField(read_only=True)
    spots_left = serializers.IntegerField(read_only=True)
    share_per_player = serializers.DecimalField(max_digits=8, decimal_places=2, read_only=True)
    # the host can pick an opponent by user id, and gets their id + name back
    opponent_id = serializers.PrimaryKeyRelatedField(source='opponent', queryset=get_user_model().objects.all(),
                                                     write_only=True, required=False, allow_null=True)
    opponent = serializers.SerializerMethodField()
    winner = serializers.SerializerMethodField()
    host_payment_expires_at = serializers.DateTimeField(read_only=True)
    payment_expires_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = Match
        fields = [
            'id', 'sport_id', 'sport', 'creator', 'creator_id', 'date', 'time', 'location',
            'max_players', 'total_cost', 'status', 'players_count', 'spots_left', 'share_per_player',
            'opponent_id', 'opponent', 'winner','host_payment_expires_at', 'payment_expires_at',
            'maps_link', 'contact_number', 'description',
        ]
        # the venue details come from an approved venue request, not from the create form
        read_only_fields = ['status', 'maps_link', 'contact_number', 'description']

    def person(self, user):
        return {'id': user.id, 'name': user.first_name} if user else None

    def get_opponent(self, match):
        return self.person(match.opponent)

    def get_winner(self, match):
        return self.person(match.winner)

    def validate_date(self, value):
        if value < date.today():
            raise serializers.ValidationError('The match date cannot be in the past.')
        return value


class PaymentStatusSerializer(serializers.ModelSerializer):
    # one player's share and payment status in a match
    user_id = serializers.IntegerField(source='user.id', read_only=True)
    name = serializers.CharField(source='user.first_name', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = Participation
        fields = ['user_id', 'name', 'email', 'payment_amount', 'payment_status']
        read_only_fields = ['payment_amount']


class CreatorProfileSerializer(serializers.ModelSerializer):
    # the host's public info (no email, anyone can open a match)
    name = serializers.CharField(source='first_name', read_only=True)

    class Meta:
        model = get_user_model()
        fields = ['id', 'name']


class ParticipantSerializer(serializers.ModelSerializer):
    # one player in the match details, with their payment badge
    user_id = serializers.IntegerField(source='user.id', read_only=True)
    name = serializers.CharField(source='user.first_name', read_only=True)

    class Meta:
        model = Participation
        fields = ['user_id', 'name', 'payment_amount', 'payment_status']


class MatchDetailSerializer(MatchSerializer):
    creator = CreatorProfileSerializer(read_only=True)
    participants = serializers.SerializerMethodField()

    class Meta(MatchSerializer.Meta):
        fields = MatchSerializer.Meta.fields + ['participants']

    def get_participants(self, match):
        # only players still in the match, not the ones who left
        players = match.participations.filter(status=Participation.Status.JOINED).select_related('user')
        return ParticipantSerializer(players, many=True).data


class InvitationSerializer(serializers.ModelSerializer):
    # one invitation, with who sent it and the match it's for
    sender = serializers.CharField(source='sender.first_name', read_only=True)
    match = MatchSerializer(read_only=True)

    class Meta:
        model = Invitation
        fields = ['id', 'sender', 'match', 'status']

class MatchUpdateSerializer(serializers.ModelSerializer):
    # fields the creator is allowed to edit (sport can't be changed)
    class Meta:
        model = Match
        fields = ['date', 'time', 'location', 'max_players', 'total_cost']

    def validate_date(self, value):
        if value < date.today():
            raise serializers.ValidationError('The match date cannot be in the past.')
        return value

    def validate_max_players(self, value):
        if value < 2:
            raise serializers.ValidationError('A match needs at least 2 players.')
        # can't go below the number of players who already joined
        joined = self.instance.participations.filter(
            status=Participation.Status.JOINED
        ).count()
        if value < joined:
            raise serializers.ValidationError(
                f'Cannot set max players below the {joined} players already joined.'
            )
        return value

    def validate_total_cost(self, value):
        if value < 0:
            raise serializers.ValidationError('Total cost cannot be negative.')
        return value
from rest_framework import serializers
from .models import VenueRequest

class VenueRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = VenueRequest
        fields = '__all__'
        read_only_fields = ['id', 'status', 'created_at']
        # nullable in the database only so older requests keep working; new requests must send them
        extra_kwargs = {
            'sport': {'required': True, 'allow_null': False},
            'max_players': {'required': True, 'allow_null': False},
            'end_time': {'required': True, 'allow_null': False},
        }

    # only Google Maps links, so players get a real location when they tap "Open in Google Maps"
    def validate_google_maps_link(self, value):
        link = urlparse(value)
        host = (link.hostname or '').lower()
        # short links from the Maps app, and share.google / g.co links from Google Search and the Google app
        is_short_link = (host in ('maps.app.goo.gl', 'share.google')
                         or (host == 'goo.gl' and link.path.startswith('/maps'))
                         or (host == 'g.co' and link.path.startswith('/kgs')))
        # google.com, google.sa, google.com.sa, google.co.uk ... but not google.com.evil.com
        google = r'google\.(com|[a-z]{2}|com\.[a-z]{2}|co\.[a-z]{2})'
        is_maps_site = re.fullmatch(r'maps\.' + google, host) is not None
        is_google_maps_page = (re.fullmatch(r'(www\.)?' + google, host) is not None
                               and link.path.startswith('/maps'))
        if not (is_short_link or is_maps_site or is_google_maps_page):
            raise serializers.ValidationError('Please paste a Google Maps link.')
        return value