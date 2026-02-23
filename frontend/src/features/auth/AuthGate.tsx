import { type ReactNode, useEffect, useMemo, useState } from "react";
import type { Session } from "@supabase/supabase-js";

import { getCurrentSession, onAuthStateChange, signInWithMagicLink, signOut } from "./authApi";

type AuthGateProps = {
  children: (session: Session) => ReactNode;
};

export function AuthGate({ children }: AuthGateProps) {
  const [session, setSession] = useState<Session | null>(null);
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);

  useEffect(() => {
    let mounted = true;

    getCurrentSession()
      .then((value) => {
        if (mounted) {
          setSession(value);
        }
      })
      .finally(() => {
        if (mounted) {
          setLoading(false);
        }
      });

    const unsubscribe = onAuthStateChange((nextSession) => {
      setSession(nextSession);
    });

    return () => {
      mounted = false;
      unsubscribe();
    };
  }, []);

  const signedInEmail = useMemo(() => session?.user.email ?? "", [session?.user.email]);

  if (loading) {
    return <div className="p-6 font-body text-ink">Initializing session...</div>;
  }

  if (!session) {
    return (
      <main className="mx-auto flex min-h-screen max-w-xl items-center justify-center p-6">
        <section className="w-full rounded-2xl border border-steel/20 bg-foam p-8 shadow-card">
          <h1 className="font-display text-3xl text-ink">Takeoff Tool</h1>
          <p className="mt-2 text-sm text-steel">
            Sign in with your email to access private blueprint projects.
          </p>

          <form
            className="mt-6 flex flex-col gap-3"
            onSubmit={async (event) => {
              event.preventDefault();
              setBusy(true);
              setNotice(null);
              try {
                await signInWithMagicLink(email.trim());
                setNotice("Magic link sent. Check your inbox.");
              } catch (error) {
                setNotice((error as Error).message);
              } finally {
                setBusy(false);
              }
            }}
          >
            <input
              className="rounded-lg border border-steel/30 bg-white px-3 py-2 text-sm outline-none ring-emerald-200 transition focus:ring"
              type="email"
              required
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="you@company.com"
            />
            <button
              disabled={busy}
              type="submit"
              className="rounded-lg bg-ink px-4 py-2 font-semibold text-white transition hover:bg-steel disabled:cursor-not-allowed disabled:opacity-60"
            >
              {busy ? "Sending..." : "Send Magic Link"}
            </button>
          </form>

          {notice ? <p className="mt-4 text-sm text-steel">{notice}</p> : null}
        </section>
      </main>
    );
  }

  return (
    <>
      <header className="border-b border-steel/20 bg-foam px-6 py-3">
        <div className="mx-auto flex max-w-[1400px] items-center justify-between">
          <h1 className="font-display text-xl text-ink">Takeoff Tool</h1>
          <div className="flex items-center gap-3">
            <span className="text-xs text-steel">{signedInEmail}</span>
            <button
              className="rounded-md border border-steel/40 px-3 py-1 text-xs text-steel transition hover:bg-sand"
              onClick={async () => {
                await signOut();
              }}
            >
              Sign Out
            </button>
          </div>
        </div>
      </header>
      {children(session)}
    </>
  );
}
