from datetime import date, timedelta

from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from matches.models import Match, Sport, VenueRequest

DAY = date.today() + timedelta(days=3)


class VenueRequestAdminTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username='admin@test.com', email='admin@test.com',
                                              password='pass12345', first_name='Admin', is_staff=True)
        self.owner = User.objects.create_user(username='owner@test.com', email='owner@test.com',
                                              password='pass12345', first_name='Owner')
        self.tennis = Sport.objects.create(name='Tennis')
        self.submission = self.submit()
        self.client.force_authenticate(self.admin)

    def submit(self, time='16:00', facility='Malqa Tennis Court'):
        return VenueRequest.objects.create(
            facility_name=facility, location='Al Malqa', google_maps_link='https://maps.google.com/?q=malqa',
            date=DAY, time=time, total_cost=200, contact_number='0500000000',
            description='Indoor court')

    def approve(self, submission=None, body=None):
        body = body if body is not None else {'sport_id': self.tennis.id, 'max_players': 4}
        return self.client.post(f'/venue-requests/{(submission or self.submission).id}/approve/', body,
                                format='json')

    def test_admin_sees_pending_requests(self):
        reviewed = self.submit(time='18:00')
        reviewed.status = VenueRequest.Status.APPROVED
        reviewed.save()
        rows = self.client.get('/venue-requests/pending/').data
        self.assertEqual([r['id'] for r in rows], [self.submission.id])
        self.assertEqual(rows[0]['facility_name'], 'Malqa Tennis Court')

    def test_only_admins_can_use_the_dashboard(self):
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.get('/venue-requests/pending/').status_code, 403)
        self.assertEqual(self.approve().status_code, 403)
        self.assertEqual(self.client.post(f'/venue-requests/{self.submission.id}/reject/').status_code, 403)
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get('/venue-requests/pending/').status_code, 401)

    def test_approve_makes_the_venue_available_in_host_a_game(self):
        response = self.approve()
        self.assertEqual(response.status_code, 200)
        # approving no longer creates a match, players create it from Host a Game
        self.assertFalse(Match.objects.exists())
        self.submission.refresh_from_db()
        self.assertEqual((self.submission.status, self.submission.sport, self.submission.max_players),
                         (VenueRequest.Status.APPROVED, self.tennis, 4))
        self.assertEqual(self.client.get('/venue-requests/pending/').data, [])
        # Host a Game lists it, also without logging in
        self.client.force_authenticate(None)
        venues = self.client.get('/venue-requests/approved/', {'sport': 'Tennis'}).data
        self.assertEqual([(v['id'], v['name'], v['area'], v['sport'], v['max_players'], v['maps_link'])
                          for v in venues],
                         [(self.submission.id, 'Malqa Tennis Court', 'Al Malqa', 'Tennis', 4,
                           'https://maps.google.com/?q=malqa')])
        self.assertEqual(self.client.get('/venue-requests/approved/', {'sport': 'Football'}).data, [])

    def test_approve_uses_the_owners_sport_and_players(self):
        self.submission.sport, self.submission.max_players = self.tennis, 2
        self.submission.save()
        self.assertEqual(self.approve(body={}).status_code, 200)
        self.submission.refresh_from_db()
        self.assertEqual((self.submission.sport, self.submission.max_players), (self.tennis, 2))

    def test_pending_and_past_venues_are_not_listed(self):
        old = self.submit(facility='Old Court')
        old.date = DAY - timedelta(days=10)
        old.status = VenueRequest.Status.APPROVED
        old.sport = self.tennis
        old.save()
        self.assertEqual(self.client.get('/venue-requests/approved/').data, [])

    def test_cannot_approve_twice(self):
        self.approve()
        self.assertEqual(self.approve().status_code, 400)

    def test_approve_needs_sport_and_players(self):
        self.assertEqual(self.approve(body={'max_players': 4}).status_code, 400)
        self.assertEqual(self.approve(body={'sport_id': self.tennis.id, 'max_players': 1}).status_code, 400)
        self.submission.refresh_from_db()
        self.assertEqual(self.submission.status, VenueRequest.Status.PENDING)

    def test_reject_deletes_without_a_match(self):
        response = self.client.post(f'/venue-requests/{self.submission.id}/reject/')
        self.assertEqual(response.status_code, 200)
        self.assertFalse(VenueRequest.objects.exists())
        self.assertFalse(Match.objects.exists())

    def test_cannot_reject_an_approved_request(self):
        self.approve()
        self.assertEqual(self.client.post(f'/venue-requests/{self.submission.id}/reject/').status_code, 400)

    def test_unknown_request(self):
        self.assertEqual(self.client.post('/venue-requests/999/reject/').status_code, 404)


