import { useRef, useState } from "react";
import type { OptimizationState } from "../../hooks/useOptimization";
import AddressList from "./AddressList";
import EventLog from "./EventLog";
import OptimizationStatus from "./OptimizationStatus";

const minimumPaneSize = 20;
const maximumPaneSize = 80;

type OptimizationPanelProps = {
    state: OptimizationState;
    isExpanded: boolean;
    className: string;
};

/**
 * Renders the optimization panel. Displays the status of the optimization process, a list of addresses, and an event log. 
 * 
 * Fields are updated based on provided `state: OptimizationState`.
 */
export default function OptimizationPanel({
    state,
    isExpanded,
    className
}: OptimizationPanelProps) {
    const panelsRef = useRef<HTMLDivElement>(null);
    const [addressListSize, setAddressListSize] = useState(50);

    // Updates size of address list (indirectly event log) based on given Y position
    function updatePaneSize(clientY: number) {
        const container = panelsRef.current;
        if (!container) {
            return;
        }

        const availableHeight = container.clientHeight - 8;
        if (availableHeight <= 0) {
            return;
        }

        // Get percentage of parent container for address list to fill; based on given Y position
        const relativeY = clientY - container.getBoundingClientRect().top;
        const nextSize = (relativeY / availableHeight) * 100;

        // Set bounded size
        setAddressListSize(Math.min(maximumPaneSize, Math.max(minimumPaneSize, nextSize)));
    }

    return (
        <section className={`${className} flex flex-col min-h-0 rounded-xl border border-gray-200 bg-white p-4 text-gray-900 shadow-sm`}>
            <h2 className="text-lg font-semibold">Optimization Panel</h2>
            {isExpanded && (
                <>
                <div className="mt-1 text-sm text-gray-600">
                    <p>Displays status of route optimization</p>
                </div>

                <OptimizationStatus
                    statusInfo={{
                        status: state.status,
                        route: state.route,
                        cost: state.cost,
                        generation: state.generation
                    }}
                    className={"mt-4 space-y-3"}
                />

                <div ref={panelsRef} className="mt-2 flex min-h-0 flex-1 flex-col">
                    <div
                        className="min-h-0 overflow-y-auto"
                        style={{ flex: `${addressListSize} 1 0%` }}
                    >
                        <AddressList locations={state.locations} className="h-full" />
                    </div>

                    <div
                        tabIndex={0}
                        onPointerDown={(event) => {
                            event.currentTarget.setPointerCapture(event.pointerId);
                        }}
                        onPointerMove={(event) => {
                            if (event.currentTarget.hasPointerCapture(event.pointerId)) {
                                updatePaneSize(event.clientY);
                            }
                        }}
                        onKeyDown={(event) => {
                            if (event.key === "ArrowUp" || event.key === "ArrowDown") {
                                event.preventDefault(); // Prevent browser from performing default arrow action
                                const adjustment = event.key === "ArrowUp" ? -5 : 5;
                                setAddressListSize((size) =>
                                    Math.min(maximumPaneSize, Math.max(minimumPaneSize, size + adjustment))
                                );
                            }
                        }}
                        className="flex h-2 w-full shrink-0 cursor-row-resize touch-none items-center justify-center rounded hover:bg-blue-100 focus-visible:bg-blue-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500"
                    >
                        <div className="h-1 w-10 rounded-full bg-gray-300" />
                    </div>

                    <div
                        className="min-h-0"
                        style={{ flex: `${100 - addressListSize} 1 0%` }}
                    >
                        <EventLog events={state.events} className="h-full min-h-0 flex flex-col" />
                    </div>
                </div>
                </>
            )}
        </section>
    )
}
