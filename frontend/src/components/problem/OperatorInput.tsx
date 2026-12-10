import type { OperatorsDraft } from "../../types/drafts";

type OperatorInputProps = {
    operatorsDraft: OperatorsDraft;
    handleChange: (e: React.ChangeEvent<HTMLInputElement>) => void;
}

/**
 * Handles operator configuration for optimization problem draft.
 * 
 * Currently only provides toggling functionality.
 */
export function OperatorInput({
    operatorsDraft, 
    handleChange
}: OperatorInputProps) {
    // Current types accepted by backend
    const crossoverOperations = ["alternating_edge", "edge_recombination", "order"];
    const mutateOperations = ["insert", "inversion", "scramble", "swap"];

    // Converts backend-recognized snake_case_string to Capitalized String for display
    function capitalize(str: string): string {
        return str
            .replaceAll('_', ' ')
            .split(' ')
            .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
            .join(' ')
    }

    return (
        <fieldset className="rounded-md border border-gray-200 px-3 pt-1 pb-2">
            <legend>Operators</legend>

            <div className="space-y-2">

                <fieldset className="flex flex-wrap gap-6">
                    <legend>Crossover</legend>

                    {crossoverOperations.map((op) => (
                        <label key={op} className="flex items-center gap-2">
                            <input
                                type="checkbox"
                                name="crossover"
                                value={operatorsDraft.crossover.find((o) => o.type === op)?.type || ""}
                                checked={operatorsDraft.crossover.find((o) => o.type === op)?.weight != 0.0}
                                onChange={handleChange}
                            />
                            {capitalize(op)}
                        </label>
                    ))}

                </fieldset>

                <hr className="border-gray-300" />

                <fieldset className="flex flex-wrap gap-6">
                    <legend>Mutation</legend>
                    {mutateOperations.map((op) => (
                        <label key={op} className="flex items-center gap-2">
                            <input
                                type="checkbox"
                                name="mutate"
                                value={operatorsDraft.mutate.find((o) => o.type === op)?.type || ""}
                                checked={operatorsDraft.mutate.find((o) => o.type === op)?.weight != 0.0}
                                onChange={handleChange}
                            />
                            {capitalize(op)}
                        </label>
                    ))}
                </fieldset>

            </div>

        </fieldset>
    )
}
