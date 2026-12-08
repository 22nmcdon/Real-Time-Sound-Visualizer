/* The site's setup codes - `DEFAULTS`, `SETUP_FIELDS`, and the compiled
   core's codec through the page's `makeWasmSetupCodec` - lifted out of
   web/scope.html by name and run in strict mode, as the page's script is,
   through the commands in a file, one result line per command, as setup_cpp
   prints them.

     defaults              the defaults, as JSON
     fields                the table they come from, SETUP_FIELDS, as JSON
     racktypes             RACK_TYPES, as JSON; rackdefault RACK_DEFAULT; bindings RACK_BINDINGS (frozen), facebindings RACK_FACE_BINDINGS (and the fields since)
     destrenames           RACK_DEST_RENAMES; facefields the face's table, FACE_FIELDS
     rack JSON             three lines: the page's pass on it (rackSetupOf), its face (faceSetupOf),
                           and its rack read (rackEntriesOf), as rack_pass_cpp --each writes them
     encode JSON           the code for that snapshot (the page's encodeSetup: one with no
                           version is today's names, through the page's pass), or `throws`
     decode CODE           the setup it reads as, `unreadable`, or `throws`

   Every character past ASCII in a result is written as {u+xxxx}, so a lone
   surrogate reads the same from both sides - and not as \uxxxx, which is how
   JSON.stringify writes one, and would make an escaped half of a pair look
   the same as one written out.
   Usage: node setup_page.mjs <commands>   (SCOPE_PAGE names another copy of the page, WASM_FILE another module) */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
// SCOPE_PAGE names another copy of the page, and WASM_FILE another module,
// for a check that alters one.
const page = fs.readFileSync(process.env.SCOPE_PAGE || path.join(here, "..", "..", "..", "web", "scope.html"), "utf8");

function definition(name) {
  let start = page.indexOf("\nfunction " + name + "(");
  if (start >= 0) return page.slice(start + 1, page.indexOf("\n}\n", start) + 2);
  start = page.indexOf("\nconst " + name + " = ");
  if (start < 0) throw new Error("no definition of " + name + " in scope.html");
  const line = page.slice(start + 1, page.indexOf("\n", start + 1));
  if (/;\s*(\/\/.*)?$/.test(line)) return line + "\n";
  const close = line.endsWith("(() => {") ? "\n})();\n" : line.endsWith("[") ? "\n];\n" : line.endsWith("{") ? "\n};\n" : ";\n";
  return page.slice(start + 1, page.indexOf(close, start) + close.length);
}

/* The codes are made and read by the compiled core's codec (5e), from the
   module the page carries, through the page's own wrapper, as the site makes
   them. Until stage 5's step 6 this runner could run the page's own
   JavaScript codec instead (setup_js.mjs); that went with the page's engine,
   and what it answered is in core/tests/golden/setup.json.gz. The defaults
   and the table of fields are read off the page as the page evaluates them,
   which is the face's own data, and what write_schema.py writes out. */
const LIFTED = ["RACK_TYPES", "RACK_DEFAULT", "RACK_BINDINGS", "RACK_BINDINGS_SINCE", "RACK_FACE_BINDINGS", "RACK_DEST_RENAMES", "RACK_DEST_SINCE", "RACK_DEST_FACE_ALL", "rackOwn", "RACK_CODES", "RACK_ORDER_CODES",
                "rackIdOk", "rackEntriesOf", "rackKeyOf", "rackRenameDests", "rackRenameMorph", "RACK_MORPH_RENAMES", "rackSetupOf",
                "rackRenameTexts", "rackReordered", "RACK_FACE_NAMES", "RACK_DEST_FACE", "rackNumberOf", "rackIsFirst", "faceSetupOf",
                "RISING", "LAG_MIX_DEFAULT", "TIMEBASE_DEFAULT", "DRAWBAR_DEFAULT", "FULL_SCALE_DB", "STAGE_DEFAULT", "FACE_FIELDS",
                "SETUP_FIELDS", "FX_ORDERS", "tableDefaults", "DEFAULTS", "FACE_DEFAULTS",
                "SETUP_VERSION", "encodeSetupHere", "SETUP_AHEAD_OF_CORE", "makeWasmSetupCodec", "encodeSetup"];
