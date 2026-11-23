// The parts of Google's Firebase SDK (npm package "firebase", Apache License 2.0) that board groups use (app 2.2):
// anonymous sign-in and Cloud Firestore. build.mjs bundles this into its own minified script only when cloud-config.json
// is there, and the app loads it (cloud.js, loadCloudLib) only once this phone is in a board group, so a build or a
// phone without sync never runs it. The app talks to it through window.ZK_FB.
import { initializeApp } from 'firebase/app';
import { initializeAuth, indexedDBLocalPersistence, browserLocalPersistence, inMemoryPersistence, signInAnonymously, connectAuthEmulator } from 'firebase/auth';
import {
  initializeFirestore, connectFirestoreEmulator, doc, collection, query, where, onSnapshot, setDoc, getDoc, getDocs, deleteDoc,
  serverTimestamp, Timestamp,
} from 'firebase/firestore';

window.ZK_FB = {
  // cfg: the Firebase web config from cloud-config.json (plus `emulator` in the automatic checks)
  start(cfg) {
    const app = initializeApp({ apiKey: cfg.apiKey, authDomain: cfg.authDomain, projectId: cfg.projectId, appId: cfg.appId, messagingSenderId: cfg.messagingSenderId, storageBucket: cfg.storageBucket });
    // initializeAuth without a popup helper: getAuth() loads one, which hangs inside the iPhone app's web view
    const auth = initializeAuth(app, { persistence: [indexedDBLocalPersistence, browserLocalPersistence, inMemoryPersistence] });
    // long polling is chosen by itself where the web view can't stream (some Android web views)
    const fs = initializeFirestore(app, { ignoreUndefinedProperties: true });
    if (cfg.emulator) {
      const u = new URL(cfg.emulator.firestore);
      connectFirestoreEmulator(fs, u.hostname, +u.port);
      connectAuthEmulator(auth, cfg.emulator.auth, { disableWarnings: true });
    }
    return { app, auth, fs };
  },
  async signIn(auth) { // the same anonymous user every time on this phone (kept in its storage), or a new one
    await auth.authStateReady();
    if (auth.currentUser) return auth.currentUser.uid;
    return (await signInAnonymously(auth)).user.uid;
  },
  doc, collection, query, where, onSnapshot, setDoc, getDoc, getDocs, serverTimestamp, Timestamp,
  deleteDoc, // the app never deletes (it marks things deleted); the checks use it to see the rules refuse it
};
