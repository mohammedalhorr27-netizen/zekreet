# Sync between phones: setting up board groups (app 2.2)

This guide turns on **Sync between phones**. When it's on, two or more phones that climb on the same board (yours,
a training partner's, your own phone and tablet) can join one **board group**. From then on the problems, lists,
climbers with their logbooks, sessions, plans, hang results, hold-care reports, beta notes and video links stay the
same on every phone in the group, within a few seconds when they're online.

The group is kept in **Google Firebase** (a Google service for app data), in a project that belongs to you. It's free
on Firebase's **Spark** plan, which has daily limits and never sends a bill. You do this setup once, on your computer,
in about 20 minutes. Nobody using the app needs an account or a password.

Without this setup the app works exactly as before: everything stays on the phone, and Settings says that sync isn't
set up in this version.

---

## What you need
- A Google account (a Gmail address is fine).
- The project folder on your computer, with `npm install` already done.
- About 20 minutes.

Firebase changes its menus now and then. If a button in these steps has a slightly different name, pick the one that
means the same. If you can't find a page, type its name (for example "Authentication") into the search box at the top
of the Firebase console.

---

## Step 1: Create the Firebase project
1. Open **https://console.firebase.google.com** in Chrome or Edge and sign in with your Google account.
2. Click **Create a project** (on some screens: **Get started with a Firebase project** or **Add project**).
3. **Project name:** type `zekreet-board` and click **Continue**. Firebase shows a project ID under the name, for
   example `zekreet-board-1a2b3`. You don't need to remember it.
4. If it asks to accept the Firebase terms, tick the box and click **Continue**.
5. If it offers **Gemini in Firebase** (AI help), you can switch it off. The app doesn't need it. Click **Continue**.
6. **Google Analytics:** switch it **off**. The app doesn't use analytics. Click **Create project**.
7. Wait until it says the project is ready, then click **Continue**.

**Check:** the console now shows your project. At the bottom of the left menu it says **Spark** (the no-cost plan).
Don't upgrade to Blaze: the app is built to stay inside the free limits, and Spark can never cost money.

## Step 2: Turn on anonymous sign-in
Each phone signs in without an account ("anonymously"), so the database knows a request comes from the app.
1. In the left menu, open **Security**, then **Authentication**. (On older screens it's **Build**, then
   **Authentication**.)
2. Click **Get started**.
3. Click the **Sign-in method** tab.
4. In the list of providers, click **Anonymous**.
5. Switch on **Enable** and click **Save**.

**Check:** the providers list shows **Anonymous** with the status **Enabled**.

## Step 3: Create the database
1. In the left menu, open **Databases & Storage**, then **Firestore**. (On older screens: **Build**, then
   **Firestore Database**.)
2. Click **Create database**.
3. If it asks for an edition, choose **Standard edition** and click **Next**.
4. **Database ID:** leave it as `(default)`.
5. **Location:** this is where the data is kept, and it can't be changed later.
   - Choose **me-central1 (Doha)** if it's in the list. That is Google's region in Qatar.
   - If it isn't there, choose **me-central2 (Dammam)**, in Saudi Arabia.
   - If neither is there, or the console says a location needs the paid plan, choose **europe-west1 (Belgium)**.
   Click **Next**.
6. **Secure rules:** choose **Start in production mode** (it locks everything; the next step opens exactly what the
   app needs). Click **Create**.

**Check:** after a few seconds you see the empty database with the tabs **Data**, **Rules**, **Indexes** and
**Usage** (the names can differ a little).

## Step 4: Publish the rules
The rules decide who may read and change what. The project has them ready in the file `firestore.rules`.
1. In Firestore, click the **Rules** tab.
2. Click in the editor, press **Ctrl+A** (Mac: Cmd+A) and **Delete**, so it's empty.
3. On your computer, open the project folder and open `firestore.rules` with Notepad (right-click, **Open with**,
   **Notepad**). Press **Ctrl+A**, then **Ctrl+C**.
4. Back in the Firebase editor, press **Ctrl+V**.
5. Click **Publish**.

**Check:** no red marks in the editor, and a line like "Last published: just now". If you see an error, the paste
was probably cut off: repeat steps 2 to 5.

Whenever a new version of the app changes `firestore.rules`, do this step again.

