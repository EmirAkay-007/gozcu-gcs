import assert from "node:assert/strict";
import { test } from "node:test";

import {
  commandLine,
  controls,
  proposalLine,
  threatBadge,
  trackCells,
  trackLabel,
  trackMarks,
} from "../../web/js/gozcu.js";

const value = (value, text = String(value), more = {}) => ({
  value,
  text,
  reason: null,
  age: 0.2,
  stale: false,
  level: null,
  ...more,
});

function heard(state, more = {}) {
  return { heard: true, present: true, fields: { state }, ...more };
}

test("the threat badge says the state, coloured by its meaning", () => {
  assert.deepEqual(threatBadge(heard(value(0, "CLEAR"))), { text: "CLEAR", level: "" });
  assert.deepEqual(threatBadge(heard(value(1, "ADVISORY"))), { text: "ADVISORY", level: "warn" });
  assert.deepEqual(threatBadge(heard(value(2, "AVOID"))), { text: "AVOID", level: "crit" });
  assert.equal(threatBadge(heard(value(3, "CLEAR OF CONFLICT"))).level, "ok");
});

test("without Gözcü, or with an old state, the badge says so", () => {
  assert.deepEqual(threatBadge(null), { text: "NO DATA", level: "" });
  assert.deepEqual(threatBadge(heard(value(2, "AVOID"), { present: false })), {
    text: "GÖZCÜ SILENT",
    level: "crit",
  });
  assert.equal(threatBadge(heard(value(2, "AVOID", { stale: true }))).text, "NO STATUS");
});

function proposal(decision, more = {}) {
  return {
    proposal: value(7),
    manoeuvre: value(1, "CLIMB"),
    decision: value(0, decision),
    reason: value(0, ""),
    time_left: value(4000, "4000", { age: 0.5 }),
    ...more,
  };
}

test("a proposal waiting for the operator counts down", () => {
  assert.deepEqual(proposalLine(proposal("WAITING")), {
    text: "#7 CLIMB: WAITING, 3.5 s left",
    level: "warn",
  });
});

test("a refused proposal says why", () => {
  const refused = proposal("REFUSED", { reason: value(2, "below minimum altitude") });
  assert.equal(proposalLine(refused).text, "#7 CLIMB: REFUSED (below minimum altitude)");
});

test("no proposal, or an old one, shows a dash", () => {
  assert.equal(proposalLine(proposal("WAITING", { proposal: value(0) })).text, "—");
  assert.equal(proposalLine(proposal("WAITING", { proposal: value(7, "7", { stale: true }) })).text, "—");
});

test("a track row shows every value, a dash where one is missing", () => {
  const track = { id: 3, class: "drone", conf: 0.87, az: -4.25, el: 2, rate: 0.4, px: 14, tau: null };
  assert.deepEqual(trackCells(track), ["3", "drone", "87 %", "−4.3/+2.0", "0.4", "14", "—"]);
  const empty = { id: null, class: null, conf: null, az: null, el: null, rate: null, px: null, tau: null };
  assert.deepEqual(trackCells(empty), ["—", "—", "—", "—/—", "—", "—", "—"]);
});

test("τ shows a number when closing, ? when unknown and a dash when not closing", () => {
  const base = { id: 3, class: "drone", conf: 0.9, az: 1, el: 1, rate: 0, px: 9 };
  const row = (tau, tau_state) => trackCells({ ...base, tau, tau_state })[6];
  assert.equal(row(9.14, "closing"), "9.1");
  assert.equal(row(null, "unknown"), "?");
  assert.equal(row(null, "not closing"), "—");
});

function situation({ present = true, command = null, id = 7, decision = "WAITING", left = 4000, running = 1 } = {}) {
  return {
    present,
    command,
    fields: {
      proposal: value(id),
      decision: value(0, decision),
      time_left: value(left, String(left), { age: 0.5 }),
      perception: value(running, running ? "RUNNING" : "PAUSED"),
    },
  };
}

test("commands are open while Gözcü is heard and no other is in flight", () => {
  const free = controls(situation());
  assert.deepEqual(free, {
    modes: true,
    pendingMode: null,
    decide: true,
    decideEnabled: true,
    proposal: 7,
    perception: true,
    perceptionRunning: true,
  });
  const busy = controls(situation({ command: { state: "PENDING", action: "mode", value: 2 } }));
  assert.equal(busy.modes, false);
  assert.equal(busy.pendingMode, 2);
  assert.equal(busy.decide, true); // still shown, but not usable until the answer comes
  assert.equal(busy.decideEnabled, false);
  const silent = controls(situation({ present: false }));
  assert.equal(silent.modes, false);
  assert.equal(silent.decide, false);
});

test("approve and reject go away once there is nothing left to decide", () => {
  assert.equal(controls(situation({ left: 400 })).decide, false); // 0.4 s left, 0.5 s ago
  assert.equal(controls(situation({ decision: "APPROVED" })).decide, false);
  assert.equal(controls(situation({ id: 0 })).decide, false);
});

test("the outcome of a command stays in view for a while", () => {
  const command = (state, detail = null, age = 1) => ({ text: "mode AUTO", state, detail, age });
  assert.deepEqual(commandLine(command("PENDING")), {
    text: "mode AUTO: waiting for Gözcü…",
    level: "",
  });
  assert.deepEqual(commandLine(command("ACCEPTED")), { text: "mode AUTO: accepted", level: "" });
  assert.deepEqual(commandLine(command("DENIED", "switch on INHIBIT")), {
    text: "mode AUTO: refused (switch on INHIBIT)",
    level: "warn",
  });
  assert.equal(commandLine(command("NO ANSWER")).text, "mode AUTO: no answer from Gözcü");
  assert.equal(commandLine(command("ACCEPTED", null, 11)).text, "");
  assert.deepEqual(commandLine(null), { text: "", level: "" });
});

test("a mark says which track it is, and which one the threat is about", () => {
  const track = { id: 3, class: "drone", tau: 9.14 };
  assert.equal(trackLabel(track, true), "TGT 3 drone τ 9.1");
  assert.equal(trackLabel({ id: 5, class: "bird", tau: null }, false), "5 bird");
  assert.equal(trackLabel({ id: 5, class: "bird", tau: null, tau_state: "not closing" }, false), "5 bird");
  assert.equal(trackLabel({ id: 6, class: "drone", tau: null, tau_state: "unknown" }, false), "6 drone τ ?");
});

test("only fresh tracks of a Gözcü that is heard are marked", () => {
  const items = [{ id: 3, class: "drone", az: 4, el: 1, tau: 9 }];
  const gozcu = (more = {}, tracks = {}) => ({
    present: true,
    fields: { state: value(2, "AVOID"), target: value(3) },
    tracks: { items, age: 0.1, stale: false, ...tracks },
    heard: true,
    ...more,
  });
  assert.deepEqual(trackMarks(gozcu()), { tracks: items, target: 3, level: "crit" });
  assert.equal(trackMarks(gozcu({ present: false })), null);
  assert.equal(trackMarks(gozcu({}, { stale: true })), null);
  assert.equal(trackMarks(gozcu({}, { items: [] })), null);
});
