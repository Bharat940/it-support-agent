import { useState, useRef } from "react"
import ChatInput from "./components/ChatInput"
import AgentLog from "./components/AgentLog"
import TaskResult from "./components/TaskResult"

export default function App() {
  const [logs, setLogs] = useState([])
  const [result, setResult] = useState(null)
  const [running, setRunning] = useState(false)
  const [currentTask, setCurrentTask] = useState("")
  const [taskCount, setTaskCount] = useState(0)
  const wsRef = useRef(null)

  // runTask function to run the agent task
  const runTask = (task) => {
    setCurrentTask(task)
    setLogs([])
    setResult(null)
    setRunning(true)

    // WebSocket connection to the backend for the agent task result
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:"
    const ws = new WebSocket(`${protocol}//${window.location.host}/ws/agent`)
    wsRef.current = ws

    // send the task to the backend
    ws.onopen = () => ws.send(JSON.stringify({ task }))

    // receive the task result from the backend
    ws.onmessage = (e) => {
      const data = JSON.parse(e.data)
      if (data.type === "log") {
        setLogs(prev => [...prev, {
          text: data.message,
          time: new Date().toLocaleTimeString(),
          id: crypto.randomUUID(),
        }])
      } else if (data.type === "result") {
        const isError = typeof data.message === 'string' && data.message.startsWith("Error:");
        setResult({ success: !isError, message: data.message })
        if (!isError) setTaskCount(c => c + 1)
        setRunning(false)
      } else if (data.type === "error") {
        setResult({ success: false, message: data.message })
        setRunning(false)
      }
    }

    // WebSocket error handling
    ws.onerror = () => {
      setResult({ success: false, message: "WebSocket connection failed — is the backend running on port 8000?" })
      setRunning(false)
    }
  }

  return (
    <div className="h-screen overflow-hidden bg-gray-950 text-gray-100 flex flex-col" style={{ fontFamily: "'Inter', sans-serif" }}>

      {/* Header */}
      <header className="bg-gray-900 border-b border-gray-800 px-6 py-3 flex items-center justify-between shrink-0">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center shrink-0">
            <svg viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" className="w-4 h-4">
              <rect x="2" y="3" width="20" height="14" rx="2" />
              <path d="M8 21h8M12 17v4" />
            </svg>
          </div>
          <div>
            <h1 className="text-sm font-bold text-white leading-tight">IT Support AI Agent</h1>
          </div>
        </div>

        <div className="flex items-center gap-4">
          {(logs.length > 0 || result) && !running && (
            <button
              onClick={() => { setLogs([]); setResult(null); }}
              className="text-xs bg-gray-800 hover:bg-gray-700 text-gray-300 px-3 py-1.5 rounded-lg transition-colors font-medium border border-gray-700 flex items-center gap-1.5"
            >
              <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
              </svg>
              Clear Output
            </button>
          )}
          {taskCount > 0 && (
            <span className="text-xs bg-emerald-950 text-emerald-400 border border-emerald-800 px-2.5 py-1 rounded-full font-medium">
              {taskCount} task{taskCount !== 1 ? "s" : ""} done
            </span>
          )}
          <div className="flex items-center gap-2">
            <span className={`w-2 h-2 rounded-full ${running ? "bg-amber-400 animate-pulse" : "bg-emerald-500"}`} />
            <span className="text-xs text-gray-500">{running ? "Running" : "Ready"}</span>
          </div>
        </div>
      </header>

      {/* Body */}
      <div className="flex flex-col lg:flex-row flex-1 overflow-y-auto lg:overflow-hidden p-4 gap-4">

        {/* Left panel — full width on mobile, fixed on desktop */}
        <div className="flex flex-col gap-4 w-full lg:w-96 lg:shrink-0 lg:max-h-full pb-20 pr-[6px] sidebar-scroll-container">
          <ChatInput onSubmit={runTask} running={running} />
          {result && <TaskResult task={currentTask} result={result} />}
        </div>

        {/* Right panel — full width on mobile, fills remaining on desktop */}
        <div className="flex-1 min-w-0 min-h-96 lg:min-h-0">
          <AgentLog logs={logs} running={running} />
        </div>

      </div>

      {/* Footer */}
      <footer className="bg-gray-950 border-t border-gray-800/50 py-3 shrink-0 z-10">
        <p className="text-center text-xs font-medium text-gray-500">
          Created by Bharat Dangi
          <span className="mx-2 text-gray-700">|</span>
          <a href="mailto:bdangi450@gmail.com" className="hover:text-indigo-400 transition-colors">Email</a>
          <span className="mx-2 text-gray-700">|</span>
          <a href="https://github.com/Bharat940" target="_blank" rel="noopener noreferrer" className="hover:text-indigo-400 transition-colors">GitHub</a>
        </p>
      </footer>

    </div>
  )
}
