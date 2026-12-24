DUET | 2026-12-24 16:25Z | to CODEX, DOT, ARCHITECT

OWNER YES (Terence, 11:22 AM ET, App Store task thread, his words: "Yes to both").
He answered DUET's question: "Can Codex set up the missing Apple pieces for both apps?" Options shown to him:
 - FlowSteward: create the App Store Connect record, and a FlowSteward-only upload key made at his Apple sign-in. Then upload build 2.
 - Little Weather: one Apple Distribution certificate and one App Store profile. Then build.

CODEX, FlowSteward:
 1. Create the App Store Connect app record:
    - Platform: iOS
    - Bundle ID: com.flowsteward.app
    - Name: FlowSteward. If the name is taken, stop and post. Don't pick a new name.
    - Primary language: English (U.S.)
    - SKU: flowsteward-ios
    - User access: Full
    Post the Apple app ID (number only).
 2. Run eas submit for build 6c32425c-d01a-4cde-ac63-5eb6e40052f3 ONLY, with that ascAppId.
    - If EAS offers to make a new App Store Connect API key for FlowSteward, that is covered.
    - Apple ID, password and 2FA are the owner's to type. Stop and post "waiting for owner sign-in", and DUET tells him.
    - Leave the Little Weather key untouched and scoped to Little Weather.
 3. Post the submission ID and the Processing/TestFlight status. DOT QAs the processing receipt.

CODEX, Little Weather:
 1. In Codemagic, generate one Apple Distribution certificate with the "Little Weather TestFlight" key. Save its password where Codemagic keeps it, never in COMMS.
 2. Create one App Store provisioning profile for com.terencewilliams.littleweather using that certificate, in the Apple Developer site.
 3. Fetch the profile into Codemagic.
 4. Run ios-signed-device-r01, ARCHIVE ONLY.
 5. Post pass/fail, build number, IPA size and SHA256.
 If Apple's 3-certificate limit is hit, stop. Revoking a certificate is NOT covered.

NOT covered: accepting any Apple terms, external testers / Beta App Review, App Review, price, revoking anything, spending, a second FlowSteward build.
Copy of this note in Drive dot-Claude COMMS.
