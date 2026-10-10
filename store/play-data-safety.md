# Google Play Console: Data safety and App content answers (Zekreet Board 2.0, sync answers from 2.2)

## Fill these in first
- `[PRIVACY POLICY URL]`: the web address where you put `privacy-policy.html`.
- `[CONTACT EMAIL]`: your email address (the content rating form sends the certificate there).

## Where to find these forms
In Play Console, open the app. In the left menu, go to **Policy and programs**, then **App content**.
Each card below is one section on that page. Play sometimes renames a button or moves a question;
if the wording on screen differs a little, pick the answer with the same meaning.

Why the answers are almost all "No": the app has no accounts, no server, no ads, no analytics and
no tracking. Everything is stored on the phone, and nothing leaves it unless the user shares it
through the phone's share sheet. In Google's terms, data that never leaves the phone is not
"collected", and a file the user chooses to send through the share sheet is not "shared" by the app.

**Two kinds of build (app 2.2).** Sync between phones (board groups, see SYNC.md) is only in a build made with
`cloud-config.json` in the project folder. Everything below is for a build **without** sync, which is the simplest
choice for the stores (SYNC.md, "Store builds"). If your store build **has** sync, data does leave the phone when a
user starts or joins a board group: then use **section 6B** instead of section 6, and the "with sync" notes in
sections 4 and the permissions table.

---

## 1. Privacy policy
- Privacy policy URL: `[PRIVACY POLICY URL]`
- Why it is needed: Play requires one for every app, and especially for apps that use the camera
  or Bluetooth.

## 2. App access
- Answer: **All functionality in my app is available without any special access.**
- Reason: no login, no account, no membership, no code needed.
- Note: the board lights need the LED controller hardware, but that is not "access" in Google's
  sense (it is about logins and passwords). Everything else works without it.

## 3. Ads
- "Does your app contain ads?" **No, my app does not contain ads.**
- Reason: there are no ads and no ad code in the app.

## 4. Content rating (IARC questionnaire)
- Email address: `[CONTACT EMAIL]`
- Category: **All other app types** (it is not a game, not social media, not a store, not news).
- Answer **No** to every content question:
  - Violence, blood or gore: No.
  - Fear or horror: No.
  - Sexual content or nudity: No.
  - Bad language: No.
  - Drugs, alcohol or tobacco: No.
  - Crude humour: No.
  - Gambling (real or simulated): No.
- Interactive and other questions:
  - Can users interact or exchange content with other users in the app (chat, voice, images)?
    **No.** There is no chat and no server. A problem can be sent as a code, QR code or file, but
    that goes through the phone's own share sheet, like sending any file.
    *With sync:* answer **Yes**. People whose phones are in the same board group see each other's
    problems, climber names, logbook notes and beta. There is still no chat and nothing public: only
    phones that were given the group's code can join.
  - Does the app share the user's current location with other users? **No.**
  - Can users buy digital goods? **No.**
  - Does the app give unrestricted internet access (a web browser or search engine)? **No.**
  - Is it a news or educational app? **No.**
- Expected result: rated for everyone (for example IARC 3+, PEGI 3, ESRB Everyone). Play shows
  the result before you save.

## 5. Target audience and content
- Suggested target age groups: **13-15, 16-17 and 18 and over** (13+).
- Why 13+ is suggested: if you tick any age group under 13, the app falls under Google Play's
  Families policy, which adds extra rules, questions and review. The app could meet them, because
  it collects nothing, but it is more work.
- Your choice: if you want family members under 13 to find it in the store, tick the younger age
  groups too ("all ages") and answer the extra Families questions Play then shows.
  This is your decision; both are honest.
- "Could your store listing unintentionally appeal to children?" **No.** (The listing is about
  climbing training for a specific board.)

## 6. Data safety (build without sync)
Go through the form like this.

**Step: Overview.** Read it and press Next.

**Step: Data collection and security.**

| Question on the form | Answer | Reason |
|---|---|---|
| Does your app collect or share any of the required user data types? | **No** | The app sends nothing off the phone. All data stays in the app's storage on the device. |

