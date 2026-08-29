import { NavLink, Outlet } from 'react-router-dom'

function BrandMark() {
  return (
    <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-emerald-700 text-sm font-bold text-white shadow-sm">
      AI
    </div>
  )
}

export function DashboardLayout() {
  return (
    <div className="min-h-screen bg-slate-50 text-slate-950">
      <aside className="fixed inset-y-0 left-0 z-20 hidden w-64 border-r border-slate-200 bg-white lg:flex lg:flex-col">
        <div className="flex h-16 items-center gap-3 border-b border-slate-200 px-6">
          <BrandMark />
          <div>
            <p className="text-sm font-semibold leading-4 text-slate-950">AgriInfluence AI</p>
            <p className="mt-0.5 text-xs text-slate-500">Marketing Operations</p>
          </div>
        </div>

        <nav className="flex-1 px-3 py-5" aria-label="Primary navigation">
          <p className="px-3 pb-2 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
            Workspace
          </p>
          <NavLink
            to="/influencers"
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-emerald-50 text-emerald-800'
                  : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
              }`
            }
          >
            <span className="h-2 w-2 rounded-full bg-current" aria-hidden="true" />
            Influencers
          </NavLink>
          <NavLink
            to="/campaigns"
            className={({ isActive }) =>
              `mt-1 flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-emerald-50 text-emerald-800'
                  : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
              }`
            }
          >
            <span className="h-2 w-2 rounded-full bg-current" aria-hidden="true" />
            Campaigns
          </NavLink>
          <NavLink
            to="/collaborations"
            className={({ isActive }) =>
              `mt-1 flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-emerald-50 text-emerald-800'
                  : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
              }`
            }
          >
            <span className="h-2 w-2 rounded-full bg-current" aria-hidden="true" />
            Collaborations
          </NavLink>
          <NavLink
            to="/analytics"
            className={({ isActive }) =>
              `mt-1 flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-emerald-50 text-emerald-800'
                  : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
              }`
            }
          >
            <span className="h-2 w-2 rounded-full bg-current" aria-hidden="true" />
            Analytics
          </NavLink>
        </nav>

        <div className="border-t border-slate-200 px-6 py-4">
          <p className="text-xs font-medium text-slate-700">North America</p>
          <p className="mt-1 text-xs text-slate-500">Agricultural technology team</p>
        </div>
      </aside>

      <div className="lg:pl-64">
        <header className="sticky top-0 z-10 flex h-16 items-center justify-between border-b border-slate-200 bg-white/95 px-4 backdrop-blur sm:px-6 lg:px-8">
          <div className="flex items-center gap-3 lg:hidden">
            <BrandMark />
            <span className="text-sm font-semibold">AgriInfluence AI</span>
          </div>
          <p className="hidden text-sm font-medium text-slate-700 lg:block">
            Influencer Intelligence
          </p>
          <div className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-medium text-slate-600">
            North America
          </div>
        </header>

        <nav
          className="overflow-x-auto border-b border-slate-200 bg-white px-4 py-2 lg:hidden"
          aria-label="Mobile primary navigation"
        >
          <div className="flex min-w-max gap-1">
            {[
              ['/influencers', 'Influencers'],
              ['/campaigns', 'Campaigns'],
              ['/collaborations', 'Collaborations'],
              ['/analytics', 'Analytics'],
            ].map(([path, label]) => (
              <NavLink
                key={path}
                to={path}
                className={({ isActive }) =>
                  `rounded-lg px-3 py-2 text-sm font-medium transition-colors focus:outline-none focus:ring-2 focus:ring-emerald-500 ${
                    isActive
                      ? 'bg-emerald-50 text-emerald-800'
                      : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                  }`
                }
              >
                {label}
              </NavLink>
            ))}
          </div>
        </nav>

        <main className="px-4 py-8 sm:px-6 lg:px-8">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
