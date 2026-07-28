import { useFleetSocket } from "../hooks/use-fleet-socket";

export const TestSocket = () => {
  const { status, robots } = useFleetSocket();
  return (
    <div>
      <div>Status: {status}</div>
      <div>Robots: {JSON.stringify(robots)}</div>
    </div>
  );
};