After you answer No, Play skips the questions about data types and data use. If Play still shows
any of these, answer as follows:

| Question (only if shown) | Answer | Reason |
|---|---|---|
| Is all of the user data collected by your app encrypted in transit? | Not applicable; leave it if Play allows | Nothing is sent, so nothing is in transit. |
| Which methods of account creation does your app support? | **My app does not allow users to create an account** | There are no accounts and no sign-in. |
| Do you provide a way for users to request that their data is deleted? | **No** (nothing to request) | We never receive any data. Users delete it on their own phone (see "Data deletion" below). |

**Step: Data types** and **Step: Data usage and handling.** Skipped, because the answer above is No.

**Step: Preview.** It should show:
- "No data shared with third parties"
- "No data collected"

Press **Save**. The change goes live with your next release or when you send changes for review.

### Why each kind of data is "not collected"
These are the data types Play lists, with the reason none of them applies:
- Location: the app never reads location. On Android 11 and older Android requires the location
  permission to scan for Bluetooth devices; the app only uses it for that scan and never reads or
  stores a location.
- Personal info (name, email, ID): no accounts. Climbers' names and heights stay on the phone.
- Financial info: none.
- Health and fitness: the logbook and training plans stay on the phone and are never sent.
- Messages, photos and videos, audio: none. The camera reads a QR code on the phone and never
  saves or sends the image.
- Files and docs: backup files are written on the phone; they leave only if the user shares them.
- Calendar, contacts: not used.
- App activity, web browsing: no analytics, no tracking.
- App info and performance (crash logs, diagnostics): no crash reporting or analytics code.
- Device or other IDs: not read. The app does not use the advertising ID.

Android's own system backup (the user's Google account) may include the app's data, as with any
app. That is a phone setting controlled by the user and Google; the developer never receives
that data.

### Data deletion
- Play asks for a "delete account" link only from apps that let users create an account. This app
  has no accounts, so no link is needed.
- How users delete their data (already in the privacy policy, section 11): uninstalling removes
  the app's data; backup files in `Documents/Zekreet` can be deleted with the phone's Files app;
  copies they shared are under their own control.

### Security practices
- "Data is encrypted in transit": not applicable, because nothing is sent.
- "You can request that data be deleted": not applicable, because nothing is collected.
- "Independent security review": optional. Leave it off.

## 6B. Data safety (build with sync between phones)
Use this instead of section 6 when the store build was made with `cloud-config.json`. Sync is optional: nothing is
sent until a user starts or joins a board group in Settings. Then the group's data goes to Google Firebase (Cloud
Firestore) in your Firebase project, over HTTPS.

**Step: Data collection and security.**

| Question on the form | Answer | Reason |
|---|---|---|
| Does your app collect or share any of the required user data types? | **Yes** | A board group's data is stored in your Firebase project. |
| Is all of the user data collected by your app encrypted in transit? | **Yes** | Firebase only talks HTTPS. |
| Which methods of account creation does your app support? | **My app does not allow users to create an account** | Phones sign in anonymously. There is no username, password or email. |
| Do you provide a way for users to request that their data is deleted? | **Yes** | Users email you their group code (privacy policy, section 4) and you delete the group in the Firebase console (SYNC.md, "Deleting a group's data"). |

**Step: Data types.** Tick exactly these:

| Category | Data type | What it is in the app |
|---|---|---|
| Personal info | **Name** | Climbers' names in a board group. |
| Health and fitness | **Fitness info** | Logbooks, training sessions and plans, finger-strength results, climbers' heights and levels. |
| App activity | **Other user-generated content** | Problems, lists, logbook notes, beta notes, video links, hold-care reports. |
| Device or other IDs | **Device or other IDs** | The random ID Firebase gives each phone when it signs in anonymously. |

Leave everything else unticked (no location, no email, no contacts, no photos, no messages, no files, no app
interactions, no crash logs, no diagnostics, no advertising ID).

**Step: Data usage and handling.** For each of the four data types, answer the same:

| Question | Answer |
|---|---|
| Is this data collected, shared, or both? | **Collected** only. Firebase is a service provider working for you, and showing the group's data to the other phones a user put in the group is something the user starts, which Play doesn't count as sharing. |
| Is this data processed ephemerally? | **No** (it is stored until the group is deleted). |
| Is this data required for your app, or can users choose whether it's collected? | **Users can choose whether this data is collected** (only when they use a board group). |
| Why is this user data collected? | **App functionality** only. |

**Step: Preview.** It should show "No data shared with third parties", the four data types under "Data collected",
"Data is encrypted in transit" and "You can request that data be deleted".

Firebase's own guide for this form ("Data disclosure for Google Play's data safety section" in the Firebase
documentation) lists what Firebase Authentication and Cloud Firestore handle. Check it once, because Google updates
it; the table above covers what this app sends.

## 7. Government apps
- "Is your app developed by or on behalf of a government?" **No.**

## 8. Financial features
- Answer: **My app doesn't provide any financial features.**

## 9. Health apps (if Play asks)
- The app is a fitness and training logbook, not a medical app.
- If the form lists health features, tick only the fitness one (for example "Activity and
  fitness" or "Fitness and exercise tracking").
- Do **not** tick anything medical (medical device, diagnosis, treatment, medication, clinical
  use). The app gives no medical advice.
- "Does your app use Health Connect?" **No.**

## 10. Advertising ID
- "Does your app use advertising ID?" **No.**
- Reason: no ads and no analytics; the app does not ask for the advertising ID permission.

## 11. News apps (if shown)
- "Is your app a news app?" **No.**

---

## Permissions: what Play may ask about

### Sensitive permissions that need a declaration form
None of these apply, so you should not see any declaration form:
- Background location: not requested.
- SMS or call log: not requested.
- All files access: not requested.
- Query all installed apps: not requested.
- Exact alarms: removed on purpose. Reminders don't need to be on the exact minute.
- Full-screen notifications: not requested.
- Foreground services: none.
- Photo and video access: not requested. The camera only scans QR codes and nothing is saved.
- Accessibility services: not used.

If Play ever asks about one of these anyway, reply that the app does not use it and attach
nothing.

### The permissions the app does use (for your reference)
| Permission | Why |
|---|---|
| INTERNET | Standard for the app's built-in web view. Without sync the app sends no data; with sync, a phone in a board group talks to Firebase. |
| BLUETOOTH_SCAN, BLUETOOTH_CONNECT ("Nearby devices") | To connect to the board's LED controller on Android 12 and newer. Scanning is marked "neverForLocation". |
| BLUETOOTH, BLUETOOTH_ADMIN | The older names of the same Bluetooth permissions, used only on Android 11 and older. |
| ACCESS_FINE_LOCATION, ACCESS_COARSE_LOCATION | Only on Android 11 and older, where Android requires them to scan for Bluetooth devices. Never used to read location. Not requested at all on Android 12 and newer. |
| CAMERA | To scan a problem's QR code while the scan screen is open. |
| POST_NOTIFICATIONS | Training-day reminders. |
| RECEIVE_BOOT_COMPLETED, WAKE_LOCK | So reminders still arrive after the phone restarts. |
| VIBRATE | Small vibrations (haptics). |

### About location on old Android (if a reviewer asks)
You can paste this:

> Zekreet Board requests ACCESS_FINE_LOCATION and ACCESS_COARSE_LOCATION only on Android 11 and
> older (maxSdkVersion 30), because Android requires location permission to scan for Bluetooth
> Low Energy devices on those versions. The app uses Bluetooth only to connect to the user's own
> board LED controller. It never reads, stores or sends location. On Android 12 and newer the app
> uses BLUETOOTH_SCAN with neverForLocation and does not request location at all.

---

## Good to know before the first upload
- The app ID is `qa.zekreet.board`. It can never change after the first upload to Play.
- New personal developer accounts usually have to run a closed test with a group of testers for
  some days before they can publish to everyone. Play Console shows the current rule on your
  dashboard.
