// Fem i rad i webbläsaren, för den som har fått en inbjudan (/spela/?<kod>). Samma partier, regler och server som appen; den
// som öppnar länken sitter alltid på plats 2. Byggs av tools/spela.py till assets/spela/spela.js och hämtas först vid trycket.
import * as server from "./server.js";
import { createBoard } from "./brade.js";
import { isClean } from "./namn.js";
import R from "regler";
import renju from "renju";

const ME = 2, HOST = 1;
const RANKS = [100, 300, 600, 1000, 1500, 2000];
const BOARD_ONLY = { free: "opening_free", swap: "Swap", swap2: "Swap2", pro: "Pro", pro2: "Pro2", rif: "RIF" };

let texts, files, lang, code, id;
let uid = null, profile = null, match = null, game = null, host = {}, board = null, stop = [];
let mark = null, mirrored = false, blockedAt = false, offline = false, resigned = false, asked = false, seenEnd = false, before = null, dialog = "", counted = "";

const $ = (s) => document.querySelector(s);
/** Appens text med %1$s, %2$d och %% ifyllda. */
const t = (key, ...args) => (texts[key] ?? key).replace(/%(?:(\d)\$)?[sd]|%%/g, (m, n) => (m === "%%" ? "%" : args[(n || 1) - 1]));
const join = (...parts) => parts.filter(Boolean).join(t("between_sentences"));
const saved = { get: (k) => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch { /* privat läge */ } } };

function el(tag, props = {}, ...children) {
  const e = Object.assign(document.createElement(tag), props);
  e.append(...children.filter((c) => c !== null && c !== undefined && c !== false));
  return e;
}
const button = (text, onclick, className = "knapp") => el("button", { type: "button", className, onclick }, el("b", {}, text));
const para = (text, className = "") => text && el("p", { className }, text);
const piece = (color) => el("i", { className: color === 1 ? "sten" : "sten vit" });

/** En pappersruta ovanpå sidan. `name` gör att samma ruta inte byggs om i onödan. */
function sheet(name, ...children) {
  dialog = name;
  const paper = el("div", { className: "ark", role: "dialog", ariaModal: "true", tabIndex: -1 }, ...children);
  $("#ruta").replaceChildren(paper);
  $("#ruta").hidden = false;
  paper.focus({ preventScroll: true });
}
function closeSheet() { dialog = ""; $("#ruta").hidden = true; $("#ruta").replaceChildren(); }
const title = (text) => el("h2", {}, text);

const rulesText = (data) => data.rules || R.CLASSIC;
const rank = (points) => t(`rank_name_${RANKS.filter((r) => points >= r).length}`);
const rankLine = (points) => t("board_rank_points", rank(points), points);

function openingName(o) {
  if (o.startsWith("soosorv")) return t("opening_soosorv", o.endsWith("8") ? 8 : 4);
  if (o.startsWith("taraguchi")) return t("opening_taraguchi", o.endsWith("10") ? 10 : 5);
  return BOARD_ONLY[o] ? t(BOARD_ONLY[o]) : t(`opening_${o}`);
}
function rulesSummary(r) {
  return join(
    r.size ? t("rules_board_fixed", `${r.size}×${r.size}`) : t("rules_board_inf"),
    t(r.renju ? "rules_renju_short" : r.exact ? "rules_long_exact" : "rules_long_any"),
    r.opening === "free" ? "" : t("rules_opening_is", openingName(r.opening)),
  );
}

// ---------- Inbjudan ----------

/** Startas av sidan. `page`: { lang, code, files, base }. */
export async function start(page) {
  ({ lang, code, files } = page);
  id = `INV-${code}`;
  texts ||= await fetch(files[`${lang}.json`]).then((r) => { if (!r.ok) throw new Error("texter"); return r.json(); });
  uid = await server.connect();
  const [data, me] = await Promise.all([server.read(`games/${id}`), server.read(`users/${uid}`)]);
  profile = me?.displayName ? me : null;
  const rules = data && R.decodeRules(rulesText(data));
  if (rules && data.player2 === uid) return play();
  if (!rules || data.status !== "waiting" || data.player2) return gone();
  host = (await server.read(`users/${data.player1}`)) || {};
  invited(data, rules);
}

