import '../styles/Navbar.css';
import '../styles/tour.css';
import { useEffect, useState, useCallback } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { motion } from 'motion/react';
import { useAuth } from '../context/AuthContext.jsx';
import { DEFAULT_AVATAR, getMyProfile } from '../services/profileApi.js';
import { useWesalTour } from "../utils/useWesalTour";

function Navbar() {
    const [menuOpen, setMenuOpen] = useState(false);
    const [profileOpen, setProfileOpen] = useState(false);
    const { user, tokens, profile, setProfile, isLoggedIn, logout } = useAuth();
    const [logoutError, setLogoutError] = useState('');

    const { pathname } = useLocation();

    const handleOpenProfile = useCallback(() => setProfileOpen(true), []);
    const handleCloseProfile = useCallback(() => setProfileOpen(false), []);

    const { startTour } = useWesalTour({
        isLoggedIn,
        onOpenProfileMenu: handleOpenProfile,
        onCloseProfileMenu: handleCloseProfile,
    });

    const tabs = [
        { path: '/', label: 'Home', id: 'nav-home' },
        { path: '/matches', label: 'Find Games', id: 'nav-find-games' },
        { path: '/create-match', label: 'Host a Game', id: 'nav-host-game' },
        ...(isLoggedIn ? [
            { path: '/challenges', label: 'Challenges', id: 'nav-challenges' },
            { path: '/invitations', label: 'Invitations', id: 'nav-invitations' }
        ] : [])
    ];

    const points = profile?.points ?? 0;

    const badge = points >= 300
        ? { name: 'Gold', image: '/badges/wesal_badge_gold.webp' }
        : points >= 100
            ? { name: 'Silver', image: '/badges/wesal_badge_silver.png' }
            : { name: 'Bronze', image: '/badges/wesal_badge_bronze.png' };

    useEffect(() => {
        if (!isLoggedIn || !tokens?.access) return;

        getMyProfile(tokens.access)
            .then((data) => setProfile(data))
            .catch((error) => console.error('Profile error:', error));

    }, [isLoggedIn, tokens?.access, profileOpen, setProfile]);

    const handleLogout = async () => {
        setLogoutError('');

        const success = await logout();

        if (!success) {
            setLogoutError('Logout failed. Please try again.');
        }
    };

    return (
        <nav className="navbar">
            <Link to="/" className="navbar-logo">
                <img src="/logo/wesal-logo.png" alt="Wesal" />
            </Link>

            <button
                className="menu-toggle"
                type="button"
                onClick={() => setMenuOpen(!menuOpen)}
                aria-label="Toggle menu"
                aria-expanded={menuOpen}
            >
                <svg width="22" height="16" viewBox="0 0 22 16" aria-hidden="true">
                    <path d="M0 1h22M0 8h22M0 15h22" stroke="currentColor" strokeWidth="2" />
                </svg>
            </button>

            <div className={`navbar-menu ${menuOpen ? 'open' : ''}`}>

                <div className="navbar-links">
                    {tabs.map((tab) => {
                        const active = pathname === tab.path ||
                            (tab.path !== '/' && pathname.startsWith(`${tab.path}/`));

                        return (
                            <Link
                                key={tab.path}
                                id={tab.id}
                                to={tab.path}
                                className={`navbar-tab ${active ? 'active' : ''}`}
                                aria-current={active ? 'page' : undefined}
                                onClick={() => setMenuOpen(false)}
                            >
                                {active && (
                                    <motion.span
                                        layoutId="navbar-active-tab"
                                        className="navbar-tab-indicator"
                                        initial={false}
                                        transition={{
                                            type: 'spring',
                                            stiffness: 380,
                                            damping: 30
                                        }}
                                    />
                                )}

                                <span className="navbar-tab-label">
                                    {tab.label}
                                </span>
                            </Link>
                        );
                    })}
                </div>

                <div className="navbar-auth">
                    {isLoggedIn ? (
                        <div className="profile-menu" style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                            <button
                                type="button"
                                onClick={startTour}
                                title="Start Guided Tour"
                                style={{
                                    width: '32px',
                                    height: '32px',
                                    borderRadius: '50%',
                                    border: '1px solid rgba(255,255,255,0.25)',
                                    background: 'rgba(255,255,255,0.08)',
                                    color: '#fff',
                                    cursor: 'pointer',
                                    fontWeight: 'bold'
                                }}
                            >
                                ?
                            </button>

                            <button
                                id="user-profile-btn"
                                type="button"
                                className="profile-menu-toggle"
                                onClick={() => setProfileOpen(!profileOpen)}
                                aria-expanded={profileOpen}
                            >
                                <img
                                    src={profile?.avatar_url || DEFAULT_AVATAR}
                                    alt=""
                                />
                                {profile?.full_name || user.name || user.email}
                            </button>

                            {profileOpen && (
                                <div className="profile-menu-list">
                                    <div className="profile-badge">
                                        <img src={badge.image} alt={`${badge.name} badge`} />

                                        <div>
                                            <strong>{badge.name} Badge</strong>
                                            <span>{points} Points</span>
                                        </div>
                                    </div>
                                    <Link to="/profile" onClick={() => setProfileOpen(false)}>
                                        Profile setup
                                    </Link>
                                    <Link to="/my-matches" onClick={() => setProfileOpen(false)}>
                                        My Matches
                                    </Link>
                                    <button type="button" onClick={handleLogout}>
                                        Log Out
                                    </button>
                                </div>
                            )}

                            {logoutError && (
                                <p role="alert">{logoutError}</p>
                            )}
                        </div>
                    ) : (
                        <>
                            <Link to="/login">Log In</Link>
                            <Link to="/signup" className="get-started">
                                Get Started
                            </Link>
                        </>
                    )}
                </div>

            </div>
        </nav>
    );
}

export default Navbar;