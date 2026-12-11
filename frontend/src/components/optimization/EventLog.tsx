import { useEffect, useRef, useState } from "react";
import type { OptimizationEvent } from "../../types/optimization";

type EventLogProps = {
    events: OptimizationEvent[];
    className?: string;
}

const abbreviatedValueLength = 40;

// Converts value to string representation
function parsePayloadValue(value: unknown): string {
    if (typeof value === "string") {
        return value;
    }

    // Attempt conversions to string
    try {
        return JSON.stringify(value) ?? String(value);
    }
    catch {
        return "Could not parse value";
    }
}

// Truncates string value to abbreviatedValueLength 
function abbreviate(value: string): string {
    if (value.length > abbreviatedValueLength) {
        return value.slice(0, abbreviatedValueLength - 3) + "...";
    }

    return value;
}


/**
 * Displays events from given state in a scrollable box. New events are placed at the bottom of the log. 
 * Clicking on an event expands the event data.
 */
export default function EventLog({
    events,
    className
}: EventLogProps) {
    const logRef = useRef<HTMLDivElement>(null);
    const [expandedEvent, setExpandedEvent] = useState<OptimizationEvent | null>(null);

    // Make the scrollbar fixed to the bottom on a new event. Maintains bottom-up event log.
    useEffect(() => {
        const log = logRef.current;
        if (log) {
            log.scrollTop = log.scrollHeight;
        }
    }, [events]);

    function toggleEvent(event: OptimizationEvent) {
        setExpandedEvent((current) => current === event ? null : event);
    }

    return (
        <section className={className + " min-h-0 rounded-lg border border-gray-200 bg-gray-50 p-3"}>
            <h3 className="text-sm font-semibold text-gray-900">Event log</h3>
            <div
                className="mt-2 min-h-0 flex-1 overflow-y-auto"
                ref={logRef}
            >
                {events.length === 0 ? (
                    <p className="text-sm text-gray-500">No events yet</p>
                ) : (
                    <ol className="space-y-2">
                        {events.map((event) => {
                            const isExpanded = expandedEvent === event;

                            return (
                                <li key={event.event.lastEventId}>
                                    <button
                                        type="button"
                                        onClick={() => toggleEvent(event)}
                                        className="w-full rounded-md border border-gray-200 bg-white p-2 text-left"
                                    >
                                        <span className="block font-mono text-xs font-semibold text-gray-900">
                                            {event.event.lastEventId || "—"}, {event.event.type}
                                        </span>

                                        <span className="block wrap-anywhere font-mono text-xs text-gray-700">
                                            {Object.entries(event.payload).map(([key, value], i) => (
                                                <span key={`${event.event.lastEventId}-${key}`}>
                                                    {i > 0 && ", "}
                                                    {key}: {isExpanded 
                                                        ? parsePayloadValue(value) 
                                                        : abbreviate(parsePayloadValue(value))
                                                    }
                                                </span>
                                            ))}
                                        </span>
                                    </button>
                                </li>
                            )
                        })}
                    </ol>
                )}
            </div>
        </section>
    );
}
