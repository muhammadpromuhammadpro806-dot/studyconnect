const admin = require("firebase-admin");

const DRY = String(process.env.DRY_RUN || "false").toLowerCase() === "true";
const sa = JSON.parse(process.env.FIREBASE_SERVICE_ACCOUNT);
admin.initializeApp({ credential: admin.credential.cert(sa) });
const db = admin.firestore();

const now = Date.now();
const cutoff = admin.firestore.Timestamp.fromMillis(now - 24 * 60 * 60 * 1000);
const COMMUNITIES = [
  "mathematics", "physics", "biology", "english",
  "computer-science", "o-level-prep", "a-level-prep", "university-entrance",
];

let found = 0, removed = 0;

async function purge(colRef, field, limitTs) {
  for (;;) {
    const snap = await colRef.where(field, "<", limitTs).limit(300).get();
    if (snap.empty) return;
    found += snap.size;
    if (DRY) return;
    const batch = db.batch();
    snap.docs.forEach((d) => batch.delete(d.ref));
    await batch.commit();
    removed += snap.size;
  }
}

(async () => {
  console.log(`Cleanup start. DRY_RUN=${DRY}. Cutoff=${cutoff.toDate().toISOString()}`);

  for (const f of await db.collection("friendships").listDocuments())
    await purge(f.collection("messages"), "createdAt", cutoff);

  for (const g of await db.collection("groups").listDocuments())
    await purge(g.collection("messages"), "createdAt", cutoff);

  for (const c of COMMUNITIES)
    await purge(db.collection("communities").doc(c).collection("posts"), "createdAt", cutoff);

  for (;;) {
    const snap = await db.collection("posts")
      .where("expireAt", "<", admin.firestore.Timestamp.fromMillis(now)).limit(100).get();
    if (snap.empty) break;
    found += snap.size;
    if (DRY) break;
    for (const d of snap.docs) await db.recursiveDelete(d.ref);
    removed += snap.size;
  }

  console.log(`Done. Found ${found} expired items, deleted ${removed}.`);
  process.exit(0);
})().catch((e) => { console.error(e); process.exit(1); });