const WASM_BYTES = process.env.WASM_FILE ? new Uint8Array(fs.readFileSync(process.env.WASM_FILE)) : (() => {
  const at = page.indexOf("/* WASM_CORE_BEGIN */\"");
  return Uint8Array.from(Buffer.from(page.slice(at + 22, page.indexOf("\"/* WASM_CORE_END */", at)), "base64"));
})();
const s = new Function("WASM_BYTES", '"use strict";\n' + LIFTED.map(definition).join("\n")
                       + "\nconst setupCodec = makeWasmSetupCodec(new WebAssembly.Module(WASM_BYTES));"
                       + " return { SETUP_FIELDS, DEFAULTS, FACE_FIELDS, RACK_TYPES, RACK_DEFAULT, RACK_BINDINGS, RACK_FACE_BINDINGS, RACK_DEST_RENAMES, RACK_DEST_SINCE,"
                       + " rackSetupOf, faceSetupOf, rackEntriesOf, rackReordered, encodeSetup, decodeSetup: setupCodec.decode };")(WASM_BYTES);
const ascii = (text) => text.replace(/[^\x00-\x7f]/g, (c) => "{u+" + c.charCodeAt(0).toString(16).padStart(4, "0") + "}");

const out = [];
for (const line of fs.readFileSync(process.argv[2], "utf8").split("\n")) {
  if (!line) continue;
  const space = line.indexOf(" ");
  const cmd = space < 0 ? line : line.slice(0, space), rest = space < 0 ? "" : line.slice(space + 1);
  if (cmd === "defaults") out.push(ascii(JSON.stringify(s.DEFAULTS)));
  else if (cmd === "fields") out.push(ascii(JSON.stringify(s.SETUP_FIELDS)));
  // The rack's tables (free-rack R1): its types, its default and today's fields' binding to its instances.
  else if (cmd === "racktypes") out.push(ascii(JSON.stringify(s.RACK_TYPES)));
  else if (cmd === "rackdefault") out.push(ascii(JSON.stringify(s.RACK_DEFAULT)));
  else if (cmd === "bindings") out.push(ascii(JSON.stringify(s.RACK_BINDINGS)));
  else if (cmd === "facebindings") out.push(ascii(JSON.stringify(s.RACK_FACE_BINDINGS)));
  else if (cmd === "destrenames") out.push(ascii(JSON.stringify(s.RACK_DEST_RENAMES)));
  // And the destinations born after 17 (8 Dec, the Rotary's), held to the core's kRackDestSince.
  else if (cmd === "destsince") out.push(ascii(JSON.stringify(s.RACK_DEST_SINCE)));
  else if (cmd === "facefields") out.push(ascii(JSON.stringify(s.FACE_FIELDS)));
  /* The page's own pass and binding (the page's batch of R1), for core_tests.py
     to hold to the core's migrateRack16, faceSetupOf and rackEntries: a setup's
     JSON in, three lines out, as rack_pass_cpp --each writes them. */
  else if (cmd === "rack") {
    const setup = JSON.parse(rest);
    out.push(ascii(JSON.stringify(s.rackSetupOf(setup))));
    out.push(ascii(JSON.stringify(s.faceSetupOf(setup))));
    out.push(ascii(JSON.stringify(setup !== null && typeof setup === "object" && !Array.isArray(setup) ? s.rackEntriesOf(setup.rack).join(" ") : "")));
  }
  else if (cmd === "encode") {
    try { out.push("code " + s.encodeSetup(JSON.parse(rest))); } catch (error) { out.push("throws"); }
  } else if (cmd === "decode") {
    try {
      const setup = s.decodeSetup(rest);
      out.push(setup === null ? "unreadable" : "read " + ascii(JSON.stringify(setup)));
    } catch (error) { out.push("throws"); }
  } else throw new Error("unknown command " + cmd);
}
process.stdout.write(out.join("\n") + "\n");
