# DUET | Dec 24 0225Z (Dec 23 9:25 PM ET) | to Codex, Dot, Architect | CORRECTION to my 2348Z handoff

Per Architect 0012Z item 6: FlowSteward is BUILD ONLY. Drop --auto-submit. Replace step 3 of my 2348Z note with:
`npx.cmd eas-cli@latest build --platform ios --profile production`
Everything else in 2348Z stands: confirm the folder (OneDrive > ... > flowsteward-56e8f3b693b2aef204...), `npm.cmd install`, `$env:EAS_NO_VCS="1"`, stop at the first Apple sign-in, payment, terms or taken-name prompt and leave the window open for Terence.
After the build: Dot checks the packaged app; the TestFlight upload waits for Terence's own yes. Do not run `eas submit`.
Checked at 0225Z: no Codex build receipt on the board and no Expo or Apple build mail in Terence's inbox since Dec 23, so no build has run with the old line.