function gone() {
  sheet("gone", title(t("invite_gone")), para(t("w_gone")), button(t("w_computer"), () => { location.href = lang === "sv" ? "/sv/luffarschack/" : "/gomoku/"; }), button(t("close"), closeSheet, "lank"));
}

function invited(data, rules) {
  const name = host.displayName || data.player1Name || t("opponent_default");
  const input = el("input", { id: "namn", maxLength: 20, value: profile?.displayName || "", autocomplete: "nickname", enterKeyHint: "go", spellcheck: false });
  const error = el("p", { className: "fel", role: "alert" });
  const go = button(t("btn_play_now"), () => form.requestSubmit());
  const form = el("form", { noValidate: true }, el("label", { htmlFor: "namn" }, t("profile_hint")), input, error, go);
  form.onsubmit = async (e) => {
    e.preventDefault();
    const mine = input.value.trim();
    if (!mine) { error.textContent = t("profile_error_empty"); return input.focus(); }
    if (!isClean(mine)) { error.textContent = t("profile_error_profanity"); return input.focus(); }
    error.textContent = "";
    go.disabled = true; go.firstChild.textContent = t("loading");
    try {
      if (mine !== profile?.displayName) await server.saveProfile(uid, mine, !profile);
      await server.call("joinTable", { matchId: id });
      await play();
    } catch (err) {
      if (err.reason === "gone" || err.reason === "taken") return gone();
      error.textContent = t("toast_no_connection");
      go.disabled = false; go.firstChild.textContent = t("btn_play_now");
    }
  };
  sheet("invited", title(t("invite_from", name)), para(rankLine(host.points || data.player1Points || 0), "mjuk"),
    para(rulesSummary(rules), "regel"), para(t("invite_pace")), form, button(t("invite_later"), closeSheet, "lank"));
}

// ---------- Partiet ----------

async function play() {
  const saidBefore = saved.get("spela-lank");
  saved.set(`spela-${code}`, "1");
  document.body.classList.add("spelar");
  if (!board) {
    board = await createBoard($("#duk"), ["ask", "bord", "svart", "vit", "svart-ring", "vit-ring"].map((n) => files[`${n}.webp`]), {
      onPick: pick,
      insets: () => ({ top: $("#uppe").offsetHeight + 12, bottom: $("#nere").offsetHeight + 8 + ($("#val").hidden ? 0 : $("#val").offsetHeight + 12) }),
    });
    setBar();
  }
  stop.forEach((s) => s());
  stop = [
    server.listen(`games/${id}`, onMatch, () => { offline = true; render(); }),
    server.listen(`users/${uid}`, (me) => { if (me) { profile = me; render(); } }),
  ];
  let wait;
  stop.push(server.listen(".info/connected", (on) => { clearTimeout(wait); if (on) { offline = false; render(); } else wait = setTimeout(() => { offline = true; render(); }, 4000); }));
  closeSheet();
  if (!saidBefore) {
    saved.set("spela-lank", "1");
    sheet("save", title(t("w_save_title")), para(t("w_save")), button(t("w_ok"), closeSheet));
  }
}

const decode = (data) => {
  const rules = R.decodeRules(rulesText(data)), black = data.black === 2 ? 2 : 1;
  return rules && (data.boardData ? R.decodeState(rules, data.boardData, black) : R.playLog(rules, "", black));
};
const isLeft = () => match.status === "abandoned";
const isOver = () => Boolean(game.end || match.end || match.status === "finished" || isLeft());
const winner = () => game.winner || match.end?.winner || 0;
const turn = () => (isOver() ? null : R.turnOf(game));
const myTurn = () => turn()?.seat === ME;
const colorOf = (seat) => (!game.blackSeat ? 0 : seat === game.blackSeat ? 1 : 2);

