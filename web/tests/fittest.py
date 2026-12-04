"""No Bench tab may scroll - in every combination, not only the ones a
feature's own test happens to set up.

The rule is one of the layout decisions in CLAUDE.md, and each tab was
measured when it changed; but a tab's height depends on things set in other
places - the kind of generator, the band split or the tone, a keyboard
showing, the Photocell on, controllers learned - and nobody measured them
together. A rack of six (cut in P5) with the Photocell on put the Sources tab
18 px over, 74 with a keyboard and a solid, and nothing noticed until a
feature added a line to it.

So, against the ways it fails:

- a tab over in some combination: every tab, on the tone and on the band
  split, with and without the keyboard's sources and the Photocell's, on the
  waveform (and until G2 for each of the four kinds of generator). (Until F4 the Sources tab was swept with
  each family on show, and thirty controllers learned; the tab went with F4
  and the modulation cards, whose editor is held below instead.)
- the rack (F5) over with every effect on and its tallest module open, on
  top of the layered case's extra rows: each module is opened in turn;
- the modulation editor over in the worst case it has: an oscillator on a
  dozen controls, each a row of Where it goes;
- the modulation row (G5a) taking more than the tabs can give: since it runs
  across the window under the screen and the tabs, every case above is
  measured with it in place, and the row is read back as there, under the
  tabs, as cards at 1400x900 and chips at every smaller window. Its null:
  at 1100x860 the same Ink tab with the cards' row in place of the chips
  scrolls, so the fold to chips is what fits it;
- a dealer that measures a section at a width it will not have. It stacks
  every section in the first column to measure them, and with the empty
  columns hidden that column was the whole Bench wide, so everything that
  wraps measured short and the dealer paired sections that could not fit
  together. Each section's measured height is held to its height once dealt.

And the rack's list (the free rack's R4, 3 Dec), the one thing on a tab that
may scroll, inside itself, once the player has grown the rack (CLAUDE.md's
reworded rule), each with its null:

- the tab never scrolls: with sixteen modules the Bench's body does not, and
  the list is the only thing in the tab that does. Null: the list's overflow
  made visible puts the body over;
- nothing else moves: the tabs' rail, the screen, the modulation row, the
  Picture strip, the rack's title and Add, to half a pixel, with today's
  seven, with sixteen, and with sixteen scrolled to the end. Null: the strip
  nudged a pixel is seen to move;
- every module is reachable: each module's line comes whole into the list's
  box when it is scrolled to, and one opened is whole in view. Null: the
  last module's line, the list scrolled to its top, is read as not;
- a rack nobody grew does not scroll: the list's scrollHeight is its
  clientHeight in every case of the sweep above that shows the rack (today's
  seven, every effect on, each open), and for every preset in the bank. Null:
  an eighth module, a second Delay, with every effect on at 960x600 scrolls.
"""
import os, sys
from playwright.sync_api import sync_playwright
import webfonts, playfigs as PF

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1194/chrome-linux/chrome")

fails = []
def check(name, ok, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + name + (("   " + detail) if detail else ""))
    if not ok: fails.append(name)

def null(name, red, detail=""):
    """A check's null: the same comparison fed a value it must reject."""
    check("null: " + name, red, detail)


