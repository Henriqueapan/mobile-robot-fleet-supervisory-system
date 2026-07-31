import { Button } from "@/components/ui/button";
import { ArrowRight } from "lucide-react";
import { Link } from "react-router";

export function LandingPage() {
  return (
    <main className="relative flex min-h-svh flex-col overflow-hidden bg-background">
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_80%_60%_at_50%_-10%,color-mix(in_oklch,var(--primary)_28%,transparent),transparent)]"
      />
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_50%_40%_at_80%_100%,color-mix(in_oklch,var(--primary)_12%,transparent),transparent)]"
      />
      <div className="relative z-10 mx-auto flex w-full max-w-3xl flex-1 flex-col items-center justify-center px-6 py-16 text-center">
        <img
          src="/supervisory_robot.svg"
          alt=""
          width={72}
          height={72}
          className="size-18 animate-in rounded-2xl shadow-[0_12px_40px_-12px_color-mix(in_oklch,var(--foreground)_35%,transparent)] duration-700 zoom-in-95 fade-in"
        />
        <h1 className="mt-8 max-w-2xl animate-in text-4xl font-semibold tracking-tight text-balance text-foreground duration-700 fade-in slide-in-from-bottom-2 sm:text-5xl">
          Mobile Robot Fleet Supervisory
        </h1>
        <p className="mt-4 max-w-md animate-in text-base leading-relaxed text-pretty text-muted-foreground duration-700 fill-mode-both [animation-delay:100ms] fade-in slide-in-from-bottom-2">
          Monitor and manage your{" "}
          <strong className="font-bold text-primary">
            tennis court cleaning robots
          </strong>{" "}
          in real time — <strong>position</strong>, <strong>connection</strong>,
          and <strong>dispatch</strong> from one place.
        </p>
        <div className="mt-10 animate-in duration-700 fill-mode-both [animation-delay:200ms] fade-in slide-in-from-bottom-2">
          <Button asChild size="lg" className="h-10 gap-2 px-5 text-sm">
            <Link to="/dashboard">
              Enter dashboard
              <ArrowRight className="size-4 transition-transform group-hover/button:translate-x-0.5" />
            </Link>
          </Button>
        </div>
      </div>
    </main>
  );
}