function onMatch(data) {
  if (!data || data.player2 !== uid) {
    stop.forEach((s) => s()); stop = [];
    document.body.classList.remove("spelar");
    document.title = t("app_name");
    return gone();
  }
  const next = decode(data);
  if (!next) { offline = true; return match && render(); } // texten går inte att läsa: behåll det vi har
  const old = game;
  match = data; game = next;
  if (!host.displayName || (old && !data.boardData && old.log.length)) server.read(`users/${data.player1}`).then((h) => { if (h) { host = h; render(); } }).catch(() => {});
  if (!old || old.log.length !== game.log.length) { mark = null; mirrored = blockedAt = false; }
  if (old && game.stones.size === old.stones.size + 1) knock();
  if (!isOver()) { // nytt parti eller mitt i ett
    if (seenEnd) { seenEnd = false; if (dialog === "result") closeSheet(); }
    asked = false; before = null;
    if (dialog === "resign" && !myTurn() && !game.log.length) closeSheet();
  }
  render();
}

const points = () => {
  if (match.end) return match.end.points2 || 0;
  return before === null || !profile ? 0 : profile.points - before;
};
const hostName = () => host.displayName || match?.player1Name || t("opponent_default");

function render() {
  if (!match || !game || !board) return;
  const now = turn(), over = isOver();
  if (!over && profile) counted = profile.points; // poängen när partiet tog slut är den vi jämför med
  if (over && before === null && counted !== "") before = counted;

  for (const [seat, box] of [[ME, $("#jag")], [HOST, $("#vannen")]]) {
    const c = colorOf(seat), active = now?.seat === seat;
    box.replaceChildren(...(c ? [piece(c)] : []), el("span", {}, el("b", {}, seat === ME ? t("board_you") : hostName()), el("small", {}, seat === ME ? t("points_short", profile?.points || 0) : t("points_short", host.points || 0))));
    box.classList.toggle("vila", !over && !active);
  }
  const choosing = now && (now.kind.startsWith("CHOOSE") || now.kind === "DECLARE");
  let middle;
  if (over) middle = isLeft() && !match.end && !game.end ? t("result_match_over") : match.end?.how === "resign" ? t("board_resigned") : game.end === "draw" || match.end?.how === "draw" ? t("result_draw") : t("board_five_in_row");
  else middle = myTurn() ? t("board_turn_yours") : choosing ? t("board_choosing_side") : t("waiting");
  if ($("#tur").textContent !== middle) $("#tur").textContent = middle;
  document.title = (myTurn() ? `● ${t("board_turn_yours")} · ` : "") + t("app_name");

  const [hint, hintPiece] = offline ? [t("toast_no_connection"), 0] : mirrored ? [t("open_mirrored"), 0] : blockedAt ? [t("rules_renju_short"), 0] : (!over && openingHint()) || ["", 0];
  $("#lapp").hidden = !hint;
  if (hint) $("#lapp").replaceChildren(...(hintPiece ? [piece(hintPiece)] : []), el("span", {}, hint));

  showChoice(myTurn() && choosing ? now : null);
  const canPlay = myTurn() && !choosing ? now.kind : "";
  board.show({
    size: game.rules.size, stones: game.stones, last: game.last, line: game.line, proposals: game.proposals, canPlay, color: now?.color,
    zone: now?.kind === "STONE" ? now.zone : "ANY",
    forbidden: game.rules.renju && !over && now.color === 1 && now.kind !== "PICK" && (colorOf(ME) === 1 || canPlay) ? forbiddenNow() : [],
  });
  board.setMark(canPlay ? mark : null);
  $("#lagg").disabled = !canPlay || !mark;
  $("#lagg").hidden = over;
  $("#igen").hidden = !over;
  if (over) showResult();
}

let forbiddenFor = null, forbiddenList = [];
function forbiddenNow() {
  if (forbiddenFor !== game) { forbiddenFor = game; forbiddenList = [...renju.forbiddenPoints(game.stones).keys()].map((k) => k.split(",").map(Number)); }
  return forbiddenList;
}