# The rack's list (R4): sixteen modules, nothing else moving, every module reachable, the bank unscrolled.
SCROLL = """async () => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  setView('bench'); setBenchTab('space'); openFx(null); await wait(150);
  const box = (n) => { const r = n.getBoundingClientRect(); return [r.x, r.y, r.width, r.height].map((v) => Math.round(v * 2) / 2).join(','); };
  const others = () => ({ rail: box(el.benchRail), screen: box(document.getElementById('screenFrame')),
                          row: box(document.getElementById('modRow')), strip: box(document.getElementById('pictureBar')),
                          title: box(document.querySelector('#rackGroup > .menu-title')), add: box(el.rackAdd) });
  const before = others();
  restore({ v: 17, rack: 'pl1 sp1 sp2 eq1 eq2 ph1 ph2 ch1 ch2 dl1 dl2 dl3 rv1 rv2 rv3 rv4' }); setBenchTab('space'); openFx(null); await wait(200);
  const list = el.rackList, body = el.benchBody;
  const scrollers = Array.from(body.querySelectorAll('*')).filter((n) => n.scrollHeight > n.clientHeight + 1
    && /auto|scroll/.test(getComputedStyle(n).overflowY)).map((n) => n.id || n.className);
  const sixteen = { modules: list.querySelectorAll('.fx-module').length, bodyOver: body.scrollHeight - body.clientHeight,
                    listOver: list.scrollHeight - list.clientHeight, scrollers };
  const mid = others();
  list.scrollTop = list.scrollHeight; await wait(60);
  const scrolled = list.scrollTop, end = others();
  const reach = [];
  for (const m of list.querySelectorAll('.fx-module')) {
    m.scrollIntoView({ block: 'nearest' }); await wait(10);
    const L = list.getBoundingClientRect(), r = m.querySelector('.fx-head').getBoundingClientRect();
    reach.push(r.top >= L.top - 0.5 && r.bottom <= L.bottom + 0.5);
  }
  const last = list.lastElementChild;
  // The null: the same reading of the last module's line with the list scrolled back to its top. (A module
  // moved two pixels lower first, by a transform, grew the list's scroll with it and still came whole into view.)
  list.scrollTop = 0; await wait(30);
  const L0 = list.getBoundingClientRect(), r0 = last.querySelector('.fx-head').getBoundingClientRect();
  const reachNull = r0.top >= L0.top - 0.5 && r0.bottom <= L0.bottom + 0.5;
  list.scrollTop = 0; await wait(30);
  openFx('dl3', true); await wait(120);
  const L = list.getBoundingClientRect(), o = rackMade.dl3.root.getBoundingClientRect();
  const openInView = o.top >= L.top - 0.5 && o.bottom <= L.bottom + 0.5 && !rackMade.dl3.root.querySelector('.fx-rest').hidden;
  openFx(null);
  list.style.overflowY = 'visible'; await wait(30);
  const nullOver = body.scrollHeight - body.clientHeight;
  list.style.overflowY = '';
  restore({}); setBenchTab('space'); await wait(120);
  const strip = document.getElementById('pictureBar');
  strip.style.marginTop = '1px'; await wait(30);
  const nudged = others();
  strip.style.marginTop = '';
  // The bank as shipped, each preset's rack unscrolled.
  const over = [];
  let n = 0;
  for (const [, entries] of PRESETS) for (const [name] of entries) {
    applyPreset('b:' + name); setBenchTab('space'); await wait(40); n++;
    if (list.scrollHeight - list.clientHeight > 0) over.push([name, list.scrollHeight - list.clientHeight]);
  }
  // A rack grown by one, every effect on: the list scrolls rather than folding (the null at 960x600).
  restore({}); setBenchTab('space'); await wait(60);
  for (const id of [fxControl('delay', 'mix'), fxControl('chorus', 'mix'), fxControl('phaser', 'mix'), fxControl('eq', 'low'), fxControl('reverb', 'mix')]) setControl(id, 40);
  setEqOn(true);
  rackAdd('delay'); openFx(null); await wait(150);
  const grown = list.scrollHeight - list.clientHeight;
  restore({}); await wait(60);
  return { before, mid, end, scrolled, sixteen, reach, reachNull, openInView, nullOver, nudged, presets: { n, over }, grown };
}"""

