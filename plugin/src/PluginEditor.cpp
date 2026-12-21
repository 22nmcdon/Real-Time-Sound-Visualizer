#include "PluginEditor.h"

#include <cstdio>
#include <cstdlib>
#include <cstring>

#include "BinaryData.h"

namespace {
/* WebView2 on Windows, and the platform's own web view elsewhere. WebView2
   was asked for on every platform until G5b. The component never minded -
   macOS and Linux build their own whatever is asked - but areOptionsSupported
   does: on both it says yes only to the default, so from the day the editor
   began asking it (6439001, the "no web view" message) every Mac and Linux
   face was that message instead of the page. Found when the shell test first
   opened the face under a virtual display, to right-click a knob in it. */
constexpr auto kBackend =
#if JUCE_WINDOWS
    juce::WebBrowserComponent::Options::Backend::webview2;
#else
    juce::WebBrowserComponent::Options::Backend::defaultBackend;
#endif

juce::WebBrowserComponent::Options browserOptions(std::function<std::optional<juce::WebBrowserComponent::Resource>(const juce::String&)> provider,
                                                  ScopeProcessor& owner) {
  return juce::WebBrowserComponent::Options{}
      .withBackend(kBackend)
      .withWinWebView2Options(juce::WebBrowserComponent::Options::WinWebView2{}
                                  .withUserDataFolder(juce::File::getSpecialLocation(juce::File::tempDirectory)))
      .withNativeIntegrationEnabled()
      // What the page will ask first once it knows it is hosted: where it is.
      .withNativeFunction("scopeHost", [&owner](const juce::Array<juce::var>&, auto complete) {
        auto* info = new juce::DynamicObject();
        info->setProperty("host", "plugin");
        info->setProperty("rate", owner.sampleRateNow());
        info->setProperty("pictureFrames", static_cast<int>(ScopeProcessor::kPictureFrames));
        // Named here rather than assumed by the page: JUCE's resource root is
        // a different scheme on each platform.
        info->setProperty("pictureUrl", juce::WebBrowserComponent::getResourceProviderRoot() + "picture.bin");
        info->setProperty("lfosUrl", juce::WebBrowserComponent::getResourceProviderRoot() + "lfos.bin");
        // The picture's grid and the fade's gains (5b's second half), what the face reads in place of its own.
        info->setProperty("gridUrl", juce::WebBrowserComponent::getResourceProviderRoot() + "grid.bin");
        info->setProperty("fadeUrl", juce::WebBrowserComponent::getResourceProviderRoot() + "fade.txt");
        // The painting (step 2): its strokes since a count, paint/COUNT.bin, and its map, for the face to paint.
        info->setProperty("paintUrl", juce::WebBrowserComponent::getResourceProviderRoot() + "paint/");
        info->setProperty("paintMapUrl", juce::WebBrowserComponent::getResourceProviderRoot() + "paintmap.bin");
        complete(juce::var(info));
      })
      /* The page as the plugin's face: a slider moved, a setup loaded, a
         menu, a switch, a button, the routings, and the plugin's state for
         the page to show. */
      .withNativeFunction("scopeSlider", [&owner](const juce::Array<juce::var>& args, auto complete) {
        if (args.size() >= 2)
          owner.pageSlider(args[0].toString().toStdString(), scope::toU16(args[1].toString().toStdString()));
        complete(juce::var());
      })
      // A change gesture on a host parameter's slider, begun (true) or ended (false): pageGesture.
      .withNativeFunction("scopeGesture", [&owner](const juce::Array<juce::var>& args, auto complete) {
        if (args.size() >= 2) owner.pageGesture(args[0].toString().toStdString(), static_cast<bool>(args[1]));
        complete(juce::var());
      })
      // The code, and the page's preset menu as it landed, for the program's number (G8).
      .withNativeFunction("scopeSetup", [&owner](const juce::Array<juce::var>& args, auto complete) {
        const auto code = args.isEmpty() ? std::string() : args[0].toString().toStdString();
        const auto chosen = args.size() > 1 ? args[1].toString().toStdString() : std::string();
        complete(juce::var(owner.pageSetup(code, chosen)));
      })
      // A menu's value or a text box's as text, a switch's as true or false.
      .withNativeFunction("scopeControl", [&owner](const juce::Array<juce::var>& args, auto complete) {
        if (args.size() >= 2) {
          const auto id = args[0].toString().toStdString();
          if (args[1].isBool()) owner.pageControl(id, scope::Json::boolean(static_cast<bool>(args[1])));
          else owner.pageControl(id, scope::Json::string(scope::utf8To16(args[1].toString().toStdString())));
        }
        complete(juce::var());
      })
      .withNativeFunction("scopeClick", [&owner](const juce::Array<juce::var>& args, auto complete) {
        if (!args.isEmpty()) owner.pageClick(args[0].toString().toStdString());
        complete(juce::var());
      })
      .withNativeFunction("scopeFade", [&owner](const juce::Array<juce::var>& args, auto complete) {
        owner.pageFade(args.isEmpty() ? std::string() : args[0].toString().toStdString());
        complete(juce::var());
      })
      .withNativeFunction("scopeRoutings", [&owner](const juce::Array<juce::var>& args, auto complete) {
        owner.pageRoutings(args.isEmpty() ? std::string() : args[0].toString().toStdString());
        complete(juce::var());
      })
      .withNativeFunction("scopeState", [&owner](const juce::Array<juce::var>&, auto complete) {
        const auto state = owner.pageState();
        auto* out = new juce::DynamicObject();
        out->setProperty("version", state.version);
        out->setProperty("loads", state.loads);
        out->setProperty("moved", juce::String(state.moved));
        out->setProperty("code", juce::String(state.code));
        // A project from a newer plugin, not played (A3): its setup version, or nought.
        out->setProperty("refused", state.refused);
        complete(juce::var(out));
      })
      .withNativeFunction("scopeReport", [&owner](const juce::Array<juce::var>& args, auto complete) {
        const auto json = args.isEmpty() ? juce::String() : juce::JSON::toString(args[0], true);
        owner.setPictureReport(json);
        if (std::getenv("SCOPE_REPORT") != nullptr) std::fprintf(stderr, "scope report %s\n", json.toRawUTF8());
        complete(juce::var());
      })
      .withResourceProvider(std::move(provider));
}

const std::string& servedPage() {
  static const std::string page = asciiPage(BinaryData::scope_html, static_cast<std::size_t>(BinaryData::scope_htmlSize));
  return page;
}

juce::WebBrowserComponent::Resource bytes(const void* data, std::size_t size, const char* mime) {
  juce::WebBrowserComponent::Resource out;
  out.data.resize(size);
  std::memcpy(out.data.data(), data, size);
  out.mimeType = mime;
  return out;
}
}  // namespace

