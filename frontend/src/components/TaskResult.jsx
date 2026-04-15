// TaskResult component to display task result from the backend and is on the right side of the main page
export default function TaskResult({ task, result }) {
  const ok = result.success

  return (
    <div className={`rounded-xl shadow-md p-4 ${ok ? "bg-emerald-950" : "bg-red-950"}`}>

      {/* Status badge */}
      <div className="flex items-center gap-2 mb-3">
        <span className={`w-5 h-5 rounded-full flex items-center justify-center text-xs font-bold
          ${ok ? "bg-emerald-500 text-emerald-950" : "bg-red-500 text-red-950"}`}>
          {ok ? "✓" : "✗"}
        </span>
        <span className={`text-xs font-semibold uppercase tracking-widest ${ok ? "text-emerald-400" : "text-red-400"}`}>
          {ok ? "Task Completed" : "Task Failed"}
        </span>
      </div>

      {/* Task */}
      <div className="mb-3">
        <p className="text-xs font-semibold text-gray-600 uppercase tracking-wider mb-1">Request</p>
        <p className="text-xs text-gray-400 leading-relaxed border-l-2 border-gray-700 pl-2">{task}</p>
      </div>

      {/* Result */}
      <div>
        <p className="text-xs font-semibold text-gray-600 uppercase tracking-wider mb-1">Result</p>
        <p className={`text-sm font-medium leading-relaxed ${ok ? "text-emerald-300" : "text-red-300"}`}>
          {result.message}
        </p>
      </div>

    </div>
  )
}