SWEEP = """async ([bands]) => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  /* The band split: an input of four lanes, with Picture's Lanes section on
     show - the worst case since P5 cut the rack, whose six lanes it was. */
  if (bands) {
    el.srcMic.click(); await wait(1500);
    el.micBands.click(); await wait(900);
  }
  const lanes = laneCount();
  setView('bench');
  const over = [], cases = [], mismeasured = [];
  let splitRow = null;
  let planeRows = null;
  const rackOpened = [];
  /* The EQ's editor (17 Nov), over the tabs: its body must not scroll, it
     must be inside the window, and its plot must keep a usable size. */
  const eqFit = [];
  const eqFitNow = (label) => {
    const body = document.getElementById('eqBody'), box = el.eqEditor.getBoundingClientRect();
    return { label, open: eqEd.open, over: body.scrollHeight - body.clientHeight, editorOver: el.eqEditor.scrollHeight - el.eqEditor.clientHeight,
             inside: box.bottom <= window.innerHeight + 1 && box.right <= window.innerWidth + 1 && box.top >= 0,
             plot: [Math.round(el.eqPlot.clientWidth), Math.round(el.eqPlot.clientHeight)],
             knobs: el.eqEdKnobs.querySelectorAll('input[type=range]').length };
  };
  const measure = (label) => {
    const views = [];
    for (const [tab] of BENCH_TABS) views.push([tab, null]);
    let last = null;
    for (const [tab, family] of views) {
      setBenchTab(tab);
      /* What the dealer measured each section at, against what it is now -
         straight after the deal, which is what this holds. A section can
         change height afterwards without anything being wrong: the source's
         detail does with the source chosen, and always did, and it has a
         column to itself. Whether any of that puts the tab over is the
         overflow check's question, asked below for every family. */
      if (tab !== last) {
        for (const [group, h] of benchMeasured) {
          if (Math.abs(group.offsetHeight - h) > 1) mismeasured.push([label, tab, group.id || '?', h, group.offsetHeight]);
        }
      }
      last = tab;
      /* The rack's list counts too (R4): it may scroll only once the rack is
         grown, and every case here is a rack nobody grew. */
      const list = tab === 'space' && el.rackList.offsetParent ? el.rackList.scrollHeight - el.rackList.clientHeight : 0;
      const by = Math.max(el.benchBody.scrollHeight - el.benchBody.clientHeight, list);
      const name = family ? tab + ':' + family : tab;
      cases.push(label + '/' + name);
      /* F8 let the drawings off at the compact sizes, parked and 135 px past
         the tab at 960x600; G2 took them, and every case is held now. */
      if (by > 0) over.push([label, name, by]);
    }
  };
  for (const keys of [false, true]) {
    if (keys) { setScreenKeys(true); await wait(100); }
    for (const photoOn of [false, true]) {
      if (photoOn !== photo.on) { el.photoButton.click(); await wait(150); }
      // Each generator kind in turn until G2; the waveform is the one now.
      await wait(120);
      measure([bands ? 'bands' : 'tone', keys ? 'keys' : '', photoOn ? 'photo' : '', 'wave'].filter(Boolean).join('+'));
    }
  }
  /* The rack open with one hand too (17 Nov): every effect on and each
     module opened in turn. Until then only the two hands' case opened them,
     and the Plane open with one hand, which has its Turn and Radial rows
     where two hands have the upper's, stood 44 px over at 960x600 once the
     EQ's line was in, with nothing here to see it. */
  for (const id of [fxControl('delay', 'mix'), fxControl('chorus', 'mix'), fxControl('phaser', 'mix'), fxControl('eq', 'low')]) setControl(id, 40);
  setEqOn(true);
  for (const fx of ['plane', 'eq', 'phaser', 'chorus', 'delay']) {
    openFx(fx, true); await wait(80);
    // The EQ's arrow opens its editor over the tabs (17 Nov): that is what is measured for it.
    if (fx === 'eq') { eqFit.push(eqFitNow((bands ? 'bands' : 'tone') + '+keys+photo+effects')); closeEqEditor(); await wait(40); continue; }
    measure((bands ? 'bands' : 'tone') + '+keys+photo+effects+' + fx);
  }
  /* A module after the Reverb (the free rack's R3): every effect on, the
     Reverb too, the Delay moved below it, its line saying so first, and the
     Delay open with its rest - the rack in another order than today's, which
     must fit wherever today's does. */
  setControl(fxControl('reverb', 'mix'), 15);
  setRack(rackHeld.filter((id) => !id.startsWith('dl')).concat(rackHeld.filter((id) => id.startsWith('dl'))));
  openFx('delay', true); await wait(80);
  const afterReverb = { rack: el.rack.value, said: document.querySelector('[data-fx-sum="delay"]').textContent,
                        open: !document.querySelector('.fx-module[data-fx="delay"] .fx-rest').hidden, case: cases.length };
  measure((bands ? 'bands' : 'tone') + '+keys+photo+effects+afterReverb+delay');
  afterReverb.measured = cases.length - afterReverb.case;
  setRack(rackEntriesOf(RACK_DEFAULT)); setControl(fxControl('reverb', 'mix'), 0);
  openFx(null);
  for (const id of [fxControl('delay', 'mix'), fxControl('chorus', 'mix'), fxControl('phaser', 'mix'), fxControl('eq', 'low')]) setControl(id, 0);
  setEqOn(false);
  /* Two hands, the upper edited and every section its own (G6): the
     header's Editing and a link on every section's title, the Plane's Turn
     the upper's own in the screen's rotation's place, and the clip at the
     radius showing the radius's. (Until G6 B's own plane grew a Layers row
     and a row for B's Turn, and the Delay module a Layers row.) A drawn
     input keeps a split without applying it, so only the tone. */
  if (!bands) {
    setMidiMode('poly');
    el.midiLayers.value = 'split'; el.midiLayers.dispatchEvent(new Event('change')); await wait(120);
    document.getElementById('editHandB').click();
    // Each still linked when its turn comes: the Generator has two pills (18 Nov), and the second, pressed after the first, would link it again.
    document.querySelectorAll('.hand-link[aria-pressed="true"]').forEach((link) => { if (link.getAttribute('aria-pressed') === 'true') link.click(); });
    // Custom's rest, the Plane's tallest (1 Dec: Mirror, Radial, its Radius, Snap, Oversampling and Soft).
    el[fxControl('plane', 'type')].value = 'custom'; el[fxControl('plane', 'type')].dispatchEvent(new Event('change'));
    el[fxControl('plane', 'limit')].value = '1'; el[fxControl('plane', 'limit')].dispatchEvent(new Event('change')); await wait(120);
    planeRows = [el[fxControl('plane', 'turnRow')].hidden, !el.rotateRow.hidden, el[fxControl('plane', 'radiusRow')].hidden,
                 document.getElementById('handsPick').hidden,
                 [...document.querySelectorAll('.hand-link')].filter((link) => link.hidden || link.getAttribute('aria-pressed') !== 'false').length];
    measure('tone+keys+photo+layers+planeB');
    /* Split by notes (16 Nov): the Split row with the end and the count
       beside its menu in Learn's place, the wider of its two ways. */
    el.midiSplitBy.value = 'notes'; el.midiSplitBy.dispatchEvent(new Event('change')); await wait(120);
    measure('tone+keys+photo+layers+planeB+bynotes');
    /* And the Keyboard band's Outline (17 Nov): its two menus on one line in
       the band's left, each as wide as it is on its own so its value reads
       whole - the menus are flex items, and a row too narrow squeezes them
       rather than breaking the line, which would still fit the tab (in the
       first mockup "bass and melody" read "bass and me" at 960x600). The null
       puts the pairing menu in the same row as a third, which must not read
       whole. Until 17 Nov this held the split row's pairing, end and count. */
    setBenchTab('play'); await wait(80);
    const natural = (m) => {
      const c = m.cloneNode(true); c.removeAttribute('id'); c.hidden = false;
      c.style.cssText = 'position:absolute;left:0;top:0;visibility:hidden;flex:none;width:auto;min-width:0;max-width:none';
      m.parentNode.appendChild(c); const w = c.getBoundingClientRect().width; c.remove(); return w;
    };
    const lineOf = (menus) => {
      const row = el.midiDrawRow.getBoundingClientRect(), boxes = menus.map((m) => m.getBoundingClientRect());
      return { shown: menus.every((m) => !m.hidden && m.offsetParent),
               oneLine: Math.max(...boxes.map((b) => b.top)) - Math.min(...boxes.map((b) => b.top)) <= 2,
               inside: boxes.every((b) => b.left >= row.left - 1 && b.right <= row.right + 1),
               whole: menus.every((m, i) => boxes[i].width >= natural(m) - 1),
               widths: boxes.map((b, i) => Math.round(b.width) + '/' + Math.round(natural(menus[i]))) };
    };
    const two = [el.midiDrawCount, el.midiDrawWhich];
    splitRow = lineOf(two);
    const home = el.midiLayerPair.parentNode, after = el.midiLayerPair.nextSibling;
    el.midiDrawRow.appendChild(el.midiLayerPair); await wait(60);
    splitRow.widened = lineOf(two.concat([el.midiLayerPair]));
    home.insertBefore(el.midiLayerPair, after);
    el.midiSplitBy.value = 'key'; el.midiSplitBy.dispatchEvent(new Event('change')); await wait(120);
    /* And the rack (F5) at its tallest: every effect on, so no module is
       folded to its line, and each one opened in turn with its rest showing,
       on top of the layered rows above. Which module was open is read back
       from the page, so a sweep that never opened one cannot pass. */
    // The EQ (17 Nov) among them: on by its gains, and opened with its four knobs under the arrow.
    for (const id of [fxControl('delay', 'mix'), fxControl('chorus', 'mix'), fxControl('phaser', 'mix'), fxControl('eq', 'low')]) setControl(id, 40);
    setEqOn(true);
    for (const fx of ['plane', 'eq', 'phaser', 'chorus', 'delay']) {
      openFx(fx, true); await wait(80);
      if (fx === 'eq') {
        // Its editor, with the two hands' link in its head and the other hand's curve behind.
        if (eqEd.open) rackOpened.push(fx);
        eqFit.push(eqFitNow('tone+keys+photo+layers+planeB+effects'));
        closeEqEditor(); await wait(40);
        continue;
      }
      const rest = document.querySelector('.fx-module[data-fx="' + fx + '"] .fx-rest');
      if (!rest.hidden) rackOpened.push(fx);
      measure('tone+keys+photo+layers+planeB+effects+' + fx);
    }
    openFx(null);
    for (const id of [fxControl('delay', 'mix'), fxControl('chorus', 'mix'), fxControl('phaser', 'mix'), fxControl('eq', 'low')]) setControl(id, 0);
    setEqOn(false);
    document.querySelectorAll('.hand-link[aria-pressed="false"]').forEach((link) => { if (link.getAttribute('aria-pressed') === 'false') link.click(); });
    document.getElementById('editHandA').click(); setMidiMode('dyad');
    el.midiLayers.value = 'off'; el.midiLayers.dispatchEvent(new Event('change')); await wait(120);
  }
  /* The modulation editor (F4), which must not scroll either: LFO 1 on a
     dozen controls, a row each under Where it goes - the column that grows. */
  const dests = Array.from(MOD_DESTS.values()).filter((d) => routingAllowed(MOD_SOURCES.get('lfo1'), d)).slice(0, 12);
  for (const d of dests) addRouting('lfo1', d.id);
  openModCard('lfo1'); await wait(150);
  // The panel cannot be over since the list scrolls inside itself past a
  // dozen; so the list is held too, which a dozen must fit without scrolling.
  const goes = el.srcDetail.querySelector('.src-goes');
  const editor = { rows: el.srcDetail.querySelectorAll('.mod-edit').length,
                   over: el.modEditor.scrollHeight - el.modEditor.clientHeight,
                   list: goes.scrollHeight - goes.clientHeight };
  closeModCard(); state.modRoutings = []; touchRoutings();
  // The row, read back: where it is and what it is showing.
  const rowBox = el.modRow.getBoundingClientRect(), mainBox = document.querySelector('.bench-main').getBoundingClientRect();
  const row = { under: rowBox.top >= mainBox.bottom - 1 && rowBox.top >= el.benchSide.getBoundingClientRect().bottom - 1,
                height: Math.round(rowBox.height), chips: document.body.dataset.chips !== undefined,
                cards: el.modStrip.querySelectorAll('.mod-card').length };
  /* The null: the cards' row in place of the chips. It put Ink over at
     1100x860 before the fold; since 18 Nov Ink has two sections and Play's
     figures take what height there is, so what the row costs is read off
     Play's Amp drawing, which must be the row's height shorter with the
     cards, and the row read back as cards. Only where the row is chips. */
  if (row.chips) {
    setBenchTab('play'); setFigSub('amp'); await wait(120);
    row.ampChips = el.ampPlot.getBoundingClientRect().height;
    delete document.body.dataset.chips; await wait(120);
    row.ampCards = el.ampPlot.getBoundingClientRect().height;
    row.cardsHeight = Math.round(el.modRow.getBoundingClientRect().height);
    document.body.dataset.chips = ''; await wait(80);
  }
  /* The null for the EQ's editor: its plot asked for more height than the
     window has must put its body over, or the check above could not fail. */
  setEqOn(true); openEqEditor(); await wait(80);
  el.eqPlotWrap.style.flex = '0 0 ' + (window.innerHeight) + 'px'; await wait(60);
  const eqNull = eqFitNow('null');
  el.eqPlotWrap.style.flex = ''; closeEqEditor(); setEqOn(false); await wait(40);
  return { over, cases: cases.length, mismeasured, editor, planeRows, lanes, rackOpened, row, splitRow, eqFit, eqNull, afterReverb };
}"""

