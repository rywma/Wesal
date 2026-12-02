import { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import Navbar from '../components/Navbar.jsx';
import Footer from '../components/Footer.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { getChallenges } from '../services/challengesApi.js';
import { challengeDaysLeft, challengeGoal } from '../utils/matchHelpers.js';
import '../styles/Home.css';
import '../styles/Challenges.css';
import '../styles/Footer.css';

const SPORTS = ['Padel', 'Football', 'Basketball', 'Volleyball', 'Tennis'];

// The one challenge to show on Home: one I'm working on first, then one I could join
function pickChallenge(challenges) {
    // is_active comes from the backend: today is between the start and end dates
    const live = challenges.filter((c) => c.is_active);
    return (
        live.find((c) => c.joined && !c.completed) ||
        live.find((c) => !c.joined) ||
        null
    );
}

function Home() {
    const { isLoggedIn, tokens } = useAuth();
    const [challenge, setChallenge] = useState(null);
    const howSectionRef = useRef(null);
    const [showHowSteps, setShowHowSteps] = useState(false);
    const whySectionRef = useRef(null);
    const [showWhyItems, setShowWhyItems] = useState(false);

    // challenges need an account, so this only runs when logged in
    useEffect(() => {
        if (!isLoggedIn || !tokens?.access) {
            setChallenge(null);
            return;
        }
        getChallenges(tokens.access)
            .then((data) => {
                if (data.success) setChallenge(pickChallenge(data.results || []));
            })
            .catch((error) => console.error('Home challenge error:', error));
    }, [isLoggedIn, tokens?.access]);

    useEffect(() => {
        const section = howSectionRef.current;
        if (!section) return;

        const observer = new IntersectionObserver(
            ([entry]) => {
                if (entry.isIntersecting) {
                    setShowHowSteps(true);
                    observer.disconnect();
                }
            },
            { threshold: 0.5 }
        );

        observer.observe(section);

        return () => observer.disconnect();
    }, []);

    useEffect(() => {
        const section = whySectionRef.current;
        if (!section) return;

        const observer = new IntersectionObserver(
            ([entry]) => {
                if (entry.isIntersecting) {
                    setShowWhyItems(true);
                    observer.disconnect();
                }
            },
            { threshold: 0.4 }
        );

        observer.observe(section);

        return () => observer.disconnect();
    }, []);


    function renderChallenge() {
        const left = challengeDaysLeft(challenge);
        const done = Math.min(challenge.progress ?? 0, challenge.target);
        const sport = challenge.sport ? challenge.sport.toLowerCase() : 'any';

        return (
            <section className="challenge-section">
                <h2>This month’s challenge</h2>
                <p>Take on the challenge, reach your goal, and earn points</p>

                <ul className="challenges-list">
                    <li className={`challenge-row sport-${sport}`}>
                        <p className="challenge-row-days">
                            {left.number}
                            <span>{left.label}</span>
                        </p>

                        <div>
                            <p className="challenge-row-sport">{challenge.sport || 'Any sport'}</p>
                            <Link to={`/challenges/${challenge.id}`} className="challenge-row-title">
                                {challenge.title}
                            </Link>
                        </div>

                        <div className="challenge-row-goal">
                            <p>{challengeGoal(challenge)}</p>
                            {challenge.joined && (
                                <div className="progress">
                                    <div className="progress-track">
                                        <div
                                            className="progress-fill"
                                            style={{ width: `${(done * 100) / challenge.target}%` }}
                                        />
                                    </div>
                                    <span>{done} of {challenge.target}</span>
                                </div>
                            )}
                        </div>

                        <p className="challenge-row-players">
                            {challenge.players_count} {challenge.players_count === 1 ? 'player' : 'players'}
                        </p>

                        <span className={challenge.joined ? 'challenge-view' : 'challenge-join'}>
                            {challenge.joined ? 'View' : 'See challenge'}
                        </span>
                    </li>
                </ul>

                <Link to="/challenges" className="challenge-section-all">All challenges</Link>
            </section>
        );
    }

    return (
        <div className="home">
            <Navbar />

            <main>
                <section className="hero">
                    <div className="hero-content">
                        <h1 className="hero-shiny-title">Never miss a game</h1>

                        <p className="hero-shiny-description">
                            Find people near you to play football,
                            padel, basketball and more
                        </p>

                        <Link to="/matches" className="explore-btn">
                            Explore Matches
                        </Link>
                    </div>


                </section>

                <section className="sports-section" id="sports">
                    <h2>Whatever you play, there’s a game</h2>
                    <p>Find your sport and start playing</p>

                    <div className="sports-marquee">
                        <div className="sports-track">
                            {[0, 1].map((copy) => (
                                <ul
                                    key={copy}
                                    className="sports-list"
                                    aria-hidden={copy === 1}
                                >
                                    {SPORTS.map((sport) => (
                                        <li
                                            key={`${copy}-${sport}`}
                                            className={`sport-${sport.toLowerCase()}`}
                                        >
                                            <Link
                                                to={`/matches?sport=${sport}`}
                                                tabIndex={copy === 1 ? -1 : undefined}
                                            >
                                                {sport}
                                            </Link>
                                        </li>
                                    ))}
                                </ul>
                            ))}
                        </div>
                    </div>
                </section>

                {challenge && renderChallenge()}


                <section className="familiar-section">
                    <div className="familiar-heading">
                        <h2>Sound familiar?</h2>
                        <p>We've all been there. Wesal gets it</p>
                    </div>

                    <div className="familiar-grid">
                        <article className="familiar-card">
                            <div className="familiar-card-header">

                                <span className="familiar-tag">THE NO-SHOW</span>
                                <h3>The friend who bailed</h3>
                            </div>
                            <div className="familiar-chat">
                                <p className="chat-bubble sent">Tennis at 7? 🎾</p>
                                <p className="chat-bubble received">I'm in!</p>
                                <p className="chat-bubble received">
                                    Bro I can't make it 💀
                                </p>
                            </div>

                            <p className="familiar-ending">
                                Don't cancel. Find another player
                            </p>
                        </article>

                        <article className="familiar-card">
                            <div className="familiar-card-header">
                                <span className="familiar-tag">NEW IN TOWN</span>
                                <h3>New city, no teammates</h3>
                            </div>
                            <div className="familiar-chat">
                                <p className="chat-bubble sent">
                                    Just moved to Riyadh
                                </p>
                                <p className="chat-bubble sent">
                                    Where's everyone playing?
                                </p>
                                <p className="chat-bubble received">👀</p>
                            </div>

                            <p className="familiar-ending">
                                New city. New teammates
                            </p>
                        </article>

                        <article className="familiar-card">
                            <div className="familiar-card-header">
                                <span className="familiar-tag">THE SPORTY FRIEND</span>
                                <h3>The odd one out</h3>
                            </div>

                            <div className="familiar-chat">
                                <p className="chat-bubble sent">
                                    Padel this weekend?
                                </p>
                                <p className="chat-bubble received">
                                    Brunch instead? 🥐
                                </p>
                                <p className="chat-bubble sent">
                                    Again?? 😭
                                </p>
                            </div>

                            <p className="familiar-ending">
                                Find people who get your game
                            </p>
                        </article>
                    </div>
                </section>


                <section
                    ref={howSectionRef}
                    className={`how-section ${showHowSteps ? 'is-visible' : ''}`}
                >
                    <div className="how-heading">
                        <span className="section-label">THREE STEPS TO GAME DAY</span>
                        <h2>How Wesal Works</h2>
                    </div>

                    <div className="how-steps">
                        <div className="how-step" style={{ '--step-delay': '0s' }}>
                            <span className="step-number">1</span>
                            <h3>Find a Match</h3>
                            <p>Discover local matches in your favorite sport</p>
                        </div>

                        <div className="how-step" style={{ '--step-delay': '0.6s' }}>
                            <span className="step-number">2</span>
                            <h3>Join and Pay</h3>
                            <p>Reserve your spot and pay your share</p>
                        </div>

                        <div className="how-step" style={{ '--step-delay': '1.2s' }}>
                            <span className="step-number">3</span>
                            <h3>Show Up and Play</h3>
                            <p>Meet your teammates and enjoy the game</p>
                        </div>
                    </div>
                </section>


                <section
                    ref={whySectionRef}
                    className={`why-section ${showWhyItems ? 'is-visible' : ''}`}
                >
                    <h2>Why Wesal?</h2>

                    <div className="why-grid">
                        <div className="why-item">
                            <span className="why-number">1 / CONNECTION</span>
                            <h3>Meet New Players</h3>
                            <p>Connect with people who enjoy the same sports as you</p>
                        </div>

                        <div className="why-item">
                            <span className="why-number">2 / FAIR PLAY</span>
                            <h3>Split the Cost</h3>
                            <p>Split venue costs equally and pay only your share</p>
                        </div>

                        <div className="why-item">
                            <span className="why-number">3 / MOMENTUM</span>
                            <h3>Take on Challenges</h3>
                            <p>Stay active, complete challenges and earn points</p>
                        </div>
                    </div>
                </section>


            </main>

            <Footer />
        </div>
    );
}

export default Home;
