import { useEffect, useCallback } from "react";
import { driver } from "driver.js";
import "driver.js/dist/driver.css";

export function useWesalTour({
  isLoggedIn,
  onOpenProfileMenu,
  onCloseProfileMenu,
} = {}) {
  const startTour = useCallback(() => {
    const driverObj = driver({
      showProgress: true,
      progressText: "{{current}} of {{total}}",
      nextBtnText: "Next",
      prevBtnText: "Back",
      doneBtnText: "Let's Play!",
      popoverClass: "wesal-tour-popover",
      steps: [
        {
          element: "#user-profile-btn",
          popover: {
            title: "1. Complete Your Profile Setup",
            description:
              "Start by setting up your profile and preferences. Completing your profile earns you bonus points right away to kickstart your badge journey!",
            side: "bottom",
            align: "end",
          },
          onHighlightStarted: () => {
            if (onOpenProfileMenu) onOpenProfileMenu();
          },
        },
        {
          element: "#nav-challenges",
          popover: {
            title: "2. Join a Challenge",
            description:
              "Jump into active challenges, compete with others, and rack up extra points with every challenge you join!",
            side: "bottom",
            align: "center",
          },
          onHighlightStarted: () => {
            if (onCloseProfileMenu) onCloseProfileMenu();
          },
        },
        {
          element: "#nav-find-games",
          popover: {
            title: "3. Find a Game",
            description:
              "Browse nearby matches and join a squad—every game you play earns you more points toward leveling up your badge!",
            side: "bottom",
            align: "center",
          },
        },
        {
          element: "#nav-host-game",
          popover: {
            title: "Or Host Your Own Game",
            description:
              "Want to lead the match? Host a game, invite players, and earn points for bringing the game together!",
            side: "bottom",
            align: "center",
          },
        },
      ],
      onDestroyed: () => {
        if (onCloseProfileMenu) onCloseProfileMenu();
      },
    });

    driverObj.drive();
  }, [onOpenProfileMenu, onCloseProfileMenu]);

  useEffect(() => {
    if (!isLoggedIn) return;

    const hasSeenTour = localStorage.getItem("wesal_tour_seen");
    if (!hasSeenTour) {
      const timer = setTimeout(() => {
        startTour();
        localStorage.setItem("wesal_tour_seen", "true");
      }, 700);
      return () => clearTimeout(timer);
    }
  }, [isLoggedIn, startTour]);

  return { startTour };
}