import { useEffect, useState } from "react";

const API = import.meta.env.VITE_API_URL || "";
const NAMES = { en: "English", hi: "Hindi", gu: "Gujarati", mr: "Marathi", es: "Spanish", fr: "French", de: "German" };
const field = "w-full rounded-lg border border-slate-300 bg-white p-3";

async function request(path, options) {
  let res;
  try {
    res = await fetch(API + path, options);
  } catch {
    throw new Error("Network error. Check your connection and the backend.");
  }
  const data = await res.json().catch(() => null);
  if (!res.ok || !data) throw new Error(data?.error || "Server error. Is the backend running?");
  return data;
}

export default function App() {
  const [voices, setVoices] = useState([]);
  const [max, setMax] = useState(500);
  const [text, setText] = useState("");
  const [lang, setLang] = useState("en");
  const [voice, setVoice] = useState("en-IN-NeerjaNeural");
  const [audio, setAudio] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    request("/api/voices")
      .then((d) => { setVoices(d.voices); setMax(d.max_chars); })
      .catch((e) => setError(e.message));
  }, []);

  const options = voices.filter((v) => v.language.startsWith(lang + "-"));
  const selected = options.find((v) => v.name === voice) || options[0];
  const words = text.trim() ? text.trim().split(/\s+/).length : 0;
  const tooLong = text.length > max;

  async function generate() {
    setError("");
    setAudio("");
    if (!text.trim()) return setError("Enter some text first.");
    setLoading(true);
    try {
      const d = await request("/api/tts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text, language: selected.language, voice: selected.name }),
      });
      setAudio(API + d.audio_url);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  async function download() {
    try {
      const res = await fetch(audio);
      if (!res.ok) throw new Error();
      const a = document.createElement("a");
      a.href = URL.createObjectURL(await res.blob());
      a.download = "speech.mp3";
      a.click();
      URL.revokeObjectURL(a.href);
    } catch {
      setError("Download failed. Generate the speech again.");
    }
  }

  return (
    <main className="mx-auto my-8 max-w-xl space-y-4 rounded-2xl bg-slate-50 p-6 text-slate-900">
      <h1 className="text-3xl font-bold text-teal-900">Text to speech</h1>

      <label className="block">
        Your text
        <textarea className={field + " mt-1 h-40"} value={text} onChange={(e) => setText(e.target.value)} />
      </label>
      <div className="flex justify-between text-sm">
        <span className={tooLong ? "text-red-700" : ""}>{text.length}/{max} characters, {words} words</span>
        <button className="underline" onClick={() => { setText(""); setAudio(""); setError(""); }}>Clear text</button>
      </div>

      <label className="block">
        Language
        <select className={field} value={lang} onChange={(e) => setLang(e.target.value)}>
          {Object.entries(NAMES).map(([code, name]) => <option key={code} value={code}>{name}</option>)}
        </select>
      </label>
      <label className="block">
        Voice
        <select className={field} value={selected?.name || ""} onChange={(e) => setVoice(e.target.value)}>
          {options.map((v) => (
            <option key={v.name} value={v.name}>
              {v.name.split("-")[2].replace("Neural", "")} ({v.gender}, {v.language})
            </option>
          ))}
        </select>
      </label>

      <button className="w-full rounded-lg bg-teal-800 p-3 font-semibold text-white disabled:opacity-50"
        onClick={generate} disabled={loading || tooLong || !selected}>
        {loading ? "Generating speech…" : "Generate speech"}
      </button>

      {error && <p role="alert" className="rounded-lg bg-red-100 p-3 text-red-800">{error}</p>}

      {audio && (
        <section className="space-y-2">
          <audio className="w-full" controls autoPlay src={audio} />
          <button className="underline" onClick={download}>Download audio</button>
        </section>
      )}
    </main>
  );
}
