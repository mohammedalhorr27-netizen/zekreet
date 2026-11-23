# Putting Zekreet Board on Google Play and the App Store

Version 2.0 is ready to upload. This guide says what's done, what only you can do, and every step after that.
Fees, rules and screens in the store consoles change from time to time: check the current ones as you go.

## What's ready

| What | Where |
| --- | --- |
| Google Play upload file (signed with your upload key) | `Downloads\Zekreet-2.0.aab` (built from `android/`, `bundleRelease`) |
| Test APK for your own phone | `Downloads\Zekreet-2.0.apk` |
| Your upload key and its passwords | `Documents\Zekreet signing\` (`zekreet-upload.jks` + `keystore.properties`) |
| iPhone project, set up for a Mac | `ios/` (bundle ID `qa.zekreet.board`, version 2.0 (20), iPhone only, icon, splash, permission texts, privacy manifest) |
| Store texts, English and Arabic, with character counts | `store/listing-en.md`, `store/listing-ar.md` |
| Privacy policy (English and Arabic, one page) | `store/privacy-policy.html` |
| Answers for Play's Data safety and App content forms | `store/play-data-safety.md` |
| Answers for Apple's App Privacy, export, age rating, review notes | `store/app-store-privacy.md` |
| Screenshots, English and Arabic | `store/screenshots/play/<en,ar>/` (1080 × 1920), `store/screenshots/ios/<en,ar>/` (1320 × 2868) |
| Play feature graphic and 512 px icon | `store/graphics/` |

**Back up `Documents\Zekreet signing` now** (a USB stick and a cloud drive). Every Play update must be signed with
that key. If it's ever lost, Google can reset it for you (Play App Signing), but it takes a few days.

## Only you can do these

1. **Decide the app ID.** It's `qa.zekreet.board` now. After the first upload it can never change. If you'd rather use
   your own name or domain (for example `com.yourname.zekreet`), tell Claude Code before uploading and it will change it
   in both projects.
2. **Fill in the placeholders** in the `store/` files: your name (as the developer), a contact email, a support web
   page, and the privacy policy's web address.
3. **Put the privacy policy online.** Both stores need a public web address for it. Free options: Google Sites (paste
   the text), GitHub Pages, or any website you have. Claude can also publish it as a page for you; ask first.
4. **Create the store accounts** (they need your identity and a payment card, so Claude can't do this part):
   - Google Play Console: a one-time registration fee, identity check (takes a few days).
   - Apple Developer Program: a yearly fee. You also need a **Mac with Xcode** to build the iPhone version (or a paid
     cloud Mac service).

## Google Play, step by step

1. Sign in to Play Console and **Create app**: name "Zekreet Board", default language (English or Arabic), App, Free.
2. **Set up your app** (left menu, Policy > App content): fill each form from `store/play-data-safety.md`: privacy
   policy, app access, ads (none), content rating, target audience, data safety (no data collected or shared; a build with sync between phones has its own answers, see SYNC.md, "Store builds"),
   government apps (no), financial features (none), health (fitness, not medical).
3. **Store listing** (Grow > Store presence > Main store listing): paste from `store/listing-en.md`. Add the Arabic
   listing with **Manage translations** and paste from `store/listing-ar.md`. Upload the icon
   (`store/graphics/play-icon-512.png`), the feature graphic (`feature-en.png`, `feature-ar.png` for Arabic) and 2–8
   phone screenshots from `store/screenshots/play/en` (and `ar`).
4. **Test first** (Test and release > Testing > Internal testing): create a release, keep **Play App Signing** on (the
   default), upload `Zekreet-2.0.aab`, paste the release notes from the listing file, add yourself and family as
   testers by email and open the opt-in link on your phone. Internal tests install from the Play Store app like a normal
   app, and later updates arrive by themselves. No more APK files.
5. **Closed test, then production.** New personal developer accounts must run a closed test with a minimum number of
   testers (12 at the time of writing) for 14 days before Play opens production. Ask friends with Android phones to
   join. After that, **Apply for production** and send the release for review.
6. **Every update:** raise `versionCode` in `android/app/build.gradle` (it must grow with each upload) and
   `versionName`, then build a new AAB (see "Building" below) and upload it to the same track.

## App Store, step by step (on a Mac)

1. Join the Apple Developer Program with your Apple ID (as an individual).
2. On the Mac: install Xcode from the App Store and Node.js (LTS). Copy this project folder over, then in Terminal:
   `npm install`, `npm run sync`, `npx cap open ios`.
3. In Xcode: click **App** in the left list, then **Signing & Capabilities**, and pick your **Team**. Plug in your
   iPhone, pick it at the top and press **Run** to try it.
4. In App Store Connect: **My Apps > + > New App**: iOS, name "Zekreet Board", primary language, bundle ID
   `qa.zekreet.board`, SKU `zekreet-board`.
5. Fill in **App Privacy** ("Data Not Collected", or the "with sync" answers for a build with sync between phones), **Age Rating** and **Pricing** (free) from
   `store/app-store-privacy.md`, and the listing from `store/listing-en.md` (add Arabic as a localization from
   `listing-ar.md`). Screenshots: `store/screenshots/ios/en` (6.9-inch size). The app is iPhone only, so no iPad
   screenshots are needed.
6. In Xcode: **Product > Archive**, then **Distribute App > App Store Connect > Upload**. The build appears in
   App Store Connect after a few minutes. Try it through **TestFlight** first.
7. **Add for Review**, paste the review notes from `store/app-store-privacy.md`, and submit.

**A heads-up about Apple's review.** Apple sometimes turns down apps that seem useful to only a few people. The review
notes explain that the training, drills, timers and logbook work without the board. If Apple still says no, there are
two good ways to share it anyway: **TestFlight** (family and friends install it with a link; each build lasts 90 days)
or Apple's **unlisted app** distribution (a normal App Store app that only people with the link can find; you request
it with a form).

## Building (Windows, PowerShell)

Check, build and sync first:

```powershell
npm run check
npm run sync
```

Then the Play file (the first line points Gradle at Android Studio's Java; if the build says "Unsupported class file
major version", install a Java 21 JDK and point `JAVA_HOME` at it instead):

```powershell
$env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"; cd android; .\gradlew.bat bundleRelease; cd ..
```

The file is `android\app\build\outputs\bundle\release\app-release.aab`. A test APK: `.\gradlew.bat assembleDebug`
(`android\app\build\outputs\apk\debug\app-debug.apk`). New screenshots after a change: `npm run shots`.

On the PC, copy the `Zekreet signing` folder to `Documents\Zekreet signing` too, or set the `ZEKREET_SIGNING`
environment variable to wherever it is. Without it, release builds come out unsigned and Play refuses them.
