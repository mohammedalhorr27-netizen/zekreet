# App Store Connect: App Privacy, export compliance, age rating and review notes (Zekreet Board 2.0)

## Fill these in first
- `[PRIVACY POLICY URL]`: the web address where you put `privacy-policy.html`.
- `[YOUR NAME]`: your first and last name, for the App Review contact.
- `[YOUR PHONE NUMBER]`: a phone number Apple can call if the reviewer has a question (with +974).
- `[CONTACT EMAIL]`: your email address.

Apple sometimes renames a button or moves a question. If the wording on screen differs a little,
pick the answer with the same meaning.

---

## 1. App Privacy ("privacy nutrition label")
Where: App Store Connect, open the app, then **App Privacy** in the left menu.

1. **Privacy Policy URL:** `[PRIVACY POLICY URL]`
2. Press **Get Started**.
3. "Do you or your third-party partners collect data from this app?"
   Answer: **No, we do not collect data from this app.**
4. Press **Save**, then **Publish**.

The App Store page will then show **"Data Not Collected"**.

### Why "No" is correct
Apple counts data as "collected" only when it is sent off the phone in a way that you or a partner
can access. Zekreet Board has no accounts, no server, no analytics, no ads and no tracking, and
makes no network requests of its own. Each kind of data Apple asks about:

| Apple's data type | Collected? | Reason |
|---|---|---|
| Contact info (name, email, phone, address) | No | No accounts. Climbers' names are typed into the app and stay on the phone. |
| Health and fitness | No | The logbook, training plans, finger-strength results and climbers' heights stay on the phone. |
| Financial info | No | Nothing to buy, no payments. |
| Location | No | The app never reads location. |
| Sensitive info | No | None. |
| Contacts | No | Not used. |
| User content (photos, videos, files, other) | No | Problems and backups are stored on the phone. The camera reads a QR code on the phone and never saves or sends the image. |
| Browsing history, search history | No | Not recorded. |
| Identifiers (user ID, device ID) | No | None read or created for tracking. |
| Purchases | No | No in-app purchases. |
| Usage data, diagnostics (crash logs) | No | No analytics or crash-reporting code. |
| Other data | No | None. |

What about sharing? When the user shares a backup or a problem, the iPhone's share sheet sends it
where the user picks (Drive, email, a chat). The developer never receives it, so it is not
"collected". A user's own iCloud or computer backup of the phone may include the app's data, as
with any app; that is controlled by the user and Apple.

### Tracking
- The app does not track users, so it does not need the "Allow app to track" (App Tracking
  Transparency) prompt.

### Privacy manifest (a file inside the iPhone build, not a form)
Apple also checks a file called `PrivacyInfo.xcprivacy` in the iPhone project. Ask Claude Code to
make sure it says: tracking = false, no tracking domains, no collected data types, and lists the
"required reason" APIs the app and its plugins use (for example UserDefaults, used for settings).
If Apple sends an email about a missing reason after upload, Claude Code can add it.

---

## 2. Export compliance (encryption)
The app uses no encryption of its own (it makes no network requests; Bluetooth security is handled
by iOS itself). Put this in the iPhone app's `Info.plist`, so App Store Connect stops asking for
every build:

```xml
<key>ITSAppUsesNonExemptEncryption</key>
<false/>
```

In words: **ITSAppUsesNonExemptEncryption = NO**.

If App Store Connect asks anyway ("What type of encryption algorithms does your app implement?"),
choose **None of the algorithms mentioned above**. No export documents are needed.

---

## 3. Age rating questionnaire
Where: App Store Connect, open the app, then **App Information**, then **Age Rating**, and press Edit.

Answer **None** or **No** to every question:
- Parental controls, age checks: No.
- Unrestricted web access (a built-in web browser): No.
- User-generated content shared with other users: No. (There is no server and no chat. A problem can
  be sent as a code or file through the phone's share sheet, like sending any file.)
- Messaging and chat: No.
- Advertising: No.
- Profanity or crude humour: None.
- Horror or fear themes: None.
- Alcohol, tobacco or drug use: None.
- Mature or suggestive themes: None.
- Sexual content or nudity: None.
- Violence (cartoon, fantasy, realistic or graphic): None.
- Gambling, simulated gambling, contests, loot boxes: None / No.
- Medical or treatment information: None. The app gives no medical advice.
- Health or wellness topics (if the question is there): the app is about fitness training, so answer
  honestly. App Store Connect shows the rating your answers lead to before you save.

Suggested rating: **4+**. Do not choose the "Kids" category or "Made for Kids": the app is for
climbers of any age, not made specifically for children.

---

## 4. App Review information
Where: on the version page (2.0), scroll down to **App Review Information**.

- **Sign-in required:** leave it **off** (no account, no login).
- **Contact:** First and last name `[YOUR NAME]`, phone `[YOUR PHONE NUMBER]`, email `[CONTACT EMAIL]`.
- **Notes:** paste the text below.

```text
Zekreet Board is a training app for one specific home climbing board, the Zekreet board in Qatar (2.80 m x 3.95 m, 0-40 degrees, 463 T-nut holes), and its own 3D-printed hold set "Set 01 ASA v6" (180 holds). It is mainly used by the board's owner, family and friends.

No account or login is needed. The app works fully offline. It has no server, no analytics, no ads and no tracking, and all data stays on the device.

How to try it:
1. On first launch a short welcome tour appears. You can go through it or tap Skip.
2. The app follows the phone's language (11 languages). To change it, tap the gear icon in the top bar (Settings); the language choice is at the top.
3. Climb tab: tap any problem to see its holds marked with coloured rings. Open Wall view and log a try with one tap (Fell or Sent).
4. Set tab: tap holds to make your own problem, or tap Auto-set to make one for a chosen grade and angle.
5. Train tab: the Today card, sessions (for example Warm-up or Grip school), technique drills and finger-strength hangs with a 5-minute warm-up routine.
6. Progress tab: charts and history of what you logged.
7. Sharing: open a problem and share it as a code or QR code. On the Climb tab, "Scan a code" opens the camera to read a QR code; the camera permission is used only for this, and images are not saved or sent.

Hardware: the board lights (the bulb icon in the top bar) need an ESP32 LED controller mounted behind the physical board, connected over Bluetooth Low Energy. Without that hardware the lights simply cannot connect; every other feature works without it. Bluetooth is used only for this.

Notifications: optional training-day reminders in Settings, scheduled locally on the device.
```

---

## Good to know before you submit
- Apple sometimes questions apps made for a very small group of people. If the reviewer says the
  app is too specialised for the public App Store, two options exist: **Unlisted App Distribution**
  (the app is on the App Store but only people with the link can find it) or **TestFlight** (for
  testers you invite by email or a public link). Both are set up in App Store Connect.
- Screenshots: App Store Connect asks for iPhone screenshots in its required sizes. Claude Code can
  help make them.
