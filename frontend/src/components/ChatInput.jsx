import { useState } from "react"

// Simple examples for the user to use for the starting chats
const EXAMPLES = [
  {
    label: "Create Users",
    accent: "text-indigo-400",
    dot: "bg-indigo-500",
    tasks: [
      "Create user sarah@company.com with admin role",
      "Create user intern@company.com as viewer",
      "Create user devops@company.com as user",
    ],
  },
  {
    label: "Password & Status",
    accent: "text-amber-400",
    dot: "bg-amber-500",
    tasks: [
      "Reset password for alice@company.com",
      "Deactivate bob@company.com",
      "Delete carol@company.com permanently",
    ],
  },
  {
    label: "Licenses",
    accent: "text-emerald-400",
    dot: "bg-emerald-500",
    tasks: [
      "Assign Slack license to alice@company.com",
      "Assign GitHub license to bob@company.com",
      "Assign Office365 license to sarah@company.com",
    ],
  },
  {
    label: "Multi-Step (Bonus)",
    accent: "text-purple-400",
    dot: "bg-purple-500",
    tasks: [
      "Check if newuser@company.com exists, if not create them as a viewer and assign a Slack license",
      "Create devops@company.com as admin and assign a GitHub license",
      "If intern@company.com doesn't exist, create as viewer and assign Zoom",
    ],
  },
]

// ChatInput component to display chat input and examples which will be sent to the backend and is on the left side of the main page
export default function ChatInput({ onSubmit, running }) {
  const [value, setValue] = useState("")
  const [isExamplesOpen, setIsExamplesOpen] = useState(false)

  const submit = () => {
    if (value.trim() && !running) {
      onSubmit(value.trim())
      setValue("")
      setIsExamplesOpen(false) // Auto collapse on run
    }
  }

  return (
    <div className="bg-gray-900 shadow-lg rounded-xl flex flex-col overflow-hidden shrink-0">

      {/* Title bar */}
      <div className="px-4 py-3 bg-gray-900 flex items-center gap-2">
        <div className="w-2 h-2 rounded-full bg-indigo-500" />
        <span className="text-xs font-semibold text-gray-400 uppercase tracking-widest">Support Request</span>
      </div>

      {/* Input area */}
      <div className="p-4 pt-2">
        <textarea
          rows={4}
          value={value}
          onChange={e => setValue(e.target.value)}
          disabled={running}
          onKeyDown={e => { if ((e.metaKey || e.ctrlKey) && e.key === "Enter") submit() }}
          placeholder='e.g. "Reset password for alice@company.com"'
          className="w-full bg-gray-950 rounded-lg p-3 text-sm text-gray-200 placeholder-gray-600 resize-none focus:outline-none focus:ring-1 focus:ring-indigo-500 transition-shadow disabled:opacity-50"
          style={{ fontFamily: "'Inter', sans-serif" }}
        />

        <button
          onClick={submit}
          disabled={running || !value.trim()}
          className="mt-3 w-full bg-indigo-600 hover:bg-indigo-500 disabled:bg-gray-800 disabled:text-gray-600 text-white text-sm font-semibold py-2.5 rounded-lg transition-colors flex items-center justify-center gap-2"
        >
          {running ? (
            <>
              <svg className="w-3.5 h-3.5 animate-spin" viewBox="0 0 24 24" fill="none">
                <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" className="opacity-25" />
                <path fill="currentColor" d="M4 12a8 8 0 018-8V0C5.37 0 0 5.37 0 12h4z" className="opacity-75" />
              </svg>
              Agent Running…
            </>
          ) : (
            <>
              <svg viewBox="0 0 24 24" fill="currentColor" className="w-3.5 h-3.5">
                <path d="M8 5v14l11-7z" />
              </svg>
              Run Task
            </>
          )}
        </button>
        <p className="text-center text-xs text-gray-700 mt-1.5 mb-2">Ctrl + Enter to run</p>
      </div>

      {/* Divider */}
      <div className="border-t border-gray-800" />

      {/* Examples Header */}
      <div
        className="px-4 py-3 flex items-center justify-between cursor-pointer hover:bg-gray-800/50 transition-colors"
        onClick={() => setIsExamplesOpen(!isExamplesOpen)}
      >
        <div className="flex items-center gap-2">
          <span className="text-xs font-semibold text-gray-500 uppercase tracking-widest">Example Tasks</span>
        </div>
        <svg className={`w-4 h-4 text-gray-500 transition-transform duration-200 ${isExamplesOpen ? "rotate-180" : ""}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
        </svg>
      </div>

      {/* Examples Content */}
      {isExamplesOpen && (
        <div className="p-4 pt-1 pb-4">
          {EXAMPLES.map((group) => (
            <div key={group.label} className="mb-4 last:mb-0">
              <div className="flex items-center gap-1.5 mb-1.5">
                <span className={`w-1.5 h-1.5 rounded-full ${group.dot}`} />
                <span className={`text-xs font-semibold ${group.accent}`}>{group.label}</span>
              </div>
              {group.tasks.map((task, i) => (
                <button
                  key={i}
                  onClick={() => setValue(task)}
                  disabled={running}
                  className="w-full text-left text-xs text-gray-500 hover:text-gray-300 hover:bg-gray-800 rounded-lg px-2.5 py-1.5 mb-0.5 transition-colors disabled:opacity-40 leading-relaxed"
                >
                  {task}
                </button>
              ))}
            </div>
          ))}
        </div>
      )}

    </div>
  )
}
