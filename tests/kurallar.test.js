// Firestore kurallarını gerçek emülatörde, uygulamanın yaptığı işlemlerin aynısıyla dener.
import { test, before, beforeEach, after } from 'node:test';
import { readFileSync } from 'node:fs';
import { initializeTestEnvironment, assertSucceeds as ok, assertFails as ret } from '@firebase/rules-unit-testing';
import { doc, collection, getDoc, getDocs, setDoc, updateDoc, deleteDoc, writeBatch, arrayUnion, arrayRemove, increment, deleteField, query, orderBy, startAt, endBefore, documentId } from 'firebase/firestore';

let env; const now = () => Date.now(), GUN = 864e5;
before(async () => { env = await initializeTestEnvironment({ projectId: 'demo-vird', firestore: { rules: readFileSync('firestore.rules', 'utf8'), host: '127.0.0.1', port: 8080 } }); });
after(() => env.cleanup());
const db = u => env.authenticatedContext(u).firestore();
const T = [{ id: 'salavat', name: 'Salavat', period: 'd', target: 100, unit: 'adet' }];
// Aile grubu: ali (sahip, uA), bilal (uB), can (telefonsuz). Arkadaş grubu: ali + deniz (uD). yaban (uY) hiçbirinde yok.
beforeEach(async () => {
  await env.clearFirestore();
  await env.withSecurityRulesDisabled(async c => {
    const d = c.firestore(), P = (id, owner, groups, managed = false) => setDoc(doc(d, 'people', id), { name: id, since: 1, owner, managed, groups, tasks: T });
    await P('ali', 'uA', ['aile', 'ark']); await P('bilal', 'uB', ['aile']); await P('can', '', ['aile'], true); await P('deniz', 'uD', ['ark']); await P('yaban', 'uY', []);
    for (const [u, p] of [['uA', 'ali'], ['uB', 'bilal'], ['uD', 'deniz'], ['uY', 'yaban']]) await setDoc(doc(d, 'devices', u), { pid: p, joined: '' });
    await setDoc(doc(d, 'groups/aile'), { name: 'Aile', type: 'aile', owner: 'ali', created: 1, members: ['ali', 'bilal', 'can'], names: { ali: 'ali', bilal: 'bilal' }, tasks: T });
    await setDoc(doc(d, 'groups/ark'), { name: 'Ark', type: 'ozel', owner: 'ali', created: 1, members: ['ali', 'deniz'], names: { ali: 'ali', deniz: 'deniz' }, tasks: [] });
    await setDoc(doc(d, 'people/ali/logs/d_2026-12-27'), { salavat: 5 });
    await setDoc(doc(d, 'invites/genel000000'), { gid: 'aile', gname: 'Aile', gtype: 'aile', by: 'ali', created: now(), exp: now() + 6 * GUN });
    await setDoc(doc(d, 'invites/eski0000000'), { gid: 'aile', gname: 'Aile', gtype: 'aile', by: 'ali', created: 1, exp: 2 });
    await setDoc(doc(d, 'invites/tasiali0000'), { gid: 'aile', gname: 'Aile', gtype: 'aile', by: 'ali', created: now(), exp: now() + GUN / 2, target: 'ali', fname: 'ali' });
  });
});
const katil = async (u, t) => setDoc(doc(db(u), 'groups/aile/joins', u), { invite: t, at: now() });

