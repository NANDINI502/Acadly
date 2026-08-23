import { Outlet } from 'react-router-dom';

export default function StudentLayout() {
  return (
    <div className="min-h-screen bg-surface flex flex-col">
      <header className="py-6 flex justify-center">
        <h1 className="text-3xl font-display font-bold text-accent">Acadly</h1>
      </header>
      <main className="flex-1 flex justify-center p-4">
        <div className="w-full max-w-4xl">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
