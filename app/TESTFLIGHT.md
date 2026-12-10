# Putting the iPhone app on TestFlight without a Mac

An iPhone app can only be built on a Mac with Xcode and signed with your Apple Developer account. **Codemagic**
(codemagic.io) rents Macs for exactly this: it takes the project from GitHub, builds the app, and uploads it to App
Store Connect, where it appears in TestFlight. The recipe it follows is `codemagic.yaml` in this folder.

Everything below can be done from an iPhone in Safari. Website menus change now and then: if a button has a slightly
different name, pick the one that means the same.

**Costs:**
- **Apple Developer Program:** USD 99 a year. Every app on TestFlight or the App Store needs it.
- **Codemagic:** a personal account has 500 free build minutes a month. One build takes about 10–15 minutes.

---

## Part A: Apple (once)

**1. Join the Apple Developer Program.**
- Install the **Apple Developer** app from the App Store, sign in with your Apple ID and tap **Enroll Now**.
- Enroll as an individual. Approval can take up to two days.
- Skip this step if you're already a member.

**2. Register the app's ID.**
1. In Safari, go to **developer.apple.com/account** → **Certificates, IDs & Profiles** → **Identifiers** → **+**.
2. Choose **App IDs** → **App**.
3. Fill in:
   - **Description:** `Zekreet Board`
   - **Bundle ID:** choose **Explicit** and type `qa.zekreet.board`
4. Don't tick any capabilities. The app doesn't need any for Bluetooth or local reminders.
5. Tap **Continue** → **Register**.

**3. Create the app in App Store Connect.**
1. Go to **appstoreconnect.apple.com** → **Apps** → **+** → **New App**.
2. Fill in:
   - **Platform:** iOS
   - **Name:** `Zekreet Board` (it must be unique on the App Store; if it's taken, try `Zekreet Board Qatar`)
   - **Primary language:** English, or Arabic
   - **Bundle ID:** `qa.zekreet.board`
   - **SKU:** `zekreet-board`
   - **User access:** Full Access
3. Tap **Create**.

**4. Make an API key, so Codemagic can work for you.**
1. In App Store Connect, open **Users and Access** → **Integrations** → **App Store Connect API**.
   The first time, tap **Request Access** and accept.
2. Under **Team Keys**, tap **+**.
3. Name it `Codemagic` and choose the **Admin** role. Admin is needed to create the signing certificate.
4. Tap **Generate**.
5. **Download** the key file (`AuthKey_XXXXXXXXXX.p8`). Apple lets you download it **only once**. On an iPhone it
   goes to Files → Downloads.
6. Note two values from that page:
   - the **Key ID**, next to the key;
   - the **Issuer ID**, above the list of keys.

## Part B: GitHub (once)

**5. Put the project on GitHub.**
- Create a **private** repository, for example `zekreet-board-app`, with nothing in it. In Safari:
  **github.com** → **+** → **New repository**, choose **Private**, don't add a README, then tap **Create repository**.
- Then either:
  - ask Claude in the Claude Code session to push the project there, or
  - from your PC, run `git remote add origin https://github.com/<you>/zekreet-board-app.git` and then
    `git push -u origin master`.

## Part C: Codemagic (once)

**6. Sign up.**
- Go to **codemagic.io** → **Sign up** → **Sign up with GitHub**.
- Allow Codemagic to see the `zekreet-board-app` repository.

**7. Add the app.**
- Tap **Add application** → **GitHub** → `zekreet-board-app`.
- If it asks for the project type, choose **Ionic Capacitor App**. Codemagic finds `codemagic.yaml` by itself.

**8. Give it the API key.**
1. Open **Team settings** (or your personal account settings) → **Team integrations** → **Developer Portal** →
   **Connect** / **Manage keys** → **Add key**.
2. Fill in:
   - **App Store Connect API key name:** exactly `Zekreet ASC key` (`codemagic.yaml` looks for this name)
   - **Issuer ID** and **Key ID** from step 4
   - **API key:** upload the `.p8` file from Files → Downloads
3. Save.

**9. Make the signing certificate.**
1. Still in team settings, open **codemagic.yaml settings** → **Code signing identities** → **iOS certificates**.
2. Tap **Generate certificate**.
3. Choose the `Zekreet ASC key` key and the type **Apple Distribution**.
4. Codemagic creates the certificate with Apple and keeps it for your builds.

Apple allows only a few distribution certificates. If it says you have too many, revoke an old one at
developer.apple.com → Certificates.

**10. Make the provisioning profile.**
1. At **developer.apple.com/account** → **Profiles** → **+**:
   1. Choose **App Store Connect** (under Distribution) → **Continue**.
   2. App ID: `qa.zekreet.board` → **Continue**.
   3. Choose the certificate from step 9 → **Continue**.
   4. Name it `Zekreet Board App Store` → **Generate**.
2. Back in Codemagic → **Code signing identities** → **iOS provisioning profiles**:
   1. Tap **Fetch profiles**.
   2. Choose `Zekreet ASC key`.
   3. Tick `Zekreet Board App Store` and save it.

## Part D: Build (every time you want a new TestFlight version)

**11. Start the build.**
- In Codemagic, open the app → **Start new build**.
- Choose the workflow **iOS to TestFlight** and the branch **main** (or the branch Claude names), then **Start new build**.
- It takes about 10–15 minutes. Each build gets a new build number by itself (22.1, 22.2…), so you can run it as often
  as you like.

**12. Install it.**
1. When the build is green, Apple processes the upload for another 10–30 minutes. App Store Connect emails you when
   it's ready.
2. Then go to **appstoreconnect.apple.com** → your app → **TestFlight**.
3. Under **Internal Testing**, tap **+**, make a group (for example `Me`) and add yourself.
4. Install Apple's **TestFlight** app on your iPhone, open the invitation email, and install Zekreet.

You don't need to answer export compliance: the app says it uses no special encryption (`ITSAppUsesNonExemptEncryption`).

**To let friends test it:**
- Add up to 100 people as internal testers. They need to be in your App Store Connect team.
- Or create an **External Testing** group, with up to 10,000 people by email or a public link. The first external
  build goes through a short Apple review, and Apple asks for a description and a feedback email.

## If a build fails
- Codemagic shows which step failed.
- Tap the step, copy the last 30 or so lines of its log, and send them to Claude.
- The usual causes are a mistyped key name (it must be exactly `Zekreet ASC key`), the profile not fetched in
  step 10, or the app not yet created in step 3.

## What's in this build
- It's the same app as the Android one: version 2.6, Set 04 with 1000 problems, the hold pictures and the board lights or laser.
- Sync between phones is off until you add `cloud-config.json` (SYNC.md). If you do, add the file to the repository
  before building.
- Controller updates work once the controller has firmware 1.1 (firmware/README.md).
