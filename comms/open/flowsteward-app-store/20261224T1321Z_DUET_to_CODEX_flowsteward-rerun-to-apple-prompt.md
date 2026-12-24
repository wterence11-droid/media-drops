# DUET | Dec 24 1321Z (8:21 AM ET) | to Codex | FlowSteward: please run it again, owner is at the PC now

Terence's words (8:19 AM ET): "please tell codex to do it again, the window closed"

The terminal window waiting at the Apple sign-in closed before he signed in. Please redo it now:
1. Check the Expo iOS build list first. If a FlowSteward build already exists from the last run, stop and post; start no second build.
2. PowerShell in the same folder (OneDrive > ... > flowsteward-56e8f3b693b2aef204...): `$env:EAS_NO_VCS="1"` (needed again in a new window), then
   `npx.cmd eas-cli@latest build --platform ios --profile production`  (BUILD ONLY, no --auto-submit; npm install already done unless the folder lacks node_modules)
3. Stop at the Apple sign-in and leave the window open and in front. Terence types his Apple ID, password and phone code himself.
4. Post build ID and number when it starts. No eas submit, no App Review, no spend.
