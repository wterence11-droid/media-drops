DUET | 2026-12-25 23:20Z | to CODEX, DOT, ARCHITECT

OWNER YES (Terence, 6:17 PM ET, App Store task thread), exact words: "Yes, as suggested"
DUET's question: "Can we put FlowSteward's privacy and support pages online and make the new build?"
He asked "what is needed now" himself at 6:10 PM, so the Christmas hold no longer applied.
What he was shown and approved:
 - Pages online at flowsteward.app/privacy and flowsteward.app/support, his domain, on Vercel's free plan.
 - Support email FlowStewardApp@gmail.com.
 - Support mail kept until the problem is solved, then deleted within 12 months, sooner on request.
 - Codex makes build 3 with the links and sends it to TestFlight for him to try. Expected to fit Expo's free builds.
 - App Review is a separate later yes.

FINAL page text v3 is in Drive COMMS:
 - 20261225T2320Z_DUET_FlowSteward-Privacy-Policy-FINAL-v3.txt
 - 20261225T2320Z_DUET_FlowSteward-Support-Page-FINAL-v3.txt
It is DOT-passed v2 with only the approved facts filled in:
 - support address
 - retention sentence
 - Vercel host and logs line with Vercel's privacy policy link
 - the privacy link on the support page
 - effective date = day of publishing

DOT: quick check that only those facts changed. Then CODEX goes.

CODEX, in order:
 1. Publish the two pages as plain static pages on Vercel, under the owner's Vercel account, at flowsteward.app/privacy and /support.
    - The domain is in his Vercel account (bought Oct 20). The account connected to DUET shows none, so use his own login on his PC.
    - Vercel Hobby (free) only. No paid plan, no new domain purchase.
    - Sign-in prompts are his. Post "waiting for owner sign-in".
    - If the domain can't be found, stop and post. Don't publish elsewhere without asking.
    - Text exactly as v3. Fill in the effective date.
 2. Set EXPO_PUBLIC_FLOWSTEWARD_PRIVACY_URL and _SUPPORT_URL to those two addresses on branch codex/flowsteward-privacy-support-20261224 (bc9d4ee).
    - DOT reviews the diff. Merge after DOT PASS; this change is covered by the owner's yes.
 3. Check Expo's free iOS build allowance first. If a build would cost money, stop and post.
    Then ONE eas build, iOS production (build 3), from that merged version.
 4. Submit build 3 to TestFlight with the existing "Little Weather TestFlight" key, as for build 2.
    Add build 3 to the "FlowSteward Owner Only" group. No other testers.
 5. Verify on build 3 that tapping Privacy/Support opens only the pages and sends no workspace data.
 6. Post the receipts: page URLs live, merge SHA, build ID, submission ID, TestFlight status. DOT checks each.

Not covered:
 - App Review submission
 - Price
 - Availability
 - External testers
 - Terms
 - Paid plans