ScopeEditor::ScopeEditor(ScopeProcessor& owner)
    : AudioProcessorEditor(owner),
      processor_(owner),
      browser_(browserOptions([this](const juce::String& path) { return scopeResource(path, processor_); }, owner)) {
  /* Without a web view there is no face: Windows without the WebView2
     runtime, a Linux without WebKitGTK. It used to be a blank window; it says
     so now, and that the sound and the host's parameters go on working. */
  const bool supported = juce::WebBrowserComponent::areOptionsSupported(
      browserOptions([](const juce::String&) { return std::optional<juce::WebBrowserComponent::Resource> {}; }, owner));
  face_ = supported;
  if (supported) {
    addAndMakeVisible(browser_);
  } else {
    missing_.setText("The plugin's face is a web page, and this computer has no web view for it to open in"
                     " (on Windows, Microsoft's WebView2 runtime). The instrument still plays, and the host's"
                     " parameters and presets still work.", juce::dontSendNotification);
    missing_.setJustificationType(juce::Justification::centred);
    addAndMakeVisible(missing_);
  }
  /* Where it was left, or a size inside a 1366x768 laptop's screen with a
     host's frame round it - read before anything can resize the editor.
     It used to be read after setResizeLimits, which in JUCE ends with
     setBoundsConstrained(getBounds()): the editor, still 0x0, was clamped up
     to the 960x600 minimum, resized() stored that over the remembered size,
     and the face opened at 960x600 every time, whatever it had been left at
     and whatever the default said. */
  const auto [w, h] = owner.windowSize();
  setSize(w, h);
  setResizable(true, true);
  setResizeLimits(960, 600, 2560, 1600);
  if (supported) browser_.goToURL(juce::WebBrowserComponent::getResourceProviderRoot());
}

#if JUCE_MAC && JUCE_DEBUG
// In MacInspect.mm, compiled on Apple only: marks every WKWebView under the view given.
bool scopeMarkWebViewsInspectable(void* nsView);

void ScopeEditor::parentHierarchyChanged() {
  AudioProcessorEditor::parentHierarchyChanged();
  if (face_ && !inspectable_) makeInspectable(10);
}

/* Debug only, because an inspectable web view in a build handed to anyone
   lets any Safari on the machine read and drive the page - and because
   JUCE 8.0.15 turns on WebKit's developer extras in Debug only, so the two
   ways in arrive together. Since macOS 13.3 (the deployment target) a web
   view is invisible to Safari's Develop menu unless its app says otherwise;
   JUCE does not, and gives no handle to its WKWebView, so it is found under
   the editor's own native view. */
