# Stage 5: Project Closure

## 1. Results Summary

Wesal is live at https://wesal-frontend.onrender.com. 
Players can find, join and organize sports matches in one place and split the cost fairly.

### MVP Core Functionalities

- **Accounts:** sign up, log in and log out.
- **Find games:** browse matches and filter by sport, date and location.
- **Match details:** date, time, venue, players, open spots, each player's share and an "Open in Google Maps" link.
- **Join and leave:** join a match with one tap or leave it.
- **Host a game:** choose a sport, format and venue to create a match. The host is added as the first player.
- **Invitations:** invite friends by email. They can accept or decline.
- **Fair cost split:** the venue price is divided equally, so every player pays the same share.
- **Payments:** players pay their share with a test card through Moyasar. The host pays first, and once the match is full, players have 5 minutes to pay.
- **No double booking:** the same venue and time cannot be booked twice.

### Comparison with the Project Charter

| Charter Objective | What We Delivered | Status |
|---|---|---|
| Help players find and join matches by sport, date and location | Browse with sport, date and location filters, join and leave in one tap | Achieved |
| Let organizers create a match and invite players in one simple flow | Host a Game, invitations by email, and match cancellation | Achieved |
| Make paying fair and clear, with each share calculated and payment status tracked | Equal cost split, Moyasar test payments, and the host can see who has paid | Achieved |

- **All 3 charter objectives and all 8 in-scope features were delivered.**
- **Cost splitting went beyond the charter:** instead of a simulated payment, players pay through Moyasar's test mode, and every payment is verified by the backend.
- **Match management was refined during development:** hosts can view players and cancel a match. We chose not to allow editing after creation, so a match's venue and price stay fixed once players have paid. This keeps every player's share correct.

### Beyond the Original Scope

These features were listed as out of scope in the charter, and we built them once the core was complete:

- **Challenges:** monthly goals such as "Play 5 Football matches", with progress tracking.
- **Points, badges and leaderboards:** points for playing and winning, badge levels, and a leaderboard.
- **Venue requests and admin dashboard:** venue owners list their venues, admins approve them, and approved venues become available in Host a Game.
- **Guided site tour** for first-time users.

### Key Metrics

- **61** pull requests merged across 3 sprints, a steady pace of about 20 per sprint.
- **88%** of planned sprint goals completed (22 of 25).
- **100%** of bugs found were fixed (18 of 18).
- **12 of 12** user stories implemented.
- **Usability test:** [__ users tested, average __ minutes to find and join a match]

## 2. Challenges & Solutions

## 3. Lessons Learned
### What Went Well

- Testing Wesal using multiple accounts helped us validate the match booking and joining experience from different users' perspectives.
- Mentor feedback helped us identify important scenarios, such as duplicate bookings and payment expiration, that needed more attention.
- Developing and refining features throughout the project helped us improve functionality and user experience rather than limiting ourselves to our initial implementation.

### Key Lessons Learned

- We learned that implementing a booking system requires considering what happens when multiple users attempt to book the same venue at the same time.
- Testing the payment process taught us that completing the main user flow is not enough. We also need to consider expired payments, cancelled matches, and venue availability.
- We learned that initial design decisions can change during development, as happened when we moved from individual badges to a cumulative points system.
- We realized that a feature can work correctly on the backend while still being unclear to the user on the frontend. Clear status messages and visual feedback are important parts of the user experience.

### Future Improvements

- Identify edge cases during the planning stage rather than discovering them late in development.
- Create structured test scenarios for different user roles and edge cases.
- Explore automated end-to-end testing to improve application reliability as the project grows.
- Consider the impact of feature changes on both frontend and backend before implementation.

## 4. Team Retrospective

## 5. Project Deliverables

- Presentation:
- Landing Page:
- YouTube Demo:
- Deployed Application: https://wesal-frontend.onrender.com