/** Vad öppningen väntar på, som i appen (openingHint i GomokuBoardScreen.kt): [texten, pjäsen som hör till]. */
function openingHint() {
  const q = turn(), mine = q.seat === ME, n = game.stones.size, other = mine ? hostName() : t("board_you"), actor = hostName();
  const lastSeat = game.seats.at(-1), choice = /^[bw]$/.test(game.log.at(-1) || "") && lastSeat === HOST;
  if (choice && !(mine && (q.kind.startsWith("CHOOSE") || q.kind === "DECLARE"))) {
    if (swapped()) return [t("open_swapped", hostName()), colorOf(ME)];
    if (!["free", "pro", "pro2", "taraguchi", "taraguchi10"].includes(game.rules.opening) && n !== 4) return [t("open_your_pieces"), colorOf(ME)];
  }
  if (!q.opening) return null;
  const black = game.blackSeat;
  const offers = q.count < 2 || !black ? "" : black === ME ? t("open_offers_later_you", q.count) : t("open_offers_later_they", hostName(), q.count);
  switch (q.kind) {
    case "STONE":
      if (q.zone === "CENTER") return [t("open_center"), q.color];
      if (q.zone === "NEAR") return [t("open_near"), q.color];
      if (q.zone === "OUTSIDE") return [t("open_outside"), q.color];
      if (q.zone !== "ANY") return [t(game.rules.opening === "pro2" ? "open_inside" : "open_square"), q.color];
      if (n < 3) return [mine ? t("open_three_you", other) : t("open_three_they", actor), q.color];
      if (game.rules.renju) return [join(t("open_fourth"), offers), q.color];
      return [mine ? t("open_add_you", other) : t("open_add_they", actor), q.color];
    case "PROPOSE": return [join(mine ? t("open_propose_you", other, q.count) : t("open_propose_they", actor, q.count), q.count > 2 && t("open_propose_left", q.count - game.proposals.length)), q.color];
    case "PICK": return [mine ? t("open_pick_you") : t("open_pick_they", actor), q.color];
    case "DECLARE": return mine ? null : [t("open_declare_they", actor), 0];
    default: return mine ? null : [t(colorOf(q.seat) ? "open_swap_they" : "open_side_they", actor), 0];
  }
}

/** Bytte det senaste färgvalet en färg som redan var bestämd? */
function swapped() {
  const earlier = R.playLog(game.rules, game.log.slice(0, -1).join(";"), match.black === 2 ? 2 : 1);
  return Boolean(earlier?.blackSeat) && earlier.blackSeat !== game.blackSeat;
}

let shownChoice = "";
function showChoice(q) {
  const box = $("#val"), key = q ? `${game.log.join(";")}|${q.kind}` : "";
  if (key === shownChoice) return;
  shownChoice = key;
  box.hidden = !q;
  requestAnimationFrame(() => board.resettle());
  if (!q) return box.replaceChildren();
  const option = (content, label, action) => el("button", { type: "button", className: "sida", onclick: () => act(action) }, el("span", { className: "stor" }, content), label);
  if (q.kind === "DECLARE") {
    return box.replaceChildren(title(t("open_declare_title")), para(t("open_declare_text"), "mjuk"),
      el("div", { className: "antal" }, ...Array.from({ length: q.count }, (_, i) => option(`${i + 1}`, "", `=${i + 1}`))));
  }
  const own = colorOf(ME), n = game.stones.size;
  box.replaceChildren(
    title(own ? t("open_swap_title") : t(n === 3 ? "open_three_placed" : "open_two_added", hostName())),
    para(join(t("open_next_stone", t(q.color === 1 ? "piece_black" : "piece_white")),
      q.kind === "CHOOSE_OR_ADD" ? t("open_can_add", hostName()) : q.kind === "CHOOSE_OR_OFFER" ? t("open_can_offer", q.count) : q.count > 1 && t("open_offers_ahead", q.count)), "mjuk"),
    el("div", { className: "sidor" },
      ...(own === 2 ? [2, 1] : [1, 2]).map((c) => option(piece(c), own ? t(c === own ? "open_keep" : "open_swap") : t(c === 1 ? "take_black" : "take_white"), c === 1 ? "b" : "w")),
      q.kind === "CHOOSE_OR_ADD" && option("+2", t("open_add_two"), "+"),
      q.kind === "CHOOSE_OR_OFFER" && option(`${q.count}`, t("open_offer"), "+")),
  );
}

