import type { TimelineEvent } from '../types'

interface StatusTimelineProps {
  events: TimelineEvent[]
}

const statusColors: Record<string, string> = {
  not_started: 'bg-slate-300',
  documents_gathering: 'bg-amber-400',
  submitted: 'bg-blue-500',
  under_review: 'bg-blue-500',
  interview_scheduled: 'bg-purple-500',
  decision: 'bg-indigo-500',
  approved: 'bg-green-500',
  rejected: 'bg-red-500',
}

export default function StatusTimeline({ events }: StatusTimelineProps) {
  return (
    <div className="relative ml-3 border-l-2 border-slate-200 pl-6">
      {events.map((event, i) => {
        const dotColor = event.completed
          ? statusColors[event.status] ?? 'bg-slate-400'
          : 'bg-slate-300'
        return (
          <div key={event.id} className="relative pb-8 last:pb-0">
            <div
              className={`absolute -left-[31px] top-0.5 h-3.5 w-3.5 rounded-full border-2 border-white ${dotColor} ${
                i === events.length - 1 ? 'ring-2 ring-slate-200' : ''
              }`}
            />
            <p
              className={`text-sm font-semibold ${
                event.completed ? 'text-slate-900' : 'text-slate-400'
              }`}
            >
              {event.title}
            </p>
            <p
              className={`mt-0.5 text-xs ${
                event.completed ? 'text-slate-500' : 'text-slate-300'
              }`}
            >
              {event.description}
            </p>
            <p className="mt-1 text-[10px] text-slate-400">
              {new Date(event.date).toLocaleDateString('en-US', {
                month: 'short',
                day: 'numeric',
                year: 'numeric',
              })}
            </p>
          </div>
        )
      })}
    </div>
  )
}
