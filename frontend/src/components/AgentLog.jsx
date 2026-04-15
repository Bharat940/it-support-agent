import { useEffect, useRef } from "react"

const getLineStyle = (text) => {
  if (!text) return "text-gray-500"
  if (text.startsWith("─") || text.startsWith("=") || text.startsWith("━"))
    return "text-indigo-400 font-semibold"
  if (text.includes("✓") || text.includes("RESULT"))
    return "text-emerald-400 font-medium"
  if (text.includes("✗") || text.includes("Error") || text.includes("error"))
    return "text-red-400"
  if (text.includes("⚠") || text.includes("Skipped"))
    return "text-amber-400"
  if (text.includes("→"))
    return "text-gray-300"
  if (text.includes("🔍") || text.includes("🌐") || text.includes("🔐") || text.includes("⚙"))
    return "text-indigo-300 font-medium"
  return "text-gray-400"
}

// AgentLog component to display agent logs from the backend 
export default function AgentLog({ logs, running }) {
  const bottomRef = useRef(null)

  // scroll to bottom when logs are updated
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" })
  }, [logs])

  return (
    <div className="bg-gray-950 border border-gray-800 shadow-lg rounded-xl flex flex-col h-full" style={{ minHeight: "500px", fontFamily: "'JetBrains Mono', monospace" }}>

      {/* Terminal title bar */}
      <div className="bg-gray-900 px-4 py-2.5 flex items-center justify-between rounded-t-xl shrink-0">
        <div className="flex items-center gap-2">
          {/* macOS-style traffic lights */}
          <div className="flex gap-1.5">
            <div className="w-3 h-3 rounded-full bg-red-500 opacity-60" />
            <div className="w-3 h-3 rounded-full bg-amber-500 opacity-60" />
            <div className="w-3 h-3 rounded-full bg-emerald-500 opacity-60" />
          </div>
          <span className="text-xs text-gray-500 ml-2 font-medium">agent — output</span>
        </div>

        <div className="flex items-center gap-2">
          {running && (
            <div className="flex items-center gap-1.5 text-xs text-amber-400">
              <span className="w-1.5 h-1.5 rounded-full bg-amber-400 animate-pulse" />
              Running
            </div>
          )}
          {!running && logs.length > 0 && (
            <span className="text-xs text-emerald-500 flex items-center gap-1">
              <span>✓</span> Complete
            </span>
          )}
          <span className="text-xs text-gray-700 border border-gray-800 rounded px-1.5 py-0.5">
            {logs.length} lines
          </span>
        </div>
      </div>

      {/* Log output */}
      <div className="flex-1 overflow-y-auto p-4 space-y-0.5 text-xs">
        {logs.length === 0 && (
          <div className="flex items-center gap-2 text-gray-700 mt-2">
            <span className="text-indigo-700">$</span>
            <span className="text-gray-700 italic">Waiting for task…</span>
            {running && <span className="w-2 h-4 bg-indigo-600 animate-pulse rounded-sm" />}
          </div>
        )}

        {logs.map((log) => (
          <div key={log.id} className="flex gap-3 items-start leading-relaxed">
            <span className="text-gray-700 shrink-0 tabular-nums select-none pt-px">{log.time}</span>
            <span className={`${getLineStyle(log.text)} break-all`}>{log.text}</span>
          </div>
        ))}

        {/* Blinking cursor while running */}
        {running && logs.length > 0 && (
          <div className="flex gap-3 items-center mt-1">
            <span className="text-gray-700 shrink-0 tabular-nums select-none text-xs">
              {new Date().toLocaleTimeString()}
            </span>
            <span className="w-1.5 h-4 bg-indigo-500 animate-pulse rounded-sm" />
          </div>
        )}

        <div ref={bottomRef} />
      </div>

    </div>
  )
}
