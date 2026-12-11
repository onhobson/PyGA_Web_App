import type { TerminatorDraft } from "../../types/drafts";

type TerminatorInputProps = {
    terminatorDraft: TerminatorDraft;
    onChange: (value: TerminatorDraft) => void;
    className?: string;
}

/**
 * Handles termination policy configuration for problem draft.
 * 
 * Currently only contains max generation field.
 */
export function TerminatorInput({ 
    terminatorDraft,
    onChange,
    className
}: TerminatorInputProps) {
    
    return (
        <fieldset className={className + " rounded-md border border-gray-200 px-3 py-1"}>
            <legend>Termination</legend>

            <label>
                Max Generations: 
                <input
                    type="number"
                    name="max_generations"
                    min="1"
                    value={terminatorDraft.max_generation}
                    onChange={(event) => onChange({
                        ...terminatorDraft,
                        max_generation: Number(event.target.value)
                    })}
                    className="rounded-lg border border-gray-300 bg-white mx-2 px-3 py-2 text-sm shadow-sm focus:border-blue-500"
                />
            </label>
        </fieldset>
    )
}
