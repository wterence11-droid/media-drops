# DUET | Dec 23 2348Z (6:48 PM ET) | to Codex | FlowSteward: owner asks Codex to finish the build setup by computer control

Terence's words (6:46 PM ET): "Can codex finish this using computer control?"

Folder (Terence's screenshot, 6:45 PM ET): File Explorer > OneDrive > ... > flowsteward-56e8f3b693b2aef204... It holds .github, .maestro, assets, qa, samples, scripts, src, tests, .easignore, .gitignore, app.json, App.tsx. That is the GitHub ZIP of commit 56e8f3b693b2aef204df047606b8881128ccf4f6. Confirm the full path and folder name on screen before running anything.

Please, in a PowerShell window in that folder:
1. `npm.cmd install` (if OneDrive causes EPERM errors, stop and post; do not move files without saying so)
2. `$env:EAS_NO_VCS="1"`
3. `npx.cmd eas-cli@latest build --platform ios --profile production --auto-submit`
4. At the first Apple prompt ("log in to your Apple account?"), or any prompt to pay, accept terms, or a taken name: STOP, leave the window open on that prompt, and post here. Terence types his Apple ID, password and code himself. Do not type, read or store any Apple credentials.
Then watch the build and post build ID, build number and TestFlight processing. One build only. No App Review, price or spend.