## Step 5: Register the app and copy its settings
1. At the top of the left menu, click the **gear** next to **Project Overview**, then **Project settings**.
2. Stay on the **General** tab and scroll down to **Your apps**.
3. Click the **`</>`** button (Web).
4. **App nickname:** type `Zekreet app`. Leave **Also set up Firebase Hosting** unticked. Click **Register app**.
5. Firebase shows a block of code with `const firebaseConfig = {` and then lines like `apiKey: "…"`,
   `authDomain: "…"`, `projectId: "…"`, `appId: "…"`. Select from the `{` to the matching `}` (including both
   braces) and copy it (**Ctrl+C**).
6. Click **Continue to console**.

You can find this again later: **Project settings**, **General**, **Your apps**, then under **SDK setup and
configuration** choose **Config**.

## Step 6: Put the settings in the project folder
1. In the project folder (the one with `package.json` in it), make a new text file called exactly
   **`cloud-config.json`**.
   On Windows: in File Explorer turn on **View**, **Show**, **File name extensions** first, so the file doesn't end
   up as `cloud-config.json.txt`.
2. Open it with Notepad, paste what you copied (**Ctrl+V**) and save.

It can stay exactly as Firebase showed it. It looks like this (with your own values):

```json
{
  "apiKey": "AIzaSyB...",
  "authDomain": "zekreet-board-1a2b3.firebaseapp.com",
  "projectId": "zekreet-board-1a2b3",
  "storageBucket": "zekreet-board-1a2b3.firebasestorage.app",
  "messagingSenderId": "123456789012",
  "appId": "1:123456789012:web:abc123def456"
}
```

Is this secret? No. These values only say which Firebase project to use; every web app that uses Firebase carries
them. What protects the data is the rules (Step 4) and the group codes. It's fine to keep the file in the project
folder and in your zips. But anyone who gets an app built with it can make groups in your project, which uses your
free limits (see "Store builds" below).

## Step 7: Build and put it on the phones
1. Open a terminal in the project folder and run:

   ```
   npm run sync
   ```

2. **Check:** the first line of the output ends with
   `with sync between phones (Firebase project zekreet-board-1a2b3)`. If it says `without sync between phones (no
   cloud-config.json)`, the file isn't in the right folder or has the wrong name.
3. Build and install the app on each phone the way you always do (Android Studio's Run button, or an APK).

If the build stops with "cloud-config.json isn't a Firebase web config", copy the block from Step 5 again.

## Step 8: Try it with two phones
1. **Phone A:** open **Settings** (the gear), scroll to **Sync between phones**, tap **Start a board group**. If it
   asks for your name, type it, then tap **Start the group**. A QR code appears.
2. **Phone B:** open **Settings**, tap **Join a board group**, then **Scan the code** and point the camera at the QR
   code on phone A. Tap **Join the group**.
3. Phone B shows **Who's climbing?** with the climbers from phone A. Tap yourself, or add a new climber.
4. On phone A, save a new problem. Within a few seconds it's in the list on phone B.

**Check:** the dot next to the round initials button at the top is green and says **Synced** (on a wide screen).
In the Firebase console, **Firestore**, **Data** now shows a `boards` collection with one document: your group.

---

## How it works, in plain words
- **The group code** is 24 random letters and digits, shown as a QR code (Settings, **Show the code**). It's the key
  to the group: a phone that has it can join. There are more possible codes than grains of sand on Earth, so nobody
  finds one by guessing.
- **Everything stays on each phone**, as before. The group is an extra copy that the phones merge with. If the
  internet is gone, nothing stops: changes wait on the phone (the dot shows **Offline**) and go out when it's back,
  even if the app was closed in between.
- **Merging:** for a problem, list, climber, plan and so on, the newest change wins. Logbook entries are never lost:
  entries made on two phones at the same time are both kept. Deleting a problem or an entry marks it deleted on every
  phone.
- **Joining:** everything on the joining phone is added to the group; nothing on it is deleted. A new phone with
  nothing on it takes the group's climbers instead of adding an empty "Me".
- **Leaving** (Settings, **Leave the group**): the phone stops syncing and keeps everything it has. The other phones
  and the group carry on.

### What syncs and what doesn't
| Syncs | Stays on each phone |
|---|---|
| Problems you set (built-in starter problems are already on every phone) | Settings: language, colours, board angle, sounds, reminders, which climber is climbing |
| Every climber's logbook (tries, sends, grade votes, stars, notes) | The session running right now (it syncs once it's ended) |
| Climbers (name, height, level), lists, projects, beta notes, video links | Automatic backup files, the board-lights connection, the error log |
| Training sessions, 4-week plans, hang ladders and strength tests | |
| Hold-care reports | |

