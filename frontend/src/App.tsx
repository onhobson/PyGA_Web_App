import { useState } from "react";
import MapView from "./components/map/MapView";
import OptimizationPanel from "./components/optimization/OptimizationPanel";
import { ProblemPanel } from "./components/problem/ProblemPanel";
import useOptimization from "./hooks/useOptimization"



export default function App() {
    const { state, start } = useOptimization();
    const hasStarted = state.jobId !== null;
    const [problemManuallyExpanded, setProblemManuallyExpanded] = useState(false);
    const problemExpanded = !hasStarted || problemManuallyExpanded;

    async function handleSubmit(draft: Parameters<typeof start>[0]) {
        setProblemManuallyExpanded(false);
        await start(draft);
    }

    return (
        <main className="flex min-h-screen max-h-screen bg-gray-50 p-4 sm:p-6">
            <div className="flex flex-col flex-1 mx-auto w-full">
                <h1 className="mb-6 text-2xl font-bold text-gray-900">
                    Route Optimizer
                </h1>

                <div className="flex-row flex-1 grid grid-cols-1 gap-4 lg:overflow-y-auto lg:grid-cols-12">
                    <ProblemPanel
                        onSubmit={handleSubmit}
                        isExpanded={problemExpanded}
                        canToggle={hasStarted}
                        onToggle={() => setProblemManuallyExpanded((expanded) => !expanded)}
                        className={!hasStarted
                            ? "lg:col-span-10"
                            : problemExpanded
                                ? "lg:col-span-4"
                                : "lg:col-span-2"}
                    />

                    <OptimizationPanel
                        state={state}
                        isExpanded={hasStarted}
                        className={hasStarted
                            ? "h-full lg:col-span-4"
                            : "lg:col-span-1"
                        }
                    />
                    <MapView
                        state={state}
                        isExpanded={hasStarted}
                        className={hasStarted
                            ? problemExpanded
                                ? "h-full lg:col-span-4"
                                : "h-full lg:col-span-6"
                            : "lg:col-span-1"
                        }
                    />
                </div>
            </div>
        </main>
    )
}
