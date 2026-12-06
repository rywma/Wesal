# Wesal: Stage 5 Project Closure

This document closes the Wesal project. It summarizes the final results, compares them with the objectives in our [Project Charter](../stage2/README.md), documents testing and the challenges we solved, and records our lessons learned and team retrospective.

| Deliverable | Link |
|---|---|
| Live application | [wesal-frontend.onrender.com](https://wesal-frontend.onrender.com) |
| Landing page | [wesal-landing-page.my.canva.site](https://wesal-landing-page.my.canva.site/) |
| Demo video | [YouTube](https://youtu.be/RkQTWgLehXE) |
| Demo video (MP4) | [Wesal_Demo.mp4](https://github.com/user-attachments/assets/064b0b3b-ad35-430f-ae12-08e4485e5f65) |
| Presentation (PDF) | [WESAL_Final_Presentation.pdf](WESAL_Final_Presentation.pdf) |
| Source code | [github.com/rywma/Wesal](https://github.com/rywma/Wesal) |

## Table of Contents

- [1. Results Summary](#1-results-summary)
- [2. Testing and Quality](#2-testing-and-quality)
- [3. Challenges and Solutions](#3-challenges-and-solutions)
- [4. Lessons Learned](#4-lessons-learned)
- [5. Team Retrospective](#5-team-retrospective)
- [6. Project Deliverables](#6-project-deliverables)

---

## 1. Results Summary

Wesal is live at [wesal-frontend.onrender.com](https://wesal-frontend.onrender.com). Players can find, join and organize sports matches in one place and split the cost fairly.

### 1.1 MVP Core Functionalities

- **Accounts:** sign up, log in and log out.
- **Find games:** browse matches and filter by sport, date and location.
- **Match details:** date, time, venue, players, open spots, each player's share and an "Open in Google Maps" link.
- **Join and leave:** join a match with one tap or leave it.
- **Host a game:** choose a sport, format and venue to create a match. The host is added as the first player.
- **Invitations:** invite friends by email. They can accept or decline.
- **Fair cost split:** the venue price is divided equally, so every player pays the same share.
- **Payments:** players pay their share with a test card through Moyasar. The host pays first, and once the match is full, players have 5 minutes to pay.
- **No double booking:** the same venue and time cannot be booked twice.

### 1.2 Comparison with the Project Charter

| Charter Objective | What We Delivered | Status |
|---|---|---|
| Help players find and join matches by sport, date and location | Browse with sport, date and location filters, join and leave in one tap | Achieved |
| Let organizers create a match and invite players in one simple flow | Host a Game, invitations by email, and match cancellation | Achieved |
| Make paying fair and clear, with each share calculated and payment status tracked | Equal cost split, Moyasar test payments, and the host can see who has paid | Achieved |

- **All 3 charter objectives and all 8 in-scope features were delivered.**
- **Cost splitting went beyond the charter:** instead of a simulated payment, players pay through Moyasar's test mode, and every payment is verified by the backend.
- **Match management was refined during development:** hosts can view players and cancel a match. We chose not to allow editing after creation, so a match's venue and price stay fixed once players have paid.

### 1.3 Beyond the Original Scope

These features were listed as out of scope in the charter, and we built them once the core was complete:

- **Challenges:** monthly goals such as "Play 5 Football matches", with progress tracking.
- **Points, badges and leaderboards:** points for playing and winning, badge levels, a leaderboard and player cards.
- **Venue requests and admin dashboard:** venue owners list their venues, admins approve them, and approved venues become available in Host a Game.
- **Guided site tour** for first-time users.

### 1.4 Key Metrics

| Metric | Result |
|---|---|
| Pull requests merged during the 3 sprints | 61 (about 20 per sprint) |
| Sprint goals completed | 22 of 25 (88%) |
| Bugs found and fixed | 18 of 18 (100%) |
| User stories implemented | 12 of 12 |
| Automated backend tests | 77 tests across 4 suites (see [section 2](#2-testing-and-quality)) |

Sprint-by-sprint numbers are documented in [Stage 4, section 2.3](../stage4/README.md#23-sprint-metrics).

---

## 2. Testing and Quality

### 2.1 Automated Tests

| Test suite | What it covers | Tests | Result |
|---|---|---|---|
| `matches` | Creating, joining and leaving matches, double booking, venue requests and approved venues | 41 | 39 passed, 2 failed (see note) |
| `payments` | Paying a share, rejecting wrong amounts and duplicate payments, payment status | 11 | All passed |
| `challenges` | Joining challenges, progress, points and badges | 12 | All passed |
| `integration_tests` | Full journeys across apps: host pays first, players join, pay and get confirmed | 13 | All passed |

**Note:** the 2 failing tests check match editing, which we removed on purpose. They test a feature that no longer exists and will be removed.

**How to run the tests** (from the `stage4` folder):

```bash
PYTHONPATH=Backend python manage.py test matches payments challenges integration_tests
```

### 2.2 Bug Resolution

- **Integration testing found 4 bugs** that feature-level tests had missed, including matches opening before the host paid. All 4 were fixed in the same pull request.
- **14 bug-fix pull requests** were merged during the sprints, for example fixes for a missing payment migration, payment confirmation and hosted matches.
- **After the sprints,** we fixed a missing migration and a cut-off CSS file that broke the frontend build.

### 2.3 Manual Testing

We tested the main journeys on the deployed app with several accounts at the same time: a host, players and an admin. This covered joining a full match, paying within the 5-minute window, booking the same venue and time from two accounts, invitations, and approving a venue request. Feedback from a tester who found the navigation hard to follow led to the guided site tour.

---

## 3. Challenges and Solutions

| Challenge | Solution | Fixed in |
|---|---|---|
| Two players could book the same venue at the same time | The backend checks the venue, date and time before saving a match, so the same slot cannot be booked twice | [PR #67](https://github.com/rywma/Wesal/pull/67) |
| Players who joined a full match did not always pay | The host pays first, and once the match is full, players have 5 minutes to pay before their spot is released | [PR #52](https://github.com/rywma/Wesal/pull/52), [PR #67](https://github.com/rywma/Wesal/pull/67) |
| Hosts could switch to a more expensive venue after players had paid | Match editing was removed, and hosts can only cancel | [PR #60](https://github.com/rywma/Wesal/pull/60) |
| New database fields were added without migrations, which broke the deployed backend | We added the missing migrations and now check for them before merging | [PR #55](https://github.com/rywma/Wesal/pull/55), [PR #78](https://github.com/rywma/Wesal/pull/78) |
| Venue owners could paste any link as the location, so the map showed the wrong place | The backend only accepts Google Maps links, and Match Details opens the owner's link | [PR #81](https://github.com/rywma/Wesal/pull/81) |
| Venues in Host a Game were hardcoded, so approved venues never appeared | Approved venues are loaded from the backend, with their open days, hours and maximum players | [PR #81](https://github.com/rywma/Wesal/pull/81), [PR #84](https://github.com/rywma/Wesal/pull/84) |
| A cut-off CSS file broke the frontend build | We fixed the file and now run the build before merging | [PR #85](https://github.com/rywma/Wesal/pull/85) |

---

## 4. Lessons Learned

Throughout the development of Wesal, we gained practical experience in building, testing and improving a full-stack application. The table below summarizes our key successes and issues, their impact, and how they will guide our future projects.

| Type | What Happened | Impact | Lesson Learned | Future Action |
|---|---|---|---|---|
| Win | Testing Wesal with multiple user accounts | Validated booking and joining flows from different user perspectives | Testing interactions between users is as important as testing individual features | Create structured test scenarios for each user role |
| Win | Receiving mentor feedback throughout development | Identified important scenarios and improved reliability | External feedback reveals issues that developers may overlook | Schedule regular feedback sessions in future projects |
| Win | Refining features during development | Improved functionality and user experience beyond the first version | Requirements evolve as a project develops | Keep an iterative development approach |
| Win | Testing simultaneous venue bookings | Confirmed that conflicting bookings were prevented | Booking systems must handle users acting at the same time | Include concurrency testing in future projects |
| Win | Testing payment expiry and match cancellation | Confirmed that cancelled bookings released the venue slot | Testing should cover both successful and failed user flows | Explore automated end-to-end testing |
| Issue | Changing from individual badges to a cumulative points system | Required changes across the existing implementation | A feature change can affect many parts of the application | Assess the impact on frontend and backend before making changes |
| Issue | Some system states, such as payment deadlines and booking results, needed clearer messages for users | Users sometimes needed extra guidance to understand what happened after an action | Clear user feedback matters as much as the functionality itself | Plan the user-facing message for each system state together with the feature |

---

## 5. Team Retrospective

Our retrospective looked back on the whole project using three guiding questions.

### 5.1 What worked well as a team?

- **Clear roles:** each member owned their area, so work could happen in parallel.
- **Pull requests for every change:** everyone could see what changed before it was merged.
- **Three sprints with clear goals** kept us on track and made progress easy to measure.

### 5.2 What challenges did we face, and how were they resolved?

- **Backend features were sometimes finished before the frontend was ready to use them.** We started writing in each pull request exactly what the other side needed to do.
- **Some merges broke the deployed app.** We started checking the build and migrations before merging.

### 5.3 How can we improve collaboration in the future?

- Agree on the API (endpoints and fields) before frontend and backend start a feature.
- Test the full flow on the deployed app after each merge, not only locally.
- Keep the README updated during each sprint instead of at the end.

### 5.4 How Our Roles Worked in Practice

| Role | Member | How the role was carried out |
|---|---|---|
| Project Manager and Backend Developer | Ahad | Planned the sprints, tracked scope and progress, and built backend features such as venue requests, admin approval and the player profile endpoint |
| Frontend Developer | Hadeel | Built the React pages and connected them to the API |
| Backend Engineer | Jouri | Built the Django REST API, database models and payment verification |
| UI/UX Designer | Reema | Designed the interface and reviewed changes against the design |
| Source control (shared) | All | One branch and one pull request per task, with descriptive pull request titles and review before merging |
| Quality assurance (shared) | All | Automated backend and integration tests, plus manual testing with multiple accounts on the deployed app |

---

## 6. Project Deliverables

| Deliverable | Link |
|---|---|
| Final report | This document |
| Presentation (PDF) | [WESAL_Final_Presentation.pdf](WESAL_Final_Presentation.pdf) |
| Demo video | [YouTube](https://youtu.be/RkQTWgLehXE) |
| Demo video (MP4) | [Wesal_Demo.mp4](https://github.com/user-attachments/assets/064b0b3b-ad35-430f-ae12-08e4485e5f65) |
| Landing page | [wesal-landing-page.my.canva.site](https://wesal-landing-page.my.canva.site/) |
| Live application | [wesal-frontend.onrender.com](https://wesal-frontend.onrender.com) |
| Source code | [github.com/rywma/Wesal](https://github.com/rywma/Wesal) |
| All pull requests | [Merged pull requests](https://github.com/rywma/Wesal/pulls?q=is%3Apr+is%3Amerged) |

### Demo Video

https://github.com/user-attachments/assets/064b0b3b-ad35-430f-ae12-08e4485e5f65