### The trade-off of a code as a key
Anyone who has the group code can see and change everything in that group: a screenshot of the QR code or a
forwarded message is enough. So share the code only with people who climb on your board. There's no way to throw
one phone out of a group. If a code got out, start a new group on one phone, then on every other phone leave the old
group and join the new one. Delete the old group in the console afterwards (below).

Firebase itself also keeps the data: you, as the owner of the project, can see it in the console. Google runs the
servers for you and doesn't use the data for anything else (Firebase's terms).

### Deleting a group's data
1. Firebase console, **Firestore**, **Data**.
2. Click **boards**, then the group's document. Its name is the group code without spaces.
3. Click the **⋮** (three dots) at the top of that document's column and choose **Delete document**. If it offers
   to delete the nested collections too, tick that. Confirm.

Do this when someone asks you to delete their data (the privacy policy says they can), or for a group nobody uses.

---

## Free limits
The Spark plan allows, every day: 50,000 document reads, 20,000 document writes and 20,000 deletes, and 1 GB of data
in total. A board group uses very little of that:
- Starting or joining a group sends or reads everything once: one document per problem, per problem's logbook, per
  session and so on (a busy year of climbing is a few thousand).
- After that a phone only asks for what changed since it last looked, and each change is one write.

If a day's limit is ever reached, the app says so and keeps changes on the phone; they go out the next day. The
limits reset around midnight in California, which is about 10 or 11 in the morning in Qatar. You can watch the use
in the console under **Firestore**, **Usage**.

## Store builds
`npm run sync` puts `cloud-config.json` into every build, including store builds. Decide before a store upload:
- **Store build without sync (simplest):** rename the file to `cloud-config.off.json` before building, and back
  afterwards. Store users then see "Sync between phones isn't set up in this version", and the store privacy
  answers stay "no data collected".
- **Store build with sync:** every store user could then make board groups in your Firebase project. Their groups
  use your free limits, and you hold their data. Then use the "with sync" answers in `store/play-data-safety.md`
  and `store/app-store-privacy.md`, put the sync section of `store/privacy-policy.html` online, and ask Claude Code
  to add the collected data types to the iPhone's privacy manifest (`PrivacyInfo.xcprivacy`).

## When something doesn't work
- **Settings says "Sync between phones isn't set up in this version of the app".** The app was built without
  `cloud-config.json`. Check Step 6 and Step 7 (the output line), then install the new build.
- **"The sync service turned this phone away."** Usually Anonymous sign-in isn't enabled (Step 2) or the rules
  aren't published (Step 4). On the phone, open **Settings**, **Help**, **Copy a report** and look at the error lines
  (or send the report to Claude Code): `auth/admin-restricted-operation` or `auth/operation-not-allowed` means
  Step 2, `permission-denied` means Step 4.
- **"Can't reach the sync service."** The phone has no internet, or a network that blocks Google's services.
- **"No board group has that code."** A letter was typed wrong. Scanning the QR code avoids typos. The letters i, l
  and o are never used (they count as 1 and 0), so mixing them up doesn't matter.
- **A change doesn't show up on the other phone.** Check both dots at the top. **Offline** or **Saving** means it's
  still on its way; it goes out by itself once the phone is online and the app is open.

## For Claude Code and developers
- Files: `src/cloud.js` (board groups, the Settings section, the adapter between the app's sync engine and
  Firestore), `src/firebase.mjs` (the parts of the Firebase SDK the app uses, bundled by `build.mjs` into
  `www/zk-firebase.js` only when `cloud-config.json` exists), `firestore.rules`, and the sync engine in `src/app1.js`
  (also used by the claude.ai version with Claude's storage).
- Data in Firestore, under `boards/{groupId}`: `problems/{id}` (the problem as the app keeps it), `logs/{problemId}`
  (`{ pid, e: { entryId: entry as JSON }, updatedAt }`, written as a merge), and `climbers`, `lists`, `projects`,
  `beta`, `sessions`, `plans`, `hangs`, `care`, `videos` (`{ id, v: item as JSON, at }` or `{ id, del: true, at }`).
  Every write sets `ts` to the server time; a phone asks only for documents with a newer `ts`.
- Tests: `npm run check` includes the `sync:` checks, which run two copies of the app against the Firebase emulators
  on the computer (nothing goes to your real project). They need Java (version 21 or newer) and firebase-tools
  (`npm install --no-save firebase-tools`, about 300 MB, or `npm install -g firebase-tools`). Without them the checks
  are skipped with a note and `npm run check` still passes. The first run downloads the Firestore emulator (about
  60 MB). `npm run check sync` runs only these.