void ScopeEditor::makeInspectable(int triesLeft) {
  if (auto* peer = getPeer()) inspectable_ = scopeMarkWebViewsInspectable(peer->getNativeHandle());
  if (inspectable_ || triesLeft <= 0) return;
  juce::Timer::callAfterDelay(200, [safe = juce::Component::SafePointer<ScopeEditor>(this), triesLeft] {
    if (safe != nullptr) safe->makeInspectable(triesLeft - 1);
  });
}
#endif

void ScopeEditor::resized() {
  browser_.setBounds(getLocalBounds());
  missing_.setBounds(getLocalBounds().reduced(40));
  processor_.setWindowSize(getWidth(), getHeight());
}

std::optional<juce::WebBrowserComponent::Resource> scopeResource(const juce::String& path, const ScopeProcessor& processor) {
  if (path == "/" || path == "/index.html" || path == "/scope.html") {
    /* As ASCII, and with the charset said in the type as well. Served
       through WebKitGTK's custom scheme the page was read as Latin-1 whatever
       its meta or the Content-Type said - the markup survived, being ASCII
       with entities, and the forty-odd characters in the script's strings
       came out as two or three characters of rubbish each: a middle dot as
       "A-circumflex, middle dot". A page with nothing past ASCII in it cannot
       be decoded wrongly by anyone. */
    const auto& page = servedPage();
    return bytes(page.data(), page.size(), "text/html; charset=utf-8");
  }
  // The picture: the last frames played, as little-endian float32, its lanes
  // interleaved - left and right, or the band split's four - fetched by the
  // page each frame it draws, which reads the lane count off the length.
  if (path == "/picture.bin") {
    const auto frames = processor.pictureServed();
    return bytes(frames.data(), frames.size() * sizeof(float), "application/octet-stream");
  }
  /* The two oscillators as they stood at the picture's newest frame, as six
     little-endian float64s - each one's phase, held value and value - which
     the page fetches after the picture and makes its own, so the picture's
     destinations move with the oscillators that move the sound. Apart from
     the picture so that its length goes on saying how many lanes it has.

     Then, since 12 Nov, four more: the envelope's level, whether it is gated,
     its stage and its velocity, for the Envelope card's dot, which had never
     moved in the plugin. After the oscillators rather than a resource of
     their own, so the dot costs the page no second fetch a frame: it comes
     at the rate the oscillators already do, once a picture. The name stays,
     being what the page and the host's tests already ask for.

     Then, since 5b, the instrument's clock and limiter (twelve, as
     Instrument::clockServed has them) and what the face shows of its
     picture (Instrument::faceServed: the meter, the photocell, the stage,
     the picture's sources, the screen's offsets, the figures), in the order
     the site's brain_readings carries them after its own, so the plugin's
     face reads its panels, its verdict and its screen from the instrument as
     the site's does, and steps nothing of its own. */
  if (path == "/lfos.bin") {
    const auto lfos = processor.lfosServed();
    const auto env = processor.envelopeServed();
    const auto clock = processor.clockServed();
    const auto face = processor.faceServed();
    const auto places = processor.envelopePlaces();
    const auto levels = processor.lfoLevels();
    const auto struck = processor.envelopeStruck();
    const auto budget = processor.budgetServed();
    const auto rotors = processor.rotorsServed();
    std::array<double, 10 + scope::Instrument::kClockServed + scope::Instrument::kFaceServed + 5 + scope::Instrument::kLfoLevels + 2
                       + scope::Instrument::kBudgetServed + scope::Instrument::kRotorsServed> out {};
    std::copy(lfos.begin(), lfos.end(), out.begin());
    std::copy(env.begin(), env.end(), out.begin() + 6);
    std::copy(clock.begin(), clock.end(), out.begin() + 10);
    std::copy(face.begin(), face.end(), out.begin() + 10 + static_cast<std::ptrdiff_t>(clock.size()));
    // Last, the drawn envelopes' places (18 Nov), so nothing before them moves.
    std::copy(places.begin(), places.end(), out.begin() + 10 + static_cast<std::ptrdiff_t>(clock.size() + face.size()));
    // And after them each LFO's drawn levels this pass (19 Nov), for the editor's random points.
    std::copy(levels.begin(), levels.end(), out.begin() + 15 + static_cast<std::ptrdiff_t>(clock.size() + face.size()));
    // And last (23 Nov) each hand's newest note's velocity, which the filter's sweep is drawn at.
    std::copy(struck.begin(), struck.end(), out.begin() + 15 + static_cast<std::ptrdiff_t>(clock.size() + face.size() + levels.size()));
    // And after them (24 Nov) the voice budget, for the face's word on a unison played thinner than asked.
    std::copy(budget.begin(), budget.end(), out.begin() + 17 + static_cast<std::ptrdiff_t>(clock.size() + face.size() + levels.size()));
    // And last (8 Dec) the first-made Rotary's rotors, for its drawing and its line.
    std::copy(rotors.begin(), rotors.end(),
              out.begin() + 17 + static_cast<std::ptrdiff_t>(clock.size() + face.size() + levels.size() + budget.size()));
    return bytes(out.data(), out.size() * sizeof(double), "application/octet-stream");
  }
  /* The picture's grid, 64 by 64 little-endian float32s row by row, as it
     stood at its newest frame (5b's second half): what the face's photocell
     lands on and the score and the loop overlay draw over, in place of a grid
     the page faded and deposited for itself. A frame being laid throughout
     the read is served as the last whole one. */
  /* The painting's strokes since the count in the name (step 2), as the
     site's brain_paint serves them: a little-endian float64 header - whether
     the core is painting, the count the first stamp is, how many - and then
     twenty-three float32s a stamp (Instrument::paintServed, kStampFloats). The count is in the
     path rather than a query, which not every platform's web view hands a
     resource provider. */
  if (path.startsWith("/paint/") && path.endsWith(".bin")) {
    static thread_local std::vector<unsigned char> out;
    const auto since = static_cast<std::uint64_t>(path.fromFirstOccurrenceOf("/paint/", false, false)
                                                      .upToFirstOccurrenceOf(".bin", false, false).getLargeIntValue());
    constexpr std::size_t stampBytes = scope::Instrument::kStampFloats * sizeof(float);
    out.resize(3 * sizeof(double) + scope::Instrument::kPaintServed * stampBytes);
    std::uint64_t from = 0;
    const std::size_t n = processor.paintServed(since, reinterpret_cast<float*>(out.data() + 3 * sizeof(double)),
                                                scope::Instrument::kPaintServed, from);
    const double head[3] = { processor.painting() ? 1.0 : 0.0, static_cast<double>(from), static_cast<double>(n) };
    std::memcpy(out.data(), head, sizeof head);
    return bytes(out.data(), 3 * sizeof(double) + n * stampBytes, "application/octet-stream");
  }
  // And its map, thickness then wetness, 128 by 128 little-endian float32s each, for a face that draws it plain.
  if (path == "/paintmap.bin") {
    static thread_local std::array<float, scope::Instrument::kPaintMapServed> map {};
    processor.paintMapServed(map.data());
    return bytes(map.data(), map.size() * sizeof(float), "application/octet-stream");
  }
  if (path == "/grid.bin") {
    static thread_local std::array<float, scope::Instrument::kGridServed> grid {};
    processor.gridServed(grid.data());
    return bytes(grid.data(), grid.size() * sizeof(float), "application/octet-stream");
  }
  /* The fade's gains, a line a routing (Instrument::fadeServed), which the
     face's knobs and dot read in place of the page's own fadeStep; empty
     while the fade is off. Fetched only while the page's fade is on. */
  if (path == "/fade.txt") {
    static thread_local std::array<char, scope::Instrument::kFadeText> text {};
    const auto n = processor.fadeServed(text.data(), text.size());
    return bytes(text.data(), n, "text/plain; charset=us-ascii");
  }
  return std::nullopt;
}

