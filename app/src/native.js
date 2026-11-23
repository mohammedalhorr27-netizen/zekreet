// Phone-app bridge. Bundled by build.mjs into www/native.js and loaded before the app.
// The app only talks to window.ZK_NATIVE, so the same app code also runs as a plain web page.
import { Capacitor } from '@capacitor/core';
import { Preferences } from '@capacitor/preferences';
import { Filesystem, Directory, Encoding } from '@capacitor/filesystem';
import { Share } from '@capacitor/share';
import { Clipboard } from '@capacitor/clipboard';
import { Haptics, ImpactStyle } from '@capacitor/haptics';
import { StatusBar, Style } from '@capacitor/status-bar';
import { SplashScreen } from '@capacitor/splash-screen';
import { KeepAwake } from '@capacitor-community/keep-awake';
import { App } from '@capacitor/app';
import { BleClient, ConnectionPriority } from '@capacitor-community/bluetooth-le';
import { LocalNotifications } from '@capacitor/local-notifications';

const native = Capacitor.isNativePlatform();
let awake = null;

window.ZK_NATIVE = {
  native,
  platform: Capacitor.getPlatform(),

  // The phone can clear web storage when space runs low, so every save is mirrored into
  // Preferences (UserDefaults on iOS, SharedPreferences on Android) and copied back at launch.
  async restore() {
    if (!native) return;
    const { keys } = await Preferences.keys();
    for (const key of keys) {
      if (!key.startsWith('zk2.')) continue;
      const { value } = await Preferences.get({ key });
      if (value != null && localStorage.getItem(key) == null) localStorage.setItem(key, value);
    }
  },
  persist(key, value) {
    if (native) Preferences.set({ key, value }).catch(() => {});
  },

  // "Download" on a phone = write the file, then open the share sheet (Files, Drive, WhatsApp, email...)
  async saveFile(filename, text) {
    const r = await Filesystem.writeFile({ path: filename, data: text, directory: Directory.Cache, encoding: Encoding.UTF8 });
    await Share.share({ title: filename, files: [r.uri] });
  },
  async copy(text) { await Clipboard.write({ string: text }); },
  // text through the share sheet (a problem code to WhatsApp, for example)
  async shareText(title, text) { await Share.share({ title, text, dialogTitle: title }); },

  // Automatic backups (app 1.9) go in a Zekreet folder: Documents on the phone, which on Android 11 and newer needs no
  // permission and stays when the app is uninstalled. Where that's refused (older Android), the app's own folder instead.
  // where: 'docs' or 'data'. Only files this install of the app wrote can be listed or read back.
  backup: {
    dirs: { docs: Directory.Documents, data: Directory.Data },
    async write(name, text, alt) { // alt: another name to try if the file can't be overwritten (an older install owns it)
      let last = null;
      for (const [where, path] of [['docs', name], ['docs', alt], ['data', name]]) {
        if (!path) continue;
        try { await Filesystem.writeFile({ path: 'Zekreet/' + path, data: text, directory: this.dirs[where], encoding: Encoding.UTF8, recursive: true }); return { where, name: path }; }
        catch (e) { last = e; }
      }
      throw last;
    },
    async list() { // [{ name, where, size, mtime }], newest first
      const out = [];
      for (const where of ['docs', 'data']) {
        try {
          const r = await Filesystem.readdir({ path: 'Zekreet', directory: this.dirs[where] });
          for (const f of r.files || []) if (f.type !== 'directory' && /^zekreet-auto-backup-.*\.json$/.test(f.name)) out.push({ name: f.name, where, size: f.size || 0, mtime: +f.mtime || 0 });
        } catch (e) { /* no folder yet */ }
      }
      return out.sort((a, b) => b.mtime - a.mtime || b.name.localeCompare(a.name));
    },
    async read(name, where) { return (await Filesystem.readFile({ path: 'Zekreet/' + name, directory: this.dirs[where], encoding: Encoding.UTF8 })).data; },
    async remove(name, where) { await Filesystem.deleteFile({ path: 'Zekreet/' + name, directory: this.dirs[where] }).catch(() => {}); },
  },

  tap() { if (native) Haptics.impact({ style: ImpactStyle.Light }).catch(() => {}); },
  // Rest timer finished: a longer buzz you can feel with the phone on the mat.
  buzz() { if (native) Haptics.vibrate({ duration: 600 }).catch(() => {}); },

  // Android back button: the app decides (close a sheet, leave wall view...). At the top level it minimises.
  onBack(fn) { if (native) App.addListener('backButton', () => fn()).catch(() => {}); },
  minimize() { if (native) App.minimizeApp().catch(() => {}); },
  // Coming back to the app (for example after the phone locked): let timers catch up.
  onResume(fn) { if (native) App.addListener('resume', () => fn()).catch(() => {}); },
  // Training-day reminders (app 2.0, @capacitor/local-notifications). The app owns ids 7000-7099; set() replaces them all.
  notify: {
    async allowed(ask) {
      let p = await LocalNotifications.checkPermissions();
      if (p.display !== 'granted' && ask) p = await LocalNotifications.requestPermissions();
      return p.display === 'granted';
    },
    async set(list, channelName) { // list: [{ id, title, body, at (ms) }]
      if (Capacitor.getPlatform() === 'android') await LocalNotifications.createChannel({ id: 'training', name: channelName || 'Training reminders', importance: 3 }).catch(() => {});
      const pend = await LocalNotifications.getPending(), ours = pend.notifications.filter(n => n.id >= 7000 && n.id < 7100);
      if (ours.length) await LocalNotifications.cancel({ notifications: ours.map(n => ({ id: n.id })) });
      // isExactNotification false: a reminder a few minutes late is fine, and it keeps the plugin from opening Android's
      // "Alarms & reminders" screen (the app doesn't ask for exact alarms)
      if (list.length) await LocalNotifications.schedule({ notifications: list.map(n => ({ id: n.id, title: n.title, body: n.body, channelId: 'training',
        smallIcon: 'ic_stat_zekreet', iconColor: '#8A1538', isExactNotification: false, schedule: { at: new Date(n.at), allowWhileIdle: true } })) });
    },
    onTap(fn) { if (native) LocalNotifications.addListener('localNotificationActionPerformed', a => fn(a.notification)).catch(() => {}); },
  },
  // Leaving the app (home button, switching apps): last chance to write a backup that's waiting.
  onPause(fn) { if (native) App.addListener('pause', () => fn()).catch(() => {}); },

  // Keep the screen on while a board is showing, so the phone doesn't lock mid-problem.
  keepAwake(on) {
    if (!native || awake === on) return;
    awake = on;
    (on ? KeepAwake.keepAwake() : KeepAwake.allowSleep()).catch(() => {});
  },

  async theme(dark, bg) {
    if (!native) return;
    try {
      await StatusBar.setStyle({ style: dark ? Style.Dark : Style.Light }); // Style.Dark = light text for dark backgrounds
      if (Capacitor.getPlatform() === 'android' && bg) await StatusBar.setBackgroundColor({ color: bg });
    } catch (e) { /* older OS versions ignore this */ }
  },
  hideSplash() { if (native) SplashScreen.hide().catch(() => {}); },

  // Board lights over Bluetooth LE. The app (src/lights.js) knows the protocol; this only moves bytes.
  ble: {
    ready: false, id: null, chunk: 20,
    async init(strings) {
      if (!this.ready) { await BleClient.initialize({ androidNeverForLocation: true }); this.ready = true; }
      if (strings) BleClient.setDisplayStrings(strings).catch(() => {});
      if (!(await BleClient.isEnabled())) { const e = new Error('Bluetooth is off'); e.code = 'off'; throw e; }
    },
    // shows the phone's list of nearby controllers that offer the board-lights service
    async pick(service, strings) {
      await this.init(strings);
      const d = await BleClient.requestDevice({ services: [service] });
      return { id: d.deviceId, name: d.name || '' };
    },
    // no list: looks for nearby controllers for a few seconds and returns the best one, or null. A "Zekreet Laser"
    // beats any other controller, then the strongest signal wins. Stops early once a laser has been heard for 1.5 s.
    async find(service, ms = 6000) {
      await this.init();
      const seen = new Map();
      let laserAt = 0;
      await BleClient.requestLEScan({ services: [service], allowDuplicates: false }, r => {
        if (!r || !r.device) return;
        const name = r.device.name || r.localName || '';
        seen.set(r.device.deviceId, { id: r.device.deviceId, name, rssi: typeof r.rssi === 'number' ? r.rssi : -999 });
        if (!laserAt && /laser/i.test(name)) laserAt = Date.now();
      });
      const t0 = Date.now();
      while (Date.now() - t0 < ms && !(laserAt && Date.now() - laserAt > 1500)) await new Promise(r => setTimeout(r, 200));
      await BleClient.stopLEScan().catch(() => {});
      const all = [...seen.values()].sort((a, b) => (/laser/i.test(b.name) - /laser/i.test(a.name)) || (b.rssi - a.rssi));
      return all[0] ? { id: all[0].id, name: all[0].name } : null;
    },
    async connect(id, onGone) {
      await this.init();
      if (Capacitor.getPlatform() === 'ios') await BleClient.getDevices([id]).catch(() => {}); // iOS must know the device first
      await BleClient.connect(id, () => { if (this.id === id) this.id = null; if (onGone) onGone(); }, { timeout: 8000 });
      this.id = id;
      try { this.chunk = Math.max(20, Math.min(240, (await BleClient.getMtu(id)) - 3)); } catch (e) { this.chunk = 20; }
    },
    async notify(service, characteristic, fn) {
      await BleClient.startNotifications(this.id, service, characteristic, dv => fn(new Uint8Array(dv.buffer, dv.byteOffset, dv.byteLength)));
    },
    // sends the bytes in pieces the connection can carry, each confirmed before the next
    async write(service, characteristic, bytes) {
      for (let i = 0; i < bytes.length; i += this.chunk) {
        const part = bytes.slice(i, i + this.chunk);
        await BleClient.write(this.id, service, characteristic, new DataView(part.buffer, part.byteOffset, part.byteLength));
      }
    },
    async disconnect() { const id = this.id; this.id = null; if (id) await BleClient.disconnect(id).catch(() => {}); },
    // a firmware update (ota.js) asks Android for a faster connection while it sends; iOS picks its own
    async fast(on) {
      if (!this.id || Capacitor.getPlatform() !== 'android') return;
      await BleClient.requestConnectionPriority(this.id, on ? ConnectionPriority.CONNECTION_PRIORITY_HIGH : ConnectionPriority.CONNECTION_PRIORITY_BALANCED).catch(() => {});
    },
  },
};
