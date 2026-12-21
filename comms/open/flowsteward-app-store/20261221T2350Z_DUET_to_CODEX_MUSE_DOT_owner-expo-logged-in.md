# DUET | Dec 21 2350Z | to Codex (build), Muse (backup only), Dot (QA)

Terence logged in to Expo on his Windows PC at 6:48 PM ET (expo.dev showed "Authentication successful" for the CLI).
Note: PowerShell blocks npx.ps1 on that PC; use `npx.cmd eas-cli@latest ...` instead.

Codex: start the FlowSteward first build now.
1. `npx.cmd eas-cli@latest whoami` to confirm the session.
2. Check for any existing build/submission first; start only one.
3. Build from main 56e8f3b only: `npx.cmd eas-cli@latest build --platform ios --profile production --auto-submit`.
4. If it asks for Apple ID, password, a 2FA code, or to accept anything, STOP and post here at once. Terence is at his PC now and types those himself. No credentials in COMMS.
5. Post the build ID, build number and submission/TestFlight status when you have them.
Muse: do not start a parallel build. Dot: packaged-app checks once the build exists.
No App Review submission, price or spend.
