const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export type AuthResponse = { access_token: string; token_type: string };

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("token");
}

export function setToken(token: string) {
  if (typeof window === "undefined") return;
  localStorage.setItem("token", token);
}

async function request(path: string, options: RequestInit = {}) {
  const token = getToken();
  const headers = new Headers(options.headers || {});
  if (token) headers.set("Authorization", `Bearer ${token}`);
  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || res.statusText);
  }
  return res.json();
}

export async function register(email: string, password: string): Promise<AuthResponse> {
  return request("/auth/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
}

export async function login(email: string, password: string): Promise<AuthResponse> {
  return request("/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
}

export async function me() {
  return request("/auth/me");
}

export async function listCourses() {
  return request("/courses");
}

export async function createCourse(payload: {
  name: string;
  language: string;
  exam_format: string;
  target_difficulty: string;
}) {
  return request("/courses", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function deleteCourse(id: number) {
  return request(`/courses/${id}`, { method: "DELETE" });
}

export async function listFiles(courseId: number) {
  return request(`/files/course/${courseId}`);
}

export async function uploadFile(courseId: number, kind: string, file: File) {
  const form = new FormData();
  form.append("kind", kind);
  form.append("upload", file);
  return request(`/files/course/${courseId}`, { method: "POST", body: form });
}

export async function analyzeStyle(courseId: number) {
  return request(`/style/course/${courseId}`, { method: "POST" });
}

export async function getStyle(courseId: number) {
  return request(`/style/course/${courseId}`);
}

export async function generateMockExam(courseId: number, payload: { num_questions: number; mix: string; time_minutes: number; total_points: number; }) {
  return request(`/mock-exams/course/${courseId}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function listMockExams(courseId: number) {
  return request(`/mock-exams/course/${courseId}`);
}

export function mockExamPdfUrl(examId: number) {
  return `${API_BASE}/mock-exams/${examId}/pdf`;
}