std::string asciiPage(const char* utf8, std::size_t size) {
  std::string out;
  out.reserve(size + size / 16);
  bool inScript = false;
  char escape[16];
  for (std::size_t i = 0; i < size;) {
    const auto c = static_cast<unsigned char>(utf8[i]);
    if (c < 0x80) {
      // Where a script starts and stops, so each character is escaped in the
      // language it is written in.
      if (c == '<') {
        if (!inScript && size - i >= 7 && std::strncmp(utf8 + i, "<script", 7) == 0) inScript = true;
        else if (inScript && size - i >= 9 && std::strncmp(utf8 + i, "</script", 8) == 0) inScript = false;
      }
      out.push_back(static_cast<char>(c));
      ++i;
      continue;
    }
    // One UTF-8 sequence, decoded to its code point.
    const int extra = c >= 0xF0 ? 3 : c >= 0xE0 ? 2 : 1;
    unsigned long point = c & (extra == 3 ? 0x07u : extra == 2 ? 0x0Fu : 0x1Fu);
    for (int k = 1; k <= extra && i + static_cast<std::size_t>(k) < size; ++k)
      point = (point << 6) | (static_cast<unsigned char>(utf8[i + static_cast<std::size_t>(k)]) & 0x3Fu);
    i += static_cast<std::size_t>(extra) + 1;
    if (!inScript) {
      std::snprintf(escape, sizeof escape, "&#x%lX;", point);
      out += escape;
    } else if (point > 0xFFFF) {
      // Past the first plane, JavaScript's escape is a surrogate pair.
      const unsigned long v = point - 0x10000;
      std::snprintf(escape, sizeof escape, "\\u%04lX\\u%04lX", 0xD800 + (v >> 10), 0xDC00 + (v & 0x3FF));
      out += escape;
    } else {
      std::snprintf(escape, sizeof escape, "\\u%04lX", point);
      out += escape;
    }
  }
  return out;
}
