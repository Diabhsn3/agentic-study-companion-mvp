"use client";

import { useEffect, useState } from "react";
import {
  listCourses,
  createCourse,
  deleteCourse,
  listFiles,
  uploadFile,
  analyzeStyle,
  getStyle,
  generateMockExam,
  listMockExams,
  mockExamPdfUrl,
  me,
} from "../../lib/api";

type Course = { id: number; name: string; language: string; exam_format: string; target_difficulty: string };

export default function DashboardPage() {
  const [courses, setCourses] = useState<Course[]>([]);
  const [selected, setSelected] = useState<Course | null>(null);
  const [files, setFiles] = useState<any[]>([]);
  const [style, setStyle] = useState<any | null>(null);
  const [exams, setExams] = useState<any[]>([]);
  const [user, setUser] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function init() {
      try {
        const u = await me();
        setUser(u);
        const res = await listCourses();
        setCourses(res.items);
        if (res.items[0]) setSelected(res.items[0]);
      } catch (err: any) {
        setError(err.message || "Failed to load");
      }
    }
    init();
  }, []);

  useEffect(() => {
    if (!selected) return;
    (async () => {
      const f = await listFiles(selected.id);
      setFiles(f.items);
      try {
        const s = await getStyle(selected.id);
        setStyle(s.json);
      } catch {
        setStyle(null);
      }
      const e = await listMockExams(selected.id);
      setExams(e.items);
    })();
  }, [selected]);

  async function handleCreateCourse(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const payload = {
      name: String(form.get("name")),
      language: String(form.get("language")),
      exam_format: String(form.get("exam_format")),
      target_difficulty: String(form.get("target_difficulty")),
    };
    try {
      const c = await createCourse(payload);
      const next = [...courses, c];
      setCourses(next);
      setSelected(c);
      (e.currentTarget as HTMLFormElement).reset();
    } catch (err: any) {
      setError(err.message || "Failed to create course");
    }
  }

  async function handleUpload(kind: string, file: File | null) {
    if (!selected || !file) return;
    try {
      await uploadFile(selected.id, kind, file);
      const f = await listFiles(selected.id);
      setFiles(f.items);
    } catch (err: any) {
      setError(err.message || "Upload failed");
    }
  }

  async function handleAnalyze() {
    if (!selected) return;
    try {
      const res = await analyzeStyle(selected.id);
      setStyle(res.json);
    } catch (err: any) {
      setError(err.message || "Analyze failed");
    }
  }

  async function handleGenerate(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!selected) return;
    const form = new FormData(e.currentTarget);
    const payload = {
      num_questions: Number(form.get("num_questions")),
      mix: String(form.get("mix")),
      time_minutes: Number(form.get("time_minutes")),
      total_points: Number(form.get("total_points")),
    };
    try {
      const res = await generateMockExam(selected.id, payload);
      setExams((prev) => [...prev, res]);
    } catch (err: any) {
      setError(err.message || "Generate failed");
    }
  }

  async function handleDeleteCourse(courseId: number) {
    await deleteCourse(courseId);
    const res = await listCourses();
    setCourses(res.items);
    setSelected(res.items[0] || null);
  }

  return (
    <main className="p-6 space-y-6">
      <header className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Course Space</h1>
          <p className="text-sm text-black/70">Freemium: 1 course + 1 mock exam total. Pro ready flag on user.</p>
        </div>
        {user && (
          <div className="text-sm">Logged in as {user.email} {user.is_pro ? "(Pro)" : "(Free)"}</div>
        )}
      </header>

      {error && <div className="text-red-600 text-sm">{error}</div>}

      <section className="card p-4">
        <h2 className="font-semibold">Create Course</h2>
        <form className="grid grid-cols-1 md:grid-cols-4 gap-3 mt-3" onSubmit={handleCreateCourse}>
          <input className="border rounded-lg px-3 py-2" name="name" placeholder="Course name" required />
          <select className="border rounded-lg px-3 py-2" name="language" defaultValue="EN">
            <option value="EN">EN</option>
            <option value="HE">HE</option>
            <option value="AR">AR</option>
          </select>
          <select className="border rounded-lg px-3 py-2" name="exam_format" defaultValue="mixed">
            <option value="mcq">MCQ</option>
            <option value="open">Open</option>
            <option value="mixed">Mixed</option>
          </select>
          <select className="border rounded-lg px-3 py-2" name="target_difficulty" defaultValue="medium">
            <option value="easy">Easy</option>
            <option value="medium">Medium</option>
            <option value="hard">Hard</option>
          </select>
          <button className="bg-ink text-white rounded-lg py-2 md:col-span-4">Create</button>
        </form>
      </section>

      <section className="card p-4">
        <h2 className="font-semibold">Your Courses</h2>
        <div className="flex flex-wrap gap-2 mt-3">
          {courses.map((c) => (
            <button
              key={c.id}
              onClick={() => setSelected(c)}
              className={`px-3 py-2 rounded-lg border ${selected?.id === c.id ? "bg-ink text-white" : "bg-white"}`}
            >
              {c.name}
            </button>
          ))}
        </div>
        {selected && (
          <button className="text-sm text-red-600 mt-3" onClick={() => handleDeleteCourse(selected.id)}>
            Delete selected course
          </button>
        )}
      </section>

      {selected && (
        <section className="grid md:grid-cols-2 gap-4">
          <div className="card p-4">
            <h2 className="font-semibold">Uploads</h2>
            <p className="text-sm text-black/70 mt-1">Syllabus required. Past exams optional for style signals only.</p>
            <div className="space-y-3 mt-3">
              <label className="block">
                <span className="text-sm">Syllabus</span>
                <input type="file" className="block mt-1" onChange={(e) => handleUpload("syllabus", e.target.files?.[0] || null)} />
              </label>
              <label className="block">
                <span className="text-sm">Course Materials</span>
                <input type="file" className="block mt-1" onChange={(e) => handleUpload("materials", e.target.files?.[0] || null)} />
              </label>
              <label className="block">
                <span className="text-sm">Past Exams</span>
                <input type="file" className="block mt-1" onChange={(e) => handleUpload("past_exam", e.target.files?.[0] || null)} />
              </label>
            </div>
            <div className="mt-4">
              <h3 className="text-sm font-semibold">Uploaded Files</h3>
              <ul className="text-sm list-disc ml-5">
                {files.map((f) => (
                  <li key={f.id}>{f.kind}: {f.filename}</li>
                ))}
              </ul>
            </div>
          </div>

          <div className="card p-4">
            <h2 className="font-semibold">Analyze Instructor Style</h2>
            <button className="bg-ink text-white rounded-lg px-3 py-2 mt-3" onClick={handleAnalyze}>
              Analyze Instructor Style
            </button>
            <div className="mt-4">
              {style ? (
                <div>
                  <pre className="text-xs bg-black/5 p-3 rounded-lg overflow-auto max-h-64">{JSON.stringify(style, null, 2)}</pre>
                  <a
                    className="text-sm text-accent"
                    href={`data:application/json;charset=utf-8,${encodeURIComponent(JSON.stringify(style, null, 2))}`}
                    download={`style_profile_${selected.id}.json`}
                  >
                    Download JSON
                  </a>
                </div>
              ) : (
                <p className="text-sm text-black/60">No style profile yet.</p>
              )}
            </div>
          </div>
        </section>
      )}

      {selected && (
        <section className="card p-4">
          <h2 className="font-semibold">Generate Mock Exam</h2>
          <form className="grid md:grid-cols-4 gap-3 mt-3" onSubmit={handleGenerate}>
            <input className="border rounded-lg px-3 py-2" name="num_questions" type="number" defaultValue={6} />
            <input className="border rounded-lg px-3 py-2" name="mix" defaultValue="mixed" />
            <input className="border rounded-lg px-3 py-2" name="time_minutes" type="number" defaultValue={90} />
            <input className="border rounded-lg px-3 py-2" name="total_points" type="number" defaultValue={100} />
            <button className="bg-ink text-white rounded-lg py-2 md:col-span-4">Generate Mock Exam</button>
          </form>

          <div className="mt-4 space-y-4">
            {exams.map((exam) => (
              <div key={exam.id} className="border rounded-lg p-3 bg-white/70">
                <div className="flex items-center justify-between">
                  <div className="font-semibold">Mock Exam #{exam.id}</div>
                  <a className="text-accent text-sm" href={mockExamPdfUrl(exam.id)} target="_blank">Download PDF</a>
                </div>
                <pre className="text-xs bg-black/5 p-3 rounded-lg overflow-auto max-h-64 mt-2">{JSON.stringify(exam.exam_json, null, 2)}</pre>
              </div>
            ))}
          </div>
        </section>
      )}

      <section className="card p-4">
        <h2 className="font-semibold">Ethics Notice</h2>
        <p className="text-sm text-black/70 mt-2">
          Exam-style practice based on assessment patterns; does not predict or reproduce real exams.
        </p>
      </section>
    </main>
  );
}
