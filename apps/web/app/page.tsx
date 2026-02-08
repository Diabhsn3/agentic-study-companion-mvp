"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { login, register, setToken } from "../lib/api";

export default function HomePage() {
  const router = useRouter();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      const res = mode === "login" ? await login(email, password) : await register(email, password);
      setToken(res.access_token);
      router.push("/app");
    } catch (err: any) {
      setError(err.message || "Failed");
    }
  }

  return (
    <main className="min-h-screen flex items-center justify-center p-6">
      <div className="card max-w-md w-full p-6">
        <h1 className="text-2xl font-semibold">Agentic Study Companion</h1>
        <p className="text-sm text-black/70 mt-2">
          Exam-style practice based on assessment patterns; does not predict or reproduce real exams.
        </p>
        <form className="mt-6 space-y-3" onSubmit={handleSubmit}>
          <input
            className="w-full border rounded-lg px-3 py-2"
            placeholder="Email"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
          <input
            className="w-full border rounded-lg px-3 py-2"
            placeholder="Password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
          {error && <div className="text-red-600 text-sm">{error}</div>}
          <button className="w-full bg-ink text-white rounded-lg py-2" type="submit">
            {mode === "login" ? "Login" : "Create account"}
          </button>
        </form>
        <div className="mt-4 text-sm">
          {mode === "login" ? "No account?" : "Have an account?"} {" "}
          <button className="text-accent" onClick={() => setMode(mode === "login" ? "register" : "login")}
          >
            {mode === "login" ? "Register" : "Login"}
          </button>
        </div>
      </div>
    </main>
  );
}