class GoogleMapsLinkTests(APITestCase):
    def check(self, link):
        from rest_framework.exceptions import ValidationError
        from matches.serializers import VenueRequestSerializer
        try:
            VenueRequestSerializer().validate_google_maps_link(link)
            return True
        except ValidationError:
            return False

    def test_google_maps_links_are_accepted(self):
        for link in ['https://maps.app.goo.gl/AbC12xyz',
                     'https://goo.gl/maps/xyz',
                     'https://www.google.com/maps/place/Al+Waha/@24.80,46.61,17z',
                     'https://www.google.com.sa/maps?q=24.80,46.61',
                     'https://maps.google.com/?q=malqa',
                     'https://google.com/maps/search/?api=1&query=Al+Malqa',
                     'https://share.google/abc123',
                     'https://g.co/kgs/abc123']:
            self.assertTrue(self.check(link), link)

    def test_other_links_are_rejected(self):
        for link in ['https://example.com/maps',
                     'https://www.google.com/search?q=pitch',
                     'https://maps.apple.com/?q=malqa',
                     'https://google.com.evil.com/maps',
                     'https://goo.gl/abc']:
            self.assertFalse(self.check(link), link)


class HostAtApprovedVenueTests(APITestCase):
    def setUp(self):
        self.host = User.objects.create_user(username='host@test.com', email='host@test.com',
                                             password='pass12345', first_name='Host')
        self.tennis = Sport.objects.create(name='Tennis')
        self.football = Sport.objects.create(name='Football')
        self.venue = VenueRequest.objects.create(
            facility_name='Malqa Tennis Court', location='Al Malqa', google_maps_link='https://maps.app.goo.gl/abc',
            date=DAY, end_date=DAY + timedelta(days=2), time='16:00', end_time='22:00', sport=self.tennis,
            max_players=4, total_cost=200, contact_number='0500000000', description='Indoor court',
            status=VenueRequest.Status.APPROVED)
        self.client.force_authenticate(self.host)

    def host_game(self, **changes):
        body = {'venue_id': self.venue.id, 'sport_id': self.tennis.id, 'date': str(DAY + timedelta(days=1)),
                'time': '18:00', 'location': 'anything', 'max_players': 4, 'total_cost': 1}
        body.update(changes)
        return self.client.post('/matches/', body, format='json')

    def test_match_takes_the_venue_details(self):
        response = self.host_game()
        self.assertEqual(response.status_code, 201)
        match = Match.objects.get()
        # name, price and Google Maps link come from the venue, not from what the page sent
        self.assertEqual((match.location, match.total_cost, match.maps_link, match.contact_number),
                         ('Malqa Tennis Court, Al Malqa', 200, 'https://maps.app.goo.gl/abc', '0500000000'))
        self.assertEqual(match.status, Match.Status.PENDING_PAYMENT)

    def test_venue_must_be_open_then(self):
        self.assertIn('not open on that day', self.host_game(date=str(DAY + timedelta(days=5))).data['error'])
        self.assertIn('not open at that time', self.host_game(time='23:00').data['error'])
        self.assertIn('not open at that time', self.host_game(time='10:00').data['error'])
        self.assertFalse(Match.objects.exists())

    def test_venue_rules(self):
        self.assertIn('for Tennis', self.host_game(sport_id=self.football.id).data['error'])
        self.assertIn('at most 4', self.host_game(max_players=6).data['error'])
        self.venue.status = VenueRequest.Status.PENDING
        self.venue.save()
        self.assertIn('not available', self.host_game().data['error'])

    def test_same_slot_cannot_be_booked_twice(self):
        self.assertEqual(self.host_game().status_code, 201)
        self.assertIn('already booked', self.host_game().data['error'])