# The Picture's Advanced (11 Nov): with a split, so what Scan reads and the
# Pictures rows show, and How the picture responds on Custom, so its two
# knobs show - every row it can have at once - inside the window and not
# scrolling. `extra` copies of the response group are put in for the null,
# which must go over.
ADVANCED = r"""async (extra) => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  setMidiMode('poly');
  el.midiLayers.value = 'split'; el.midiLayers.dispatchEvent(new Event('change')); await wait(120);
  el.pictureFeel.value = 'custom'; el.pictureFeel.dispatchEvent(new Event('change'));
  el.pictureSwell.checked = true; el.pictureSwell.dispatchEvent(new Event('change'));
  const group = document.getElementById('responseGroup');
  const copies = [];
  for (let k = 0; k < extra; k++) { const c = group.cloneNode(true); c.removeAttribute('id');
    c.querySelectorAll('[id]').forEach((n) => n.removeAttribute('id')); group.after(c); copies.push(c); }
  // The face's boxes before it opens, to say nothing on it moved (23 Nov).
  const face = () => [el.pictureBar, el.pictureMore, el.traceSheet, el.screenTools, el.benchBody]
    .map((n) => { const r = n.getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map(Math.round).join(','); }).join(' ');
  const before = face();
  setPictureOpen(true); await wait(150);
  const box = el.picturePanel.getBoundingClientRect();
  const link = el.pictureMore.getBoundingClientRect(), bar = el.pictureBar.getBoundingClientRect();
  // And Scan String's two rows (4 Dec), there always.
  const shown = [el.pictureMovesRow, el.scanReadsRow, el.pictureRiseRow, el.pictureFallRow, el.scanStringRow, el.scanPaceRow]
    .map((r) => !r.hidden && !!r.offsetParent);
  /* Anchored to its link (23 Nov, the owner's): its left edge within 3 px of the link's,
     its bottom above the Picture bar - so it never covers the link that closes it. */
  const placed = (b) => ({ inside: b.top >= 0 && b.bottom <= innerHeight + 1 && b.left >= 0 && b.right <= innerWidth + 1,
                           anchored: Math.abs(b.left - link.left) <= 3, above: b.bottom <= bar.top + 0.5 });
  /* Both hands' inks as rows of swatches (23 Nov): every swatch of both inside the
     panel, each row on one line, the second as tall as the first. The null squeezes
     the second row until it wraps. */
  const rowsOf = () => [el.beamInk, el.bInkSwatches].map((g) => {
    const s = Array.from(g.querySelectorAll('.ink-swatch')).map((n) => n.getBoundingClientRect());
    const p = el.picturePanel.getBoundingClientRect();
    return { n: s.length, line: s.every((r) => Math.abs(r.top - s[0].top) < 0.5),
             inside: s.every((r) => r.width > 0 && r.left >= p.left && r.right <= p.right && r.top >= p.top && r.bottom <= p.bottom) };
  });
  const inks = rowsOf();
  el.bInkSwatches.style.maxWidth = '100px'; const inksNull = rowsOf(); el.bInkSwatches.style.maxWidth = '';
  const out = Object.assign(placed(box), { inks, inksNull,
                over: el.picturePanel.scrollHeight - el.picturePanel.clientHeight, shown, moved: face() !== before,
                knobs: [el.pictureRise, el.pictureFall, el.scanString, el.scanPace].every((i) => i.classList.contains('knob-dial')) });
  // The null: the placement it had until 23 Nov, the window's right and above the bar where it fits.
  const z = pageZoom || 1, width = el.picturePanel.offsetWidth, height = el.picturePanel.offsetHeight;
  el.picturePanel.style.left = Math.round(Math.max(16, innerWidth - width - 16)) + 'px';
  el.picturePanel.style.top = Math.round(Math.max(8, Math.min(bar.top - height - 8, innerHeight - height - 8))) + 'px';
  out.old = placed(el.picturePanel.getBoundingClientRect());
  setPictureOpen(false);
  copies.forEach((c) => c.remove());
  return out;
}"""

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME,
                           args=["--autoplay-policy=no-user-gesture-required",
                                 "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"])
    # F8: at the page's own size, and at the plugin's default (1200x680)
    # and minimum (960x600), where the face is compact.
    # Each with Size on Auto, as a new user has it, and the zoom Auto should
    # choose: 100 at the page's size, the plugin's default and the corner
    # where 100 still applies; 90 at the plugin's minimum (the owner's
    # choice, 8 Nov). Read back from the page, so an Auto that chose wrong
    # fails here even where the face happened to fit.
    # The full face at the page's size and at its smallest (1100x860); the
    # compact one at the plugin's default, at its own corner at 100, and at
    # the plugin's minimum, where Auto makes it 90.
    # And since 18 Nov the largest the spec measured Play's figures at, 1660x1050 (play-figures.md).
    SIZES = [(1660, 1050, "auto", 1), (1400, 900, "auto", 1), (1100, 860, "auto", 1), (1200, 680, "auto", 1), (1100, 680, "auto", 1),
             (960, 600, "auto", 0.9)]
    # FIT_SIZES="960x600@0.9,1100x700@1" sweeps others at a Size chosen, for measuring a choice.
    if os.environ.get("FIT_SIZES"):
        SIZES = [(int(a.split("x")[0]), int(a.split("x")[1].split("@")[0]), float(a.split("@")[1]), float(a.split("@")[1]))
                 for a in os.environ["FIT_SIZES"].split(",")]
    zooms = {}
    results = {}
    scrolls = {}
    bad = []
    for w, h, zoom, want_zoom in SIZES:
        ctx = b.new_context(permissions=["microphone"], viewport={"width": w, "height": h})
        webfonts.route(ctx)
        for bands in (False, True):
            p = ctx.new_page()
            p.on("pageerror", lambda e: bad.append("pageerror: " + str(e)))
            p.goto(f"file://{ART}/scope.html"); p.wait_for_timeout(700)
            if p.locator("#helpClose").is_visible(): p.locator("#helpClose").click()
            if zoom != "auto": p.evaluate("(z) => setSize(z)", zoom); p.wait_for_timeout(300)
            zooms[(w, h)] = (p.evaluate("() => pageZoom"), want_zoom)
            results[("bands" if bands else "tone", w, h)] = p.evaluate(SWEEP, [bands])
            p.close()
        p = ctx.new_page()
        p.on("pageerror", lambda e: bad.append("pageerror: " + str(e)))
        p.goto(f"file://{ART}/scope.html"); p.wait_for_timeout(700)
        if p.locator("#helpClose").is_visible(): p.locator("#helpClose").click()
        if zoom != "auto": p.evaluate("(z) => setSize(z)", zoom); p.wait_for_timeout(300)
        scrolls[(w, h)] = p.evaluate(SCROLL)
        # Play's figures (18 Nov, play-figures.md): with one hand and two, each subtab, nothing between the
        # band and the settings row, Play not scrolled and the view inside it, clear of the modulation row and
        # the Picture, every knob and settings row one row, and every drawing 1.5:1 to 7:1 and 120 px tall
        # (the amp's 2:1 or wider). Measured in the webfonts.
        webfonts.settle(p)
        for two in (False, True):
            p.evaluate("(two) => { setView('bench'); setBenchTab('play'); setMidiMode('poly'); if ((midi.layers.mode !== 'off') !== two) el.midiTwoHands.click(); el.vcfType.value = '1'; el.vcfType.dispatchEvent(new Event('change', { bubbles: true })); }", two)
            for sub in ("amp", "filter", "wave"):
                p.evaluate("(s) => setFigSub(s)", sub); p.wait_for_timeout(250)
                m = p.evaluate(PF.MEASURE); j = PF.judge(m)
                check("Play's %s at %dx%d with %s: nothing between the band and the settings row, no scroll, clear of the row and the Picture, "
                      "one row each, %s" % (sub.capitalize(), w, h, "two hands" if two else "one hand", PF.plots_said(m)),
                      j["nothing"] and j["fit"] and j["clear"] and j["one"] and j["wide"],
                      "gap %.1f, scroll %s, view %.1f, rows %s %s" % (m["gapBandToSettings"], m["scroll"], m["viewOver"], m["knobRows"], m["setRows"]))
        if (w, h) == (960, 600):
            m = p.evaluate("() => { const f = document.querySelector('.play-figs'); f.style.minHeight = '2000px'; const m = (" + PF.MEASURE + ")(); f.style.minHeight = ''; return m; }")
            null("Play with a figure area 2000 px tall scrolls (%s px)" % m["scroll"], not PF.judge(m)["fit"])
        p.evaluate("() => { if (midi.layers.mode !== 'off') el.midiTwoHands.click(); setFigSub('amp'); }")
        adv = p.evaluate(ADVANCED, 0)
        check("the Picture's Advanced at %dx%d, split and on Custom - Reads, Pictures, String and Pace, Responds to, Rise, fall and "
              "its two knobs - is inside the window and does not scroll" % (w, h),
              adv["inside"] and adv["over"] <= 1 and adv["shown"] == [True] * 6 and adv["knobs"], str(adv))
        check("both hands' inks at %dx%d are rows of swatches inside the panel, six and seven, each on one line" % (w, h),
              adv["inks"] == [{"n": 6, "line": True, "inside": True}, {"n": 7, "line": True, "inside": True}], str(adv["inks"]))
        null("the second row squeezed to 100 px wraps, and is seen to", not adv["inksNull"][1]["line"], str(adv["inksNull"]))
        check("and it rises from its link (23 Nov): its left edge within 3 px of the link's, its bottom above the Picture bar, "
              "and nothing on the face moved as it opened", adv["anchored"] and adv["above"] and not adv["moved"], str(adv))
        check("null: the placement it had until 23 Nov, at the window's right, is not anchored to the link or not above the bar",
              not (adv["old"]["anchored"] and adv["old"]["above"] and adv["old"]["inside"]), str(adv["old"]))
        if (w, h) == (960, 600):
            crowded = p.evaluate(ADVANCED, 3)
            check("null: three more such groups in it at 960x600 go over", not (crowded["inside"] and crowded["over"] <= 1), str(crowded))
        p.close()
        ctx.close()

    for (name, w, h), r in results.items():
        print("\n--- %s at %dx%d: %d tab-and-state cases ---" % (name, w, h, r["cases"]))
        check("on the %s at %dx%d, no tab scrolls in any of them" % ("band split" if name == "bands" else "tone", w, h),
              # Three tabs since F4 took the Sources tab and its seven families,
              # so the sweep was about fifty cases where it was 180; and one
              # kind since G2 where there were four, so twelve on the band
              # split (four states, three tabs) and 27 on the tone with its
              # layered and rack cases.
              r["over"] == [] and r["cases"] >= (24 if name == "tone" else 12) and r["lanes"] == (4 if name == "bands" else 2),
              "%d lanes; %s" % (r["lanes"], r["over"][:6]))
        want_chips = h < 900 or w < 1100
        check("the modulation row was across the window under the tabs, four %s (%dx%d)" % ("chips" if want_chips else "cards", w, h),
              r["row"]["under"] and r["row"]["cards"] == 4 and r["row"]["chips"] == want_chips
              and (r["row"]["height"] <= 40 if want_chips else r["row"]["height"] >= 70), str(r["row"]))
        if (w, h) == (1100, 860) and name == "tone":
            null("at 1100x860 the cards' row in place of the chips is read as cards and takes its height from Play's figures",
                 r["row"].get("cardsHeight", 0) >= 70 and r["row"].get("ampCards", 999) < r["row"].get("ampChips", 0) - 40, str(r["row"]))
        check("and every section is dealt at the height it was measured at (%dx%d)" % (w, h),
              r["mismeasured"] == [], str(r["mismeasured"][:4]))
        ar = r["afterReverb"]
        check("the rack with the Delay after the Reverb, every effect on and the Delay open, its line saying so, was among them "
              "(%dx%d)" % (w, h), ar["rack"] == "pl1 sp1 eq1 ph1 ch1 rv1 dl1" and ar["open"] and ar["measured"] >= 1
              and ar["said"].startswith("after the reverb: shapes its cloud"), str(ar))
        null("that rack is not today's order (%dx%d)" % (w, h), ar["rack"] != "pl1 sp1 eq1 ph1 ch1 dl1 rv1")
        check("an oscillator on a dozen controls is a dozen rows in its editor, and the editor does not scroll (%dx%d)" % (w, h),
              r["editor"]["rows"] == 12 and r["editor"]["over"] <= 0 and r["editor"]["list"] <= 0, str(r["editor"]))
        if name == "tone":
            check("the layered case had the upper's own Turn in the screen's rotation's place, the Radius row, the header's "
                  "Editing and every section's link showing, each the hand's own (%dx%d)" % (w, h),
                  r["planeRows"] == [False, False, False, False, 0], str(r["planeRows"]))
            sr = r["splitRow"] or {}
            check("the Keyboard band's Outline, its two menus, on one line inside its row, each read whole (%dx%d)" % (w, h),
                  sr.get("shown") and sr.get("oneLine") and sr.get("inside") and sr.get("whole"), str(sr))
            wid = sr.get("widened") or {}
            check("null: the pairing menu beside them, a third, does not read whole (%dx%d)" % (w, h),
                  not (wid.get("oneLine") and wid.get("inside") and wid.get("whole")), str(wid))
            ef = r["eqFit"]
            # Since the band strip (23 Nov) only the chosen band's knobs are in it: the mid's three, chosen as it opens.
            check("the EQ's editor opened from its arrow, with one hand and two, the chosen band's knobs in it (the mid's three, "
                  "23 Nov: only the chosen band's), does not scroll, is inside the window and keeps a plot at least 400 by 200 (%dx%d)" % (w, h),
                  len(ef) == 2 and all(e["open"] and e["over"] <= 0 and e["editorOver"] <= 0 and e["inside"] and e["knobs"] == 3
                                       and e["plot"][0] >= 400 and e["plot"][1] >= 200 for e in ef), str(ef))
            check("null: its plot asked for the window's height puts its body over (%dx%d)" % (w, h), r["eqNull"]["over"] > 0, str(r["eqNull"]))
            check("and on top of it each of the rack's modules was measured open, every effect on (%dx%d)" % (w, h),
                  r["rackOpened"] == ["plane", "eq", "phaser", "chorus", "delay"], str(r["rackOpened"]))

    for (w, h), s in scrolls.items():
        print("\n--- the rack's list at %dx%d (R4) ---" % (w, h))
        check("with sixteen modules the tab does not scroll, and the rack's list is the only thing in it that does (%dx%d)" % (w, h),
              s["sixteen"]["bodyOver"] <= 0 and s["sixteen"]["listOver"] > 0 and s["sixteen"]["scrollers"] == ["rackList"], str(s["sixteen"]))
        null("the list's overflow made visible puts the body over (%dx%d)" % (w, h), s["nullOver"] > 0, str(s["nullOver"]))
        check("the rail, the screen, the modulation row, the Picture strip, the rack's title and Add stand where they stood with seven "
              "modules, with sixteen and with sixteen scrolled to the end (%dx%d)" % (w, h),
              s["before"] == s["mid"] == s["end"] and s["scrolled"] > 0, str((s["before"], s["mid"], s["end"], s["scrolled"])))
        null("the strip nudged a pixel is seen to move (%dx%d)" % (w, h), s["nudged"] != s["before"], str(s["nudged"]))
        check("every module's line comes whole into the list's box when it is scrolled to, and one opened is whole in view (%dx%d)" % (w, h),
              len(s["reach"]) == 16 and all(s["reach"]) and s["openInView"], str((s["reach"], s["openInView"])))
        null("the last module's line, the list at its top, is read as not whole in view (%dx%d)" % (w, h), not s["reachNull"])
        check("every preset in the bank, as shipped, shows its rack unscrolled (%dx%d)" % (w, h),
              s["presets"]["n"] >= 8 and s["presets"]["over"] == [], str(s["presets"]))
        if (w, h) == (960, 600):
            null("an eighth module, a second Delay, with every effect on scrolls the list at 960x600", s["grown"] > 0, str(s["grown"]))

    check("Size chose the zoom it should at each window", all(got == want for got, want in zooms.values()), str(zooms))
    check("no page errors", not bad, "; ".join(bad[:3]))
    b.close()

print()
if fails:
    print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("every tab fits, whatever else is on")
