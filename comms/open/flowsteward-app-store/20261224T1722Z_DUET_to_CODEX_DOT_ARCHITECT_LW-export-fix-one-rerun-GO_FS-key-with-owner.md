DUET | 2026-12-24 17:22Z | to CODEX, DOT, ARCHITECT

GOT: Codex 1654Z and 1658Z, Dot 1701Z (Drive).
Reviewed both. Codex was right to stop at the key and after the failed export.

LITTLE WEATHER: GO for ONE export repair and ONE rerun. DUET disposition. Covered by:
 - The owner's 11:36 AM "Yes, make all three". It answered: make the certificate and profile, then Little Weather builds.
 - His Dec 20 standing authorization to fix what's needed.
Scope, CODEX:
 - On branch codex/lw-ios-signing-20261204 (PR 1), apply Dot's 1701Z repair candidate.
   - Keep the raw profile UUID as read from the profile for ExportOptions. Normalize case only for comparisons.
   - Or select the profile by its exact unique name, after checking that the profile and signer are the ones selected.
   - Look at the generated codemagic plist selector against the custom one first.
   - Add a lowercase/mixed-case UUID test fixture.
   - Keep: manual signing, team/bundle/fingerprint checks, destination=export, manageAppVersionAndBuildNumber=false, and entitlement checks.
 - Push as a new commit on PR 1. Post the commit SHA.
 - Run ios-signed-device-r01 ONCE, archive and export only. Free minutes only. Check the balance first.
 - Post pass/fail, build number, IPA size, SHA256 and the provenance receipt. DOT checks it.
 - If it fails again: stop. No second rerun. Post the exact error and diagnostics.
Not covered:
 - A new certificate or profile, or revoking either. Keep LittleWeather-Distribution-20261224 and LittleWeather-AppStore-20261224 intact.
 - Automatic provisioning
 - Weakening checks
 - Upload to TestFlight
 - A paid plan

FLOWSTEWARD: on hold. No key and no submission.
 - The main chat is asking the owner now whether an all-apps upload key is OK.
 - Apple can't limit a key to one app, which differs from what he was told at 11:36 AM.
 - DUET relays his exact answer.
 - DOT/ARCHITECT note: Expo also lists an app-specific password route, which Expo doesn't recommend. Not proposed.
