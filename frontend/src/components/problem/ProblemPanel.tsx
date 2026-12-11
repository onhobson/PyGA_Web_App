import useDraftState from "../../hooks/useDraftState";
import type { GaOperator, LocationDraft, OptimizationDraft } from "../../types/drafts";
import { LocationInput } from "./LocationInput";
import { OperatorInput } from "./OperatorInput";
import { TerminatorInput } from "./TerminatorInput";

type ProblemPanelProps = {
    onSubmit: (req: OptimizationDraft) => Promise<void>;
    isExpanded: boolean;
    canToggle: boolean;
    onToggle: () => void;
    className: string;
};

/**
 * Handles user input problem definitions.
 * 
 * Contains fields to configure OptimizationProblem parameters before submission.
 */
export function ProblemPanel({
    onSubmit,
    isExpanded,
    canToggle,
    onToggle,
    className
}: ProblemPanelProps) {
    const { draft, setDraft, setSampleLocations } = useDraftState();
    const costMetrics = ["distance", "duration"];


    function handleOperatorChange(e: React.ChangeEvent<HTMLInputElement>) {
        const { name, value, checked } = e.target;
        let changedOps: GaOperator[];

        // Switch which operator set to change based on name attribute of input element
        if (name === "crossover") {
            changedOps = draft.operators.crossover;
        } else {
            changedOps = draft.operators.mutate;
        }
        
        // Update selected operator weight to 0.0 or 1.0 (off/on) depending on if checked
        const updatedOps = changedOps.map((op) =>
            op.type === value ? { ...op, weight: checked ? 1.0 : 0.0 } : op
        );

        setDraft({
            ...draft,
            operators: name === "crossover"
                ? { ...draft.operators, crossover: updatedOps }
                : { ...draft.operators, mutate: updatedOps }
        });
    }

    return (
        <form 
            action={() => (onSubmit(draft))}
            className={`${className} flex flex-col min-h-0 overflow-hidden rounded-xl border border-gray-200 bg-white p-4 text-gray-900 shadow-sm`}
        >
            <button
                type="button"
                disabled={!canToggle}
                onClick={onToggle}
                className="flex w-full items-start justify-between gap-4 text-left disabled:cursor-default"
            >
                <div>
                    <h2 className="text-lg font-semibold">Optimization Problem</h2>
                    {isExpanded && (
                        <p className="mt-1 text-sm text-gray-600">
                            Configure locations and genetic algorithm parameters.
                        </p>
                    )}
                </div>
                {canToggle && (
                    <span className="text-sm text-blue-700">
                        {isExpanded ? "Collapse" : "Expand"}
                    </span>
                )}
            </button>

            {isExpanded && (
                <div className="mt-6 flex min-h-0 flex-1 flex-col gap-3">
                    <LocationInput 
                        locationsDraft={draft.locations}
                        setSampleLocations={setSampleLocations}
                        setLocations={(changed: LocationDraft[]) => setDraft({
                            ...draft,
                            locations: changed
                        })}
                    />

                    <OperatorInput 
                        operatorsDraft={draft.operators}
                        handleChange={handleOperatorChange}
                    />

                    <div className="grid grid-cols-1 gap-6 md:grid-cols-4">
                        <TerminatorInput 
                            className="col-span-3"
                            terminatorDraft={draft.termination_policy}
                            onChange={(changed) => {
                                setDraft((current) => ({
                                    ...current,
                                    termination_policy: changed
                                }))
                            }}
                        />

                        <fieldset className="col-span-1 rounded-md border border-gray-200 px-3 py-1">
                            <legend>Cost Metric</legend>

                            <select
                                id="metric"
                                value={draft.cost_metric}
                                onChange={(e) => setDraft({ ...draft, cost_metric: e.target.value })}
                                className="col-span-1 rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm shadow-sm transition focus:border-blue-500"
                            >
                                {costMetrics.map((metric) => (
                                    <option key={metric} value={metric} className="text-gray-900">
                                        {metric}
                                    </option>
                                ))}
                            </select>
                        </fieldset>
                    </div>

                    <div>
                        <button 
                            type="submit"
                            className="w-fit rounded-md bg-sky-400 p-2 text-sm font-medium text-gray-900 transition hover:bg-sky-600"
                        >
                            Submit
                        </button>
                    </div>
                </div>
            )}
        </form>
    )
}