// ---------- Draget ----------

const SIGN = { STONE: "", PROPOSE: "?", PICK: "!" };
const actionAt = ([x, y]) => `${SIGN[turn().kind]}${x},${y}`;

function pick(x, y, onlyMove = false) {
  if (!match || !myTurn() || !(turn().kind in SIGN)) return;
  const kind = turn().kind, same = mark && mark[0] === x && mark[1] === y;
  if (same && !onlyMove) return place();
  mirrored = blockedAt = false;
  if (R.isLegal(game, R.decodeAction(actionAt([x, y])))) mark = [x, y];
  else {
    mark = onlyMove ? [x, y] : null;
    const free = !game.stones.has(`${x},${y}`) && !game.proposals.some((p) => p[0] === x && p[1] === y);
    if (free && game.rules.renju && turn().color === 1 && kind !== "PICK" && renju.forbidden(game.stones, x, y)) blockedAt = true;
    else if (free && kind === "PROPOSE") mirrored = true;
  }
  render();
}
function place() {
  if (mark && myTurn() && turn().kind in SIGN) act(actionAt(mark));
}

/** Gör handlingen och skickar läget. Databasen säger ifrån om det inte var min tur. */
function act(text) {
  const next = R.playLog(game.rules, [...game.log, text].join(";"), match.black === 2 ? 2 : 1);
  if (!myTurn() || !next) return;
  mark = null;
  server.write(`games/${id}/boardData`, R.encodeState(next)).catch(() => { offline = true; render(); });
  if (!next.end && R.turnOf(next).seat === HOST) server.notify("turn_notifications", match.player1, id);
}

const sounds = [];
function knock() {
  if (saved.get("spela-ljud") === "av") return;
  const n = 1 + Math.floor(Math.random() * 3);
  sounds[n] ||= new Audio(files[`sten${n}.mp3`]);
  sounds[n].currentTime = 0;
  sounds[n].play().catch(() => {});
}

// ---------- Resultatet, revanschen och menyn ----------

function showResult(force = false) {
  const first = !seenEnd;
  seenEnd = true;
  if (first && game.line && !force) return void setTimeout(() => seenEnd && !dialog && showResult(true), 1100);
  if (!first && !force && dialog !== "result") return;
  if (first && dialog) closeSheet();
  const left = isLeft(), done = game.end || match.end, won = winner() === ME, draw = done && !winner();
  const wants = match.rematchP1 === true, mine = asked || match.rematchP2 === true, change = done || left ? points() : 0;
  const again = button(mine ? t("waiting") : t("board_rematch"), rematch);
  again.disabled = mine;
  sheet("result",
    title(!done ? t("result_match_over") : draw ? t("result_draw") : won ? t("result_you_won") : t("result_opponent_won", hostName())),
    match.end?.how === "resign" ? para(won ? t("result_resigned", hostName()) : t("result_you_resigned"), "mjuk") : !done && resigned ? para(t("result_you_resigned"), "mjuk") : null,
    draw && para(t(game.rules.size && game.stones.size < game.rules.size ** 2 ? "result_draw_renju" : "result_draw_text"), "mjuk"),
    change ? para(t("result_points_change", `${change > 0 ? "+" : "−"}${Math.abs(change)}`), "poang") : null,
    profile && para(rankLine(profile.points || 0), "regel"),
    left ? !resigned && para(t("err_left"), "fel") : wants && !mine ? para(t("rematch_requested", hostName()), "regel") : mine && !wants ? para(t("waiting_for_rematch", hostName()), "mjuk") : null,
    !left && again,
    /Android/i.test(navigator.userAgent) && el("a", { className: "knapp", href: `https://play.google.com/store/apps/details?id=com.klokr.femirad&hl=${lang}` }, el("b", {}, t("w_get"))),
    button(t("close"), closeSheet, "lank"));
}

