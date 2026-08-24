import { useAuth } from '../../hooks/useAuth';

export default function Profile() {
  const { user } = useAuth();

  return (
    <div className="h-full flex flex-col items-center max-w-5xl mx-auto pb-48 px-4 pt-10">
      <div className="w-full mb-10">
        <h1 className="text-4xl font-display font-bold text-slate-800">Your Profile</h1>
        <p className="text-slate-500 font-medium mt-2">Manage your account settings</p>
      </div>

      <div className="w-full max-w-2xl bg-white/60 backdrop-blur-3xl shadow-[0_8px_32px_rgba(0,0,0,0.05)] border border-white/60 rounded-[2rem] p-10">
        <div className="flex items-center gap-6 mb-8 pb-8 border-b border-slate-200/50">
          <div className="w-20 h-20 bg-slate-900 rounded-full flex items-center justify-center text-white text-3xl font-bold shadow-lg shadow-slate-900/20">
            {user?.name?.charAt(0) || 'P'}
          </div>
          <div>
            <h2 className="text-2xl font-bold text-slate-800">{user?.name || 'Professor'}</h2>
            <p className="text-slate-500">{user?.email}</p>
          </div>
        </div>

        <div className="space-y-6">
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-2">Full Name</label>
            <div className="w-full px-4 py-3 bg-white/50 border border-slate-200 rounded-xl text-slate-800">
              {user?.name || 'Professor'}
            </div>
          </div>
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-2">Email Address</label>
            <div className="w-full px-4 py-3 bg-white/50 border border-slate-200 rounded-xl text-slate-800">
              {user?.email || 'No email provided'}
            </div>
          </div>
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-2">Account Status</label>
            <div className="w-full px-4 py-3 bg-white/50 border border-slate-200 rounded-xl flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-full bg-green-500"></span>
              <span className="text-slate-800 font-medium">Verified & Active</span>
            </div>
          </div>
        </div>

        <div className="mt-10 pt-8 border-t border-slate-200/50 flex justify-end">
          <button className="bg-slate-900 text-white px-6 py-2.5 rounded-xl text-sm font-medium shadow-lg shadow-slate-900/20 hover:scale-105 transition-transform">
            Save Changes
          </button>
        </div>
      </div>
    </div>
  );
}
