// Förbindelsen med Fem i rads server: samma databas, konton och funktioner som appen (Femirad/app/…/FirebaseManager.kt).
import { initializeApp } from "firebase/app";
import { initializeAuth, indexedDBLocalPersistence, browserLocalPersistence, inMemoryPersistence, signInAnonymously, signOut, connectAuthEmulator } from "firebase/auth";
import { getDatabase, ref, get, set, update, push, onValue, serverTimestamp, connectDatabaseEmulator } from "firebase/database";
import { getFunctions, httpsCallable, connectFunctionsEmulator } from "firebase/functions";

let auth, db, functions;

const inTime = (promise, ms = 15000) => Promise.race([promise, new Promise((_, no) => setTimeout(() => no(new Error("timeout")), ms))]);

/** Ansluter och loggar in anonymt. Kontot sparas i webbläsaren. Svarar med spelarens id. */
export async function connect() {
  if (!auth) {
    const app = initializeApp(KONFIG);
    const a = initializeAuth(app, { persistence: [indexedDBLocalPersistence, browserLocalPersistence, inMemoryPersistence] });
    db = getDatabase(app);
    functions = getFunctions(app, "europe-west1");
    if (FEMU) { // bara i provbunten: den lokala servern
      connectAuthEmulator(a, `http://${location.hostname}:19099`, { disableWarnings: true });
      connectDatabaseEmulator(db, location.hostname, 19000);
      connectFunctionsEmulator(functions, location.hostname, 15001);
    }
    auth = a;
  }
  await inTime(auth.authStateReady());
  if (!auth.currentUser) await inTime(signInAnonymously(auth));
  return auth.currentUser.uid;
}

export const read = async (path) => (await inTime(get(ref(db, path)))).val();
export const write = (path, value) => set(ref(db, path), value);
export const listen = (path, onData, onError = () => {}) => onValue(ref(db, path), (s) => onData(s.val()), onError);

/** Anropar en serverfunktion. Felet har `reason` som i appen; "network" när servern inte svarade. */
export async function call(name, data = {}) {
  try {
    return (await httpsCallable(functions, name, { timeout: 20000 })(data)).data;
  } catch (e) {
    throw Object.assign(new Error(name), { reason: e.details?.reason || (e.code === "functions/not-found" ? "gone" : "network") });
  }
}

/** Säger till motspelaren i appen. `box`: turn_notifications eller accepted_notifications. */
export const notify = (box, targetUserId, matchId) => push(ref(db, box), { targetUserId, matchId, timestamp: serverTimestamp() }).catch(() => {});

/** Profilen, fält för fält som i appen: poängen får bara skapas som noll. */
export async function saveProfile(uid, name, isNew) {
  if (isNew) for (const field of ["points", "winStreak"]) if ((await read(`users/${uid}/${field}`)) === null) await inTime(write(`users/${uid}/${field}`, 0));
  await inTime(write(`users/${uid}/displayName`, name));
}

export async function removeAccount() {
  await call("deleteAccount");
  await signOut(auth);
}