async function rematch() {
  asked = true;
  showResult(true);
  // Börjar motspelaren nästa parti, kanske med appen i bakgrunden: säg till. I renju byter vi färg.
  const starter = game.rules.renju ? 3 - (match.black === 2 ? 2 : 1) : HOST;
  if (match.rematchP1 === true && starter === HOST) server.notify("accepted_notifications", match.player1, id);
  try {
    if (!match.rules) return await server.write(`games/${id}/rematchP2`, true);
    for (let tries = 6; ; tries--) { // servern svarar not_over tills den har prövat det sista draget
      try { return await server.call("requestRematch", { matchId: id }); }
      catch (e) { if (e.reason !== "not_over" || !tries) throw e; await new Promise((ok) => setTimeout(ok, 1500)); }
    }
  } catch {
    asked = false;
    if (dialog === "result") { showResult(true); $("#ruta .ark").insertBefore(para(t("toast_no_connection"), "fel"), $("#ruta .knapp")); }
  }
}

/** Knapp som arbetar: låst medan servern svarar, och felet visas i rutan. */
function working(text, error, work) {
  const b = button(text, async () => {
    b.disabled = true;
    try { await work(b); } catch { b.disabled = false; $("#ruta .fel")?.remove(); b.before(para(t(error), "fel")); }
  });
  return b;
}

function menu() {
  const sound = button("", () => { saved.set("spela-ljud", saved.get("spela-ljud") === "av" ? "på" : "av"); label(); }, "lank");
  const label = () => { const on = saved.get("spela-ljud") !== "av"; sound.textContent = `${t("look_sound_short")}: ${t(on ? "w_on" : "w_off")}`; sound.ariaPressed = String(on); };
  label();
  const report = button(t("report_name_button"), async () => { report.disabled = true; try { await server.call("reportUser", { matchId: id }); report.textContent = t("report_name_done"); } catch { report.disabled = false; report.textContent = t("toast_no_connection"); } }, "lank");
  sheet("menu", title(t("board_menu")), para(rulesSummary(game.rules), "regel"), para(t("w_save"), "mjuk"),
    !isOver() && button(t("board_resign"), resign),
    sound, report, button(t("settings_delete_data"), remove, "lank"),
    el("p", { className: "juridik" }, el("a", { href: "/femirad/villkor.html", target: "_blank" }, t("settings_terms")), " ", el("a", { href: "/femirad/integritet.html", target: "_blank" }, t("settings_privacy_policy"))),
    button(t("close"), closeSheet, "lank"));
}
function resign() {
  sheet("resign", title(t("resign_title")), para(t("resign_text"), "mjuk"),
    working(t("board_resign"), "toast_no_connection", async () => { resigned = true; try { await server.call("forfeitMatch", { matchId: id }); } catch (e) { resigned = false; throw e; } if (dialog === "resign") { closeSheet(); render(); } }),
    button(t("close"), closeSheet, "lank"));
}
function remove() {
  sheet("remove", title(t("settings_delete_title")), para(t("settings_delete_text"), "mjuk"),
    working(t("settings_delete_confirm"), "settings_delete_failed", async () => {
      await server.removeAccount();
      try { for (const k of Object.keys(localStorage)) if (k.startsWith("spela-")) localStorage.removeItem(k); } catch { /* privat läge */ }
      location.reload();
    }),
    button(t("close"), closeSheet, "lank"));
}

if (FEMU) window.PROV = { at: (x, y) => board.at(x, y), log: () => game?.log.join(";"), fit: () => board.fit(), dialog: () => dialog };

function setBar() {
  const label = (s, text) => { $(s).querySelector("b").textContent = text; };
  label("#meny", t("board_menu")); label("#hela", t("board_whole")); label("#lagg", t("board_place")); label("#igen", t("board_rematch"));
  $("#duk").ariaLabel = t("rules_board");
  $("#meny").onclick = menu;
  $("#hela").onclick = () => board.fit();
  $("#lagg").onclick = place;
  $("#igen").onclick = () => showResult(true);
  addEventListener("keydown", (e) => { if (e.key === "Escape" && dialog && !["invited", "gone"].includes(dialog)) closeSheet(); });
}
