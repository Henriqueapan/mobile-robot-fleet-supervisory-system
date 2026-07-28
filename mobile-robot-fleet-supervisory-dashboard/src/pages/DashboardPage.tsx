import { TestSocket } from "@/features/court-dashboard/ui/test-socket";

export function DashboardPage() {
  return (
    <main className="min-h-svh bg-background p-6 text-foreground">
      <h1 className="text-xl font-semibold tracking-tight">Dashboard</h1>
      <p className="mt-2 text-sm text-muted-foreground">Coming soon.</p>
      <TestSocket />
    </main>
  );
}