test('yeni kişi oluşturma', async () => {
  const d = db('uN'), b = writeBatch(d);
  b.set(doc(d, 'people/yeni'), { name: 'Yeni', since: now(), owner: 'uN', managed: false, groups: [], tasks: T, consent: { v: 1, at: now() } });
  b.set(doc(d, 'devices/uN'), { pid: 'yeni', joined: '' }); await ok(b.commit());
});
test('grup kurma', async () => {
  const d = db('uY'), b = writeBatch(d);
  b.set(doc(d, 'groups/g2'), { name: 'G2', type: 'ozel', owner: 'yaban', created: now(), members: ['yaban'], names: { yaban: 'yaban' }, tasks: [] });
  b.update(doc(d, 'people/yaban'), { groups: arrayUnion('g2') }); await ok(b.commit());
});
test('kendi kaydını artırma ve sayfalı okuma', async () => {
  const d = db('uA'), c = collection(d, 'people/ali/logs'), q = query(c, orderBy(documentId()));
  await ok(setDoc(doc(c, 'd_2026-12-27'), { salavat: increment(3) }, { merge: true }));
  await ok(getDocs(query(q, startAt('d_2026-11-12')))); await ok(getDocs(query(q, endBefore('d_2026-11-12'))));
  await ok(getDocs(query(collection(db('uB'), 'people/ali/logs'), orderBy(documentId()), startAt('d_2026-11-12'))));
});
test('başkasının kaydına yazılamaz, telefonsuz üyeninkine yazılır', async () => {
  await ret(setDoc(doc(db('uB'), 'people/ali/logs/d_x'), { salavat: 1 }));
  await ok(setDoc(doc(db('uB'), 'people/can/logs/d_x'), { salavat: increment(1) }, { merge: true }));
  await ret(getDoc(doc(db('uY'), 'people/ali/logs/d_2026-12-27')));
});
test('görev geçmişi (hist) yazılabilir', async () => {
  await ok(updateDoc(doc(db('uA'), 'people/ali'), { tasks: T, hist: [{ u: '2026-12-26', t: T }] }));
  await ok(updateDoc(doc(db('uB'), 'groups/aile'), { tasks: T, hist: [{ u: '2026-12-26', t: T }] }));
});
test('davetle katılma (mevcut kullanıcı)', async () => {
  const d = db('uY'), b = writeBatch(d);
  b.set(doc(d, 'groups/aile/joins/uY'), { invite: 'genel000000', at: now() });
  b.update(doc(d, 'groups/aile'), { members: arrayUnion('yaban'), 'names.yaban': 'yaban' });
  b.update(doc(d, 'people/yaban'), { groups: arrayUnion('aile') }); await ok(b.commit());
});
test('davetle katılma (yeni telefon, yeni kişi)', async () => {
  await ok(katil('uN', 'genel000000')); const d = db('uN'); await ok(getDoc(doc(d, 'groups/aile')));
  const b = writeBatch(d);
  b.set(doc(d, 'people/yeni'), { name: 'Yeni', since: now(), owner: 'uN', managed: false, groups: ['aile'], tasks: T, consent: { v: 1, at: now() } });
  b.set(doc(d, 'devices/uN'), { pid: 'yeni', joined: 'aile' });
  b.update(doc(d, 'groups/aile'), { members: arrayUnion('yeni'), 'names.yeni': 'Yeni' }); await ok(b.commit());
});
test('süresi geçmiş davet işe yaramaz', async () => { await ret(katil('uN', 'eski0000000')); });
test('genel davetle başkasının kaydı sahiplenilemez', async () => {
  await katil('uN', 'genel000000'); const d = db('uN'), b = writeBatch(d);
  b.set(doc(d, 'devices/uN'), { pid: 'ali', joined: 'aile', invite: 'genel000000' }); b.update(doc(d, 'people/ali'), { owner: 'uN' }); await ret(b.commit());
});
test('yeniden kurulum: taşıma linkiyle kayıtlara dönme, link tek kullanımlık', async () => {
  await ok(katil('uN', 'tasiali0000')); const d = db('uN'), b = writeBatch(d);
  b.set(doc(d, 'devices/uN'), { pid: 'ali', joined: 'aile', invite: 'tasiali0000' });
  b.update(doc(d, 'people/ali'), { owner: 'uN', managed: false, consent: { v: 1, at: now() } }); await ok(b.commit());
  await ok(deleteDoc(doc(d, 'invites/tasiali0000')));
  await ok(updateDoc(doc(d, 'groups/aile'), { 'names.ali': 'ali' }));
  await ok(getDocs(query(collection(d, 'people/ali/logs'), orderBy(documentId()), startAt('d_2026-11-12'))));
  await ok(getDoc(doc(d, 'groups/ark'))); // öteki grubu da görür
  await ok(setDoc(doc(d, 'people/ali/logs/d_2026-12-27'), { salavat: increment(1) }, { merge: true }));
});
test('taşıma linki üretme: kendisi, telefonsuz üye, sahip; başkası üretemez', async () => {
  const iv = (t, by) => ({ gid: 'aile', gname: 'Aile', gtype: 'aile', by, created: now(), exp: now() + GUN - 6e4, target: t, fname: t });
  await ok(setDoc(doc(db('uB'), 'invites/a1'), iv('bilal', 'bilal'))); await ok(setDoc(doc(db('uB'), 'invites/a2'), iv('can', 'bilal')));
  await ok(setDoc(doc(db('uA'), 'invites/a3'), iv('bilal', 'ali'))); await ret(setDoc(doc(db('uB'), 'invites/a4'), iv('ali', 'bilal')));
});
test('genel davet: en fazla 7 gün, dışarıdan üretilemez', async () => {
  const iv = g => ({ gid: 'aile', gname: 'Aile', gtype: 'aile', by: 'x', created: now(), exp: now() + g * GUN - 6e4 });
  await ok(setDoc(doc(db('uB'), 'invites/b1'), iv(7))); await ret(setDoc(doc(db('uB'), 'invites/b2'), iv(30))); await ret(setDoc(doc(db('uY'), 'invites/b3'), iv(1)));
});
test('üye sahipliği alamaz, başkasını çıkaramaz, grubu silemez', async () => {
  const g = doc(db('uB'), 'groups/aile');
  await ret(updateDoc(g, { owner: 'bilal' })); await ret(updateDoc(g, { members: arrayRemove('ali') })); await ret(deleteDoc(g));
});
test('sahip telefonlu üyeyi çıkarır, çıkan artık göremez', async () => {
  const d = db('uA'), b = writeBatch(d);
  b.update(doc(d, 'groups/aile'), { members: arrayRemove('bilal'), 'names.bilal': deleteField() });
  b.update(doc(d, 'people/bilal'), { groups: arrayRemove('aile') }); await ok(b.commit());
  await ok(deleteDoc(doc(d, 'groups/aile/joins/uB')));
  await ret(getDoc(doc(db('uB'), 'groups/aile'))); await ret(getDoc(doc(db('uB'), 'people/ali')));
});
test('gruptan ayrılma', async () => {
  const d = db('uB'), b = writeBatch(d);
  b.update(doc(d, 'groups/aile'), { members: arrayRemove('bilal'), 'names.bilal': deleteField() }); b.update(doc(d, 'people/bilal'), { groups: arrayRemove('aile') });
  await ok(b.commit()); await ok(deleteDoc(doc(d, 'groups/aile/joins/uB')));
});
test('sahip sahipliği devrederek ayrılır', async () => {
  const d = db('uA'), b = writeBatch(d);
  b.update(doc(d, 'groups/aile'), { members: arrayRemove('ali'), 'names.ali': deleteField(), owner: 'bilal' }); b.update(doc(d, 'people/ali'), { groups: arrayRemove('aile') }); await ok(b.commit());
});
test('telefonsuz üye ekleme ve silme', async () => {
  const d = db('uB'), b = writeBatch(d);
  b.set(doc(d, 'people/kucuk'), { name: 'Küçük', since: now(), owner: '', managed: true, groups: ['aile'], tasks: T }); b.update(doc(d, 'groups/aile'), { members: arrayUnion('kucuk') }); await ok(b.commit());
  const s = writeBatch(d); s.update(doc(d, 'groups/aile'), { members: arrayRemove('kucuk') }); s.delete(doc(d, 'people/kucuk')); await ok(s.commit());
});
test('verilerimi sil', async () => {
  const d = db('uB'); await ok(deleteDoc(doc(d, 'people/bilal/logs/d_1')));
  await ok(updateDoc(doc(d, 'groups/aile'), { members: arrayRemove('bilal'), 'names.bilal': deleteField() }));
  await ok(deleteDoc(doc(d, 'people/bilal'))); await ok(deleteDoc(doc(d, 'devices/uB')));
});
