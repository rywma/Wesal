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
- **Usability feedback:** a tester found the navigation hard to follow, so we added a guided site tour that walks first-time users through the main pages step by step.

## 2. Challenges & Solutions

| Challenge | Solution |
|---|---|
| Two players could book the same venue at the same time | The backend checks the venue, date and time before saving a match, so the same slot cannot be booked twice |
| Players who joined a full match did not always pay | The host pays first, and once the match is full, players have 5 minutes to pay before their spot is released |
| New database fields were added without migrations, which broke the deployed backend | We added the missing migrations and checked for them before merging |
| Venue owners pasted any link as the location, so the map showed the wrong place | The backend only accepts Google Maps links, and Match Details opens the owner's link |
| Venues in Host a Game were hardcoded, so approved venues never appeared | Approved venues are now loaded from the backend, with their open days, hours and max players |
| A cut-off CSS file broke the frontend build | We fixed the file and now run the build before merging |

## 3. Lessons Learned

Throughout the development of Wesal, we gained practical experience in building, testing, and improving a full-stack application. The following table summarizes our key successes, challenges, their impact on the project, and how these experiences can guide our future projects.

| Type | What Happened | Impact | Lesson Learned | Future Action |
|---|---|---|---|---|
| Win | Testing Wesal using multiple user accounts | Helped validate booking and joining flows from different user perspectives | Testing interactions between users is as important as testing individual features | Create structured test scenarios for different user roles |
| Win | Receiving mentor feedback throughout development | Helped identify important scenarios and improve application reliability | External feedback provides perspectives that developers may overlook | Include regular feedback sessions in future project stages |
| Win | Refining features throughout development | Improved functionality and user experience beyond the initial implementation | Initial requirements can evolve as the project develops | Continue using an iterative development approach |
| Win | Testing simultaneous venue bookings | Confirmed that conflicting bookings were prevented during testing | Booking systems must account for concurrent user actions | Include concurrency testing in future projects |
| Win | Testing payment expiration and match cancellation | Confirmed that cancelled bookings released venue availability in the tested scenario | Testing should cover both successful and unsuccessful user flows | Explore automated end-to-end testing |
| Issue | Changing from individual badges to a cumulative points system | Required adjustments to the existing implementation | Changes to features can affect multiple parts of the application | Evaluate the impact on frontend and backend before implementing changes |
| Issue | Backend functionality was not always clearly reflected in the frontend | Some system outcomes were not immediately clear to users | Technical functionality and clear user feedback are equally important | Include visual feedback and system states in feature acceptance criteria |

These experiences helped us develop a better understanding of software development beyond writing code, including system reliability, user experience, testing, and adapting to changing requirements.

## 4. Team Retrospective

**What worked well**
- Clear roles: each member owned their part of the frontend or backend, so work could happen in parallel.
- Every change went through a pull request, so everyone could see what changed before it was merged.
- Working in 3 sprints with clear goals kept us on track.

**Challenges and how we solved them**
- Some backend features were finished before the frontend was ready to use them. We solved this by writing in each pull request what the other side needed to do.
- Some merges broke the deployed app. We started checking the build and migrations before merging.

**How we can improve**
- Agree on the API (endpoints and fields) before frontend and backend start a feature.
- Test the full flow on the deployed app after each merge, not only locally.

## 5. Project Deliverables

- Presentation: [WESAL_Final_Presentation.pdf](WESAL_Final_Presentation.pdf)
- Landing Page: https://wesal-landing-page.my.canva.site/
- YouTube Demo: https://youtu.be/RkQTWgLehXE
- Deployed Application: https://wesal-frontend.onrender.com